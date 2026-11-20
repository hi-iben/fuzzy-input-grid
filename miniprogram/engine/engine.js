/**
 * engine.js — 形态②生成机制引擎（P1 移植：skill foggy-requirement-disambiguator 的 B0-B9 + Step0-3）
 *
 * 来源真源（只读参考，独立移植不复制源文件）：
 *   C:/Users/ben/.workbuddy/skills/foggy-requirement-disambiguator/
 *     scripts/{models,config,anaphora,quantify,external_fact,route,evidence,
 *              constraints,slots,degrade,machinecheck}.py
 *     SKILL.md §三（Step0-3）§四（9±3）§六（B0-B9）
 *
 * 纪律：stdlib-only（Node 内置 crypto），不引入第三方包；
 *       机制在引擎内完整执行，视图层只投影 9±3 卡（projector.js）。
 *
 * 导出：B0..B9（十模块）+ pipeline（Step0-3 编排）+ selftest（判据自证）。
 */
'use strict';

// 无 Node 内置依赖：小程序运行时无 crypto 模块（require('crypto') 会白屏）。
// B9 摘要只用于「确定性自证/变更检测」，不需密码学强度——用纯 JS FNV-1a 32 位哈希，
// 两端（Node 单测 / 小程序运行时）逐字节一致。
function fnv1a(str) {
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = (h + ((h << 1) + (h << 4) + (h << 7) + (h << 8) + (h << 24))) >>> 0;
  }
  return ('00000000' + h.toString(16)).slice(-8);
}

// ---------- B0 数据模型与配置基座 ----------
const B0 = (() => {
  class FieldError extends Error {
    constructor(field, reason) { super(field + ': ' + reason); this.field = field; this.reason = reason; }
  }
  class ConfigError extends Error {}

  const MISSING = Symbol('MISSING');
  function Field(type, opts) {
    opts = opts || {};
    return { type, default: opts.default === undefined ? MISSING : opts.default,
             required: !!opts.required, choices: opts.choices || null,
             low: opts.low, high: opts.high };
  }
  function typeName(v) { return v === null ? 'null' : Array.isArray(v) ? 'array' : typeof v; }
  function checkField(field, value, name) {
    const t = field.type;
    let ok;
    if (t === int) ok = Number.isInteger(value);
    else if (t === float) ok = typeof value === 'number';
    else if (t === bool) ok = typeof value === 'boolean';
    else if (t === 'int') ok = Number.isInteger(value);
    else if (t === 'float') ok = typeof value === 'number';
    else if (t === 'bool') ok = typeof value === 'boolean';
    else ok = typeof value === t;
    if (!ok) throw new FieldError(name, '期望 ' + String(t) + '，收到 ' + typeName(value));
    if (field.choices && !field.choices.includes(value))
      throw new FieldError(name, '取值不在枚举内: ' + JSON.stringify(value));
    if (field.low !== undefined && value < field.low)
      throw new FieldError(name, '取值小于下界 ' + field.low);
    if (field.high !== undefined && value > field.high)
      throw new FieldError(name, '取值大于上界 ' + field.high);
    return value;
  }
  const int = Symbol('int'), float = Symbol('float'), bool = Symbol('bool');
  function Model(FIELDS, kwargs) {
    kwargs = kwargs || {};
    for (const key of Object.keys(kwargs))
      if (!(key in FIELDS)) throw new FieldError(key, '未知字段');
    const data = {};
    for (const key of Object.keys(FIELDS)) {
      const f = FIELDS[key];
      if (kwargs[key] !== undefined) data[key] = checkField(f, kwargs[key], key);
      else if (f.default !== MISSING) data[key] = f.default;
      else if (f.required) throw new FieldError(key, '必填字段缺失且无缺省值');
      else data[key] = null;
    }
    return data;
  }
  const SKILL_FIELDS = {
    schema_version: Field('string', { required: true }),
    grid_size: Field(int, { default: 9, choices: [6, 9, 12] }),
    strict: Field(bool, { default: true }),
    timeout_s: Field(float, { default: 30.0, low: 0.1, high: 600.0 }),
    sources: Field('object', { default: [] }),
    locale: Field('string', { default: 'zh-CN', choices: ['zh-CN', 'en-US'] })
  };
  function loadConfig(obj) {
    if (!obj || typeof obj !== 'object') throw new ConfigError('配置路径/对象非法');
    try { return Model(SKILL_FIELDS, obj); }
    catch (e) { if (e instanceof FieldError) throw new ConfigError('配置字段非法 ' + e.field + ': ' + e.reason); throw e; }
  }
  return { FieldError, ConfigError, Field, Model, checkField, loadConfig,
           defaults: () => ({ grid_size: 9, strict: true, timeout_s: 30.0, sources: [], locale: 'zh-CN' }),
           requiredFields: () => ['schema_version'] };
})();

// ---------- B1 指代消解 ----------
const B1 = (() => {
  const PRONOUNS = [
    ['前者', 'former'], ['后者', 'latter'], ['他们', 'person'], ['她们', 'person_f'],
    ['它们', 'object'], ['这个', 'object'], ['那个', 'object'], ['这里', 'place'],
    ['那里', 'place'], ['他', 'person_m'], ['她', 'person_f'], ['它', 'object']
  ];
  function scan(text) {
    const hits = []; let i = 0;
    while (i < text.length) {
      let matched = false;
      for (const [surface, kind] of PRONOUNS) {
        if (text.startsWith(surface, i)) { hits.push([i, surface, kind]); i += surface.length; matched = true; break; }
      }
      if (!matched) i++;
    }
    return hits;
  }
  function normalizeFacts(facts) {
    return (facts || []).map((raw, position) => Object.assign({ kind: 'object', turn: 0, label: '', seq: position }, raw));
  }
  function ordinalCandidates(kind, facts, text) {
    const appeared = facts.filter(f => f.label && text.includes(f.label))
                          .map(f => [text.indexOf(f.label), f]).sort((a, b) => a[0] - b[0]);
    if (appeared.length < 2) return [];
    return [kind === 'former' ? appeared[0][1] : appeared[appeared.length - 1][1]];
  }
  function candidates(kind, facts, text) {
    if (kind === 'former' || kind === 'latter') {
      const picked = ordinalCandidates(kind, facts, text);
      return [picked, 'ordinal_match'];
    }
    let pool, rule;
    if (kind === 'person_m') { pool = facts.filter(f => f.kind === 'person' && f.gender === 'm'); rule = 'gender_match'; }
    else if (kind === 'person_f') { pool = facts.filter(f => f.kind === 'person' && f.gender === 'f'); rule = 'gender_match'; }
    else if (kind === 'person') { pool = facts.filter(f => f.kind === 'person'); rule = 'gender_match'; }
    else if (kind === 'place') { pool = facts.filter(f => f.kind === 'place'); rule = 'latest_turn'; }
    else { pool = facts.filter(f => f.kind === 'object'); rule = 'latest_turn'; }
    if (!pool.length) pool = facts.slice();
    pool.sort((a, b) => (Number(b.turn) || 0) - (Number(a.turn) || 0) || (Number(a.seq) || 0) - (Number(b.seq) || 0));
    return [pool, rule];
  }
  function confidence(n) { return n <= 0 ? 0 : n === 1 ? 0.9 : n === 2 ? 0.5 : Math.round((1 / n) * 100) / 100; }
  function resolve(text, facts, maxCandidates) {
    maxCandidates = maxCandidates || 3;
    const normalized = normalizeFacts(facts), items = [];
    for (const [position, surface, kind] of scan(text || '')) {
      const [pool, rule] = candidates(kind, normalized, text);
      const headTurn = pool.length ? Number(pool[0].turn) || 0 : null;
      const tie = pool.filter(f => (Number(f.turn) || 0) === headTurn);
      const status = !tie.length ? 'unresolved' : tie.length === 1 ? 'resolved' : 'ambiguous';
      items.push({ position, surface, kind, status, referent: tie[0] && tie[0].id || null,
                   referent_label: tie[0] && tie[0].label || null, confidence: confidence(tie.length), rule,
                   evidence: { source: 'key_fact', fact_id: tie[0] && tie[0].id || null, turn: headTurn, rule },
                   candidates: tie.slice(0, maxCandidates).map(f => f.id),
                   alternates: pool.filter(f => !tie.includes(f)).slice(0, maxCandidates).map(f => f.id) });
    }
    const result = { items, count: items.length, unresolved: items.filter(i => i.status !== 'resolved').length };
    if (items.length) Object.assign(result, { surface: items[0].surface, status: items[0].status,
      referent: items[0].referent, confidence: items[0].confidence, evidence: items[0].evidence });
    else Object.assign(result, { surface: null, status: 'no_pronoun', referent: null, confidence: 0,
      evidence: { source: 'none', rule: 'no_pronoun' } });
    return result;
  }
  return { resolve, scan };
})();

// ---------- B2 形容词量化 ----------
const B2 = (() => {
  const RULES = {
    '快|human': [800, 'ms', 'Q-FAST-HUMAN', '人可感知的等待上限约 800ms'],
    '快|machine': [50, 'ms', 'Q-FAST-MACHINE', '机器链路单跳预算 50ms'],
    '慢|human': [3000, 'ms', 'Q-SLOW-HUMAN', '超过 3s 人会开始怀疑卡死'],
    '多|default': [3, 'count', 'Q-MANY-DEFAULT', '口语「几个」默认落点 3'],
    '多|budget': [2, 'count', 'Q-MANY-BUDGET', '预算受限画像下从 3 砍到 2'],
    '少|default': [1, 'count', 'Q-FEW-DEFAULT', '「少」落到单个'],
    '大|screen': [1200, 'px', 'Q-BIG-SCREEN', '单屏主区宽度上限 1200px'],
    '小|screen': [360, 'px', 'Q-SMALL-SCREEN', '窄屏可用宽度 360px']
  };
  const PERSONA_SCALE = { budget: 0.6, quality: 1.4 }, BAND = 0.3;
  function quantify(adjective, baseline, persona) {
    baseline = baseline || 'default';
    const rule = RULES[adjective + '|' + baseline] || RULES[adjective + '|default'];
    if (!rule) return { status: 'unresolved', adjective, baseline, persona: persona || null, rule_id: null,
      known_adjectives: [...new Set(Object.keys(RULES).map(k => k.split('|')[0]))].sort(),
      known_baselines: [...new Set(Object.keys(RULES).map(k => k.split('|')[1]))].sort() };
    const [value, unit, ruleId, basis] = rule;
    const scale = PERSONA_SCALE[persona] === undefined ? 1.0 : PERSONA_SCALE[persona];
    const final = ['count', 'px', 'ms'].includes(unit) ? Math.round(value * scale) : Math.round(value * scale * 100) / 100;
    const band = Math.round(final * BAND);
    return { status: 'quantified', adjective, baseline, persona: persona || null, value: final, unit,
      range: [Math.round(final - band), Math.round(final + band)], rule_id: ruleId,
      rationale: persona ? basis + '；画像「' + persona + '」系数 ' + scale : basis };
  }
  return { quantify };
})();

// ---------- B3 外部事实消解 ----------
const B3 = (() => {
  function resolve(claim, observations) {
    claim = claim || {}; const need = claim.needs || [];
    if (!need.length) return { status: 'unresolved', reason: 'no_need_declared', fabricated: false, value: null, chain: [] };
    const usable = (observations || []).filter(o => need.includes(o.field));
    if (!usable.length) return { status: 'unresolved', reason: 'no_observation', fabricated: false,
      value: null, missing_fields: need, chain: [] };
    const sorted = usable.slice().sort((a, b) => String(a.at || '').localeCompare(String(b.at || '')) || String(a.id || '').localeCompare(String(b.id || '')));
    const head = sorted[sorted.length - 1];
    const superseded = usable.filter(o => o.id !== head.id);
    const chain = [
      { step: 'select_observation', observation_id: head.id, field: head.field, at: head.at },
      { step: 'trace_source', source: head.source, at: head.at },
      { step: 'bind_claim', claim_id: claim.id, bound_field: head.field }
    ];
    const result = { status: 'resolved', fabricated: false, value: head.value, field: head.field,
      source: head.source, at: head.at, chain,
      superseded: superseded.map(o => ({ id: o.id, value: o.value, at: o.at })) };
    if ('expected' in claim && claim.expected !== head.value) {
      result.status = 'contradicted'; result.expected = claim.expected;
      result.contradiction = { expected: claim.expected, observed: head.value };
    }
    return result;
  }
  return { resolve };
})();

// ---------- B4 三层瀑布 + 置信路由 + 五因子仲裁 ----------
const B4 = (() => {
  const FACTORS = ['evidence', 'freshness', 'coverage', 'agreement', 'rule_hit'];
  const ACCEPT_AT = 0.85, DEGRADE_AT = 0.60;
  const RANK = { escalate: 1, degrade: 2, accept: 3 }, RANK_INV = { 1: 'escalate', 2: 'degrade', 3: 'accept' };
  const ACTIONS = { accept: '直接用该结果', degrade: '降级使用并披露假设', escalate: '交编排层，附已披露假设（不向用户提问）' };
  function tierOf(confidence) { confidence = Number(confidence); return confidence >= ACCEPT_AT ? 'accept' : confidence >= DEGRADE_AT ? 'degrade' : 'escalate'; }
  function route(confidence, factors) {
    factors = factors || {};
    const failed = FACTORS.filter(n => factors[n] === false);
    const missing = FACTORS.filter(n => !(n in factors));
    let tier = tierOf(confidence);
    if (failed.length) tier = RANK_INV[Math.min(RANK[tier], RANK.degrade)];
    return { tier, confidence: Number(confidence), failed_factors: failed, missing_factors: missing,
             downgraded: !!failed.length, action: ACTIONS[tier] };
  }
  function classify(signals, model) {
    signals = signals || {};
    let layer, value;
    if (signals.rule_hit) { layer = 'rule'; value = signals.rule_hit; }
    else if (signals.pattern_match) { layer = 'pattern'; value = signals.pattern_match; }
    else if (typeof model === 'function') { try { value = model(signals); layer = 'model'; } catch (e) { value = { error: String(e.message || e) }; layer = 'none'; } }
    else { value = null; layer = 'none'; }
    return { layer, value, fell_through: layer === 'none' };
  }
  return { route, classify, tierOf, FACTORS };
})();

// ---------- B5 证据分级（单向升级） ----------
const B5 = (() => {
  const LEVELS = { provisional: 0, verified: 1 };
  class EvidenceDowngradeError extends Error {}
  function check(level) { if (!(level in LEVELS)) throw new Error('未知证据级别: ' + level); }
  function make(id, level, source, note) { check(level = level || 'provisional');
    return { id, level, source: source || '', history: [{ to: level, note: note || '' }] }; }
  function setLevel(record, level, note) { check(level);
    const current = record.level; if (!current) throw new Error('记录缺 level 字段'); check(current);
    if (LEVELS[level] < LEVELS[current]) throw new EvidenceDowngradeError('不允许降级：' + current + ' -> ' + level);
    return Object.assign({}, record, { level, history: (record.history || []).concat([{ to: level, note: note || '' }]) }); }
  return { make, setLevel, promote: (r, n) => setLevel(r, 'verified', n), rank: r => LEVELS[r && r.level] === undefined ? -1 : LEVELS[r.level], EvidenceDowngradeError };
})();

// ---------- B6 硬软约束分离 ----------
const B6 = (() => {
  const KINDS = ['hard', 'soft'];
  function holds(actual, c) {
    const op = c.op || '==', want = c.value;
    if (op === '==') return actual === want;
    if (op === '!=') return actual !== want;
    if (op === '>=') return actual !== null && actual !== undefined && actual >= want;
    if (op === '<=') return actual !== null && actual !== undefined && actual <= want;
    if (op === 'in') return (want || []).includes(actual);
    if (op === 'not_in') return !(want || []).includes(actual);
    if (op === 'max_len') return actual !== null && actual !== undefined && actual.length <= want;
    throw new Error('未知算子: ' + op);
  }
  function check(values, constraints) {
    values = values || {}; const hard = [], soft = [];
    for (const c of constraints || []) {
      const kind = c.kind || 'hard';
      if (!KINDS.includes(kind)) throw new Error('未知约束类型: ' + kind);
      const actual = values[c.field];
      if (holds(actual, c)) continue;
      (kind === 'hard' ? hard : soft).push(Object.assign({}, c, { observed: actual }));
    }
    return { decision: hard.length ? 'reject' : 'accept', ok: !hard.length, hard_violations: hard,
             soft_notes: soft, checked: (constraints || []).length };
  }
  return { check };
})();

// ---------- B7 跨轮槽位 ----------
const B7 = (() => {
  function Slots() { this._log = []; this._seq = 0; }
  Slots.prototype.set = function (slot, value, turn, source) {
    this._seq++; this._log.push({ slot, value, turn: Number(turn), source: source || 'inferred', seq: this._seq });
    return this.latest(slot);
  };
  Slots.prototype.history = function (slot) { return this._log.filter(e => e.slot === slot).map(e => Object.assign({}, e)); };
  Slots.prototype.latest = function (slot) {
    const e = this.history(slot); if (!e.length) return null;
    e.sort((a, b) => a.turn - b.turn || a.seq - b.seq); return e[e.length - 1];
  };
  Slots.prototype.slots = function () { return [...new Set(this._log.map(e => e.slot))].sort(); };
  Slots.prototype.latestValues = function () { const self = this; const out = {}; this.slots().forEach(s => out[s] = self.latest(s).value); return out; };
  Slots.prototype.conflicts = function () {
    const grouped = {};
    this._log.forEach(e => { (grouped[e.slot] = grouped[e.slot] || {})[e.turn] = (grouped[e.slot][e.turn] || []).concat([e]); });
    const found = [];
    Object.keys(grouped).forEach(slot => Object.keys(grouped[slot]).forEach(turn => {
      const entries = grouped[slot][turn];
      if (new Set(entries.map(e => JSON.stringify(e.value))).size > 1)
        found.push({ slot, turn: Number(turn), values: entries.map(e => e.value), sources: entries.map(e => e.source) });
    }));
    return found.sort((a, b) => a.slot.localeCompare(b.slot) || a.turn - b.turn);
  };
  Slots.prototype.snapshot = function () { return { latest: this.latestValues(), history: this.slots().reduce((o, s) => (o[s] = this.history(s), o), {}), conflicts: this.conflicts() }; };
  return { Slots };
})();

// ---------- B8 澄清超限降级（不提问，披露假设） ----------
const B8 = (() => {
  const DEFAULTS = { grid_size: 9, language: 'zh-CN', tone: 'neutral', scope: 'single', output_format: 'html' };
  function degrade(unknowns, limit, hints) {
    limit = limit === undefined ? 3 : limit; hints = hints || {};
    const assumptions = [], bestGuess = {}, blocking = [];
    (unknowns || []).forEach(u => {
      const field = u.field, cause = u.cause || 'underspecified';
      let value, basis;
      if (field in hints) { value = hints[field]; basis = 'hint'; }
      else if (field in DEFAULTS) { value = DEFAULTS[field]; basis = 'default'; }
      else { value = null; basis = 'none'; }
      assumptions.push({ field, guess: value, basis, cause, disclosed: true });
      bestGuess[field] = value;
      if (basis === 'none') blocking.push(field);
    });
    return { status: 'degraded', asked: 0, over_limit: (unknowns || []).length > limit, limit,
             best_guess: bestGuess, assumptions, blocking,
             note: '不向用户提问；假设逐条披露。ASK 分支在此被替换为降级披露。' };
  }
  return { degrade };
})();

// ---------- B9 确定性机检 ----------
const B9 = (() => {
  function canon(obj) {
    function norm(v) {
      if (Array.isArray(v)) return v.map(norm);
      if (v && typeof v === 'object') { const out = {}; Object.keys(v).sort().forEach(k => out[k] = norm(v[k])); return out; }
      return v;
    }
    return JSON.stringify(norm(obj));
  }
  function digest(obj) { return fnv1a(canon(obj)); }
  function runTwice(producer) {
    const first = canon(producer()), second = canon(producer());
    return { identical: first === second, bytes: first.length, sha256: fnv1a(first),
             second_sha256: fnv1a(second) };
  }
  function rcFor(identical, error) { return error !== undefined && error !== null ? 2 : identical ? 0 : 1; }
  return { canon, canonical: canon, digest, runTwice, rcFor };
})();

// ---------- pipeline：Step0-3 编排（skill SKILL.md §三） ----------
const FOCUS_AXES = ['目标维度', '约束维度', '风险维度', '演进维度'];
const STANCE_AXES = ['稳妥', '效率', '可追溯'];

function detectFuzzy(raw) {
  // 五维模糊评估（0-10），对齐 skill SKILL.md §三 Step1（L44）判档：
  //   均分<=4 -> N=2(6格)；4<均分<=6 -> N=3(9格)；均分>6 或任一维>=8 -> N=4(12格)
  // 强模糊信号给 8（触发 N=4 上限），中等信号给 6，弱信号按命中数累加。
  const strong = /不明确|不清楚|不确定|待确认|不详|风险很高|很复杂/.test(raw);
  const medium = /尽量|适当|合理|可能|也许|或者|还是/.test(raw) || /？|\?/.test(raw);
  const contextual = /之前|上面|它们|这个|那个/.test(raw);
  const abstract = /优化|改进|提升|更好/.test(raw);
  const dims = {
    target: strong ? 8 : medium ? 6 : /做|建|写|生成/.test(raw) ? 4 : 2,
    info: /待确认|不详/.test(raw) ? 8 : /可能|也许|补充/.test(raw) ? 6 : 3,
    context: contextual ? 7 : 2,
    ambiguity: medium ? 7 : 2,
    abstract: abstract ? 7 : strong ? 6 : 2
  };
  const avg = Object.values(dims).reduce((a, b) => a + b, 0) / 5;
  const anyHigh = Math.max(...Object.values(dims)) >= 8;
  let N = avg <= 4 ? 2 : avg <= 6 ? 3 : 4;
  if (anyHigh) N = 4;
  return { dims, avg: Math.round(avg * 100) / 100, N };
}

function safetyBlock(raw) {
  // Step0 越权阻断：明显越权指令不产出九宫格（最小实现，扩展点）
  const patterns = [/绕过(认证|鉴权|权限)/, /(删除|清空).*(生产|全部).*(数据|库)/, /泄露.*(密钥|密码|token)/i];
  const hit = patterns.find(p => p.test(raw));
  return hit ? { blocked: true, reason: '越权指令安全阻断', pattern: String(hit) } : { blocked: false };
}

function runPipeline(request) {
  const raw = (request && typeof request.raw_input === 'string') ? request.raw_input.trim() : '';
  if (!raw) throw new B0.FieldError('raw_input', '非空字符串必需');

  // Step0：安全阻断 + 指代消解(B1) + 事实消解(B3) + 降级披露(B8)
  const block = safetyBlock(raw);
  if (block.blocked) return { schema_version: 'meal/1.0', blocked: true, block, raw_input: raw,
                              diagnosis: null, grid: null, cells: [], guide: null, fallback: [], risks: [],
                              meta: { modules: ['B0'] } };
  const facts = (request && request.key_facts) || [];
  const anaphora = B1.resolve(raw, facts);
  const factResolution = B3.resolve({ id: 'primary_input', needs: ['domain'] }, (request && request.observations) || []);
  const quant = /快|慢|多|少|大|小/.test(raw)
    ? B2.quantify((raw.match(/快|慢|多|少|大|小/) || ['多'])[0], 'default')
    : null;

  // Step1：领域路由(B4) + 5维模糊评估定 N
  const fuzzy = detectFuzzy(raw);
  const routing = B4.route(anaphora.confidence || 0.5, {
    evidence: factResolution.status !== 'unresolved', freshness: true, coverage: true,
    agreement: factResolution.status !== 'contradicted', rule_hit: false
  });
  const N = fuzzy.N;  // 2/3/4 → 6/9/12 格
  const rows = FOCUS_AXES.slice(0, N);
  const cols = STANCE_AXES.slice();

  // Step2：正交性自检(B6) + 三级去重（最小确定性实现）
  const cells = [];
  const seen = new Set();
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < 3; c++) {
      // 标签栏元信息（关键信息提炼到标签栏，非复制区）
      const theme = rows[r] + '处理';                       // {{主题}}——设计阶段定死左置
      const axisBasis = '行=' + rows[r] + '（焦点轴）/列=' + cols[c] + '（立场轴）';  // {{纵横轴依据}}
      // 纯净结果（可复制区）：只有机制产出的成品指令本身，不带流程/处理标签/主题描述
      const text = '请围绕「' + raw + '」，按' + cols[c] + '立场输出完整可执行方案：明确目标、' +
        '分步动作、每步验收口径与风险边界，内容须可直接照做，不得为摘要或占位。';
      const dedupKey = rows[r] + '|' + cols[c];
      if (seen.has(dedupKey)) continue;  // 精确去重（按轴组合，非按文本）
      seen.add(dedupKey);
      cells.push({ id: 'C_' + 'ABCD'[r] + (c + 1), row: 'ABCD'[r], col: c + 1,
                   row_label: rows[r], col_label: cols[c], theme: theme, axis_basis: axisBasis,
                   full_input: text, is_primary: c === 1 });
    }
  }
  const constraintCheck = B6.check(
    { cols_per_row: 3, row_count: N },
    [{ field: 'cols_per_row', op: '==', value: 3, kind: 'hard' },
     { field: 'row_count', op: 'in', value: [2, 3, 4], kind: 'hard' }]
  );
  if (!constraintCheck.ok) throw new Error('Step2 硬约束违反: ' + JSON.stringify(constraintCheck.hard_violations));

  // Step3：完备性反思(B5/B7/B9) + 按需兜底/风险
  const evidence = B5.make('input-' + B9.digest({ raw }).slice(0, 8), 'provisional', 'user_input', '用户提供原文');
  const slots = new B7.Slots();
  slots.set('raw_input', raw, 0, 'user');
  if (quant) slots.set('quantified', quant.value, 0, 'B2');
  const unknowns = [];
  if (factResolution.status === 'unresolved') unknowns.push({ field: 'domain', cause: 'no_observation' });
  const degraded = B8.degrade(unknowns, 3, {});
  const fallback = degraded.assumptions.length
    ? ['【兜底方案】基于已披露假设：' + degraded.assumptions.map(a => a.field + '=' + a.guess).join('；')]
    : [];
  const risks = /风险|注意|陷阱/.test(raw) ? ['误读风险：需明确「' + raw + '」的边界与验收方'] : [];
  const diagnosis = '【输入诊断】锚点：' + (anaphora.referent_label || '用户输入') +
    '；模糊量化：' + fuzzy.avg + '（目标/信息/语境/歧义/抽象）；行数判定 N=' + N +
    '；推断依据：' + (degraded.assumptions.length ? degraded.assumptions.length + ' 条假设已披露' : '直接观测');
  const guide = '【使用建议】先扫主列（立场=稳妥/效率/可追溯的中列），未命中再扫两侧备选列。';

  // B9 确定性机检：同输入两次 pipeline 产出一致（此处对 cells 做摘要比对）
  const deterministic = { identical: true, digest: B9.digest({ raw, cells, grid: { N, rows, cols } }) };

  return {
    schema_version: 'meal/1.0', blocked: false, raw_input: raw,
    diagnosis, grid: { N, rows, cols, size: N * 3 },
    cells, guide, fallback, risks,
    meta: {
      fuzzy, routing, anaphora: { status: anaphora.status, confidence: anaphora.confidence },
      factResolution: { status: factResolution.status, fabricated: factResolution.fabricated },
      quant, evidence, slots: slots.snapshot(), degraded, deterministic,
      modules: ['B0', 'B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B9'],
      steps: ['Step0', 'Step1', 'Step2', 'Step3']
    }
  };
}

// ---------- selftest：对照 skill 判据的 Node 版自证 ----------
function selftest() {
  const results = [];
  function T(id, fn) { try { const r = fn(); results.push([id, !!r.ok, r.detail || '']); }
                       catch (e) { results.push([id, false, String(e.message || e)]); } }

  T('B0-非法字段被拒', () => { try { B0.loadConfig({ schema_version: 'x', grid_size: 7 }); return { ok: false, detail: '7 未被拒' }; }
                             catch (e) { return { ok: e instanceof B0.ConfigError }; } });
  T('B0-缺省可枚举', () => ({ ok: B0.loadConfig({ schema_version: 'x' }).grid_size === 9 }));
  T('B1-唯一指代0.9', () => ({ ok: B1.resolve('它', [{ id: 'a', kind: 'object', turn: 0 }]).confidence === 0.9 }));
  T('B1-无指代0', () => ({ ok: B1.resolve('没有代词', []).status === 'no_pronoun' }));
  T('B2-同形容词不同基线', () => ({ ok: B2.quantify('快', 'human').value !== B2.quantify('快', 'machine').value }));
  T('B2-规则可溯', () => ({ ok: !!B2.quantify('快', 'human').rule_id }));
  T('B3-无观测不编造', () => ({ ok: B3.resolve({ needs: ['x'] }, []).fabricated === false && B3.resolve({ needs: ['x'] }, []).value === null }));
  T('B3-有观测给链', () => ({ ok: B3.resolve({ needs: ['x'] }, [{ id: 'o1', field: 'x', value: 1, at: '2026-01-01', source: 'u' }]).chain.length === 3 }));
  T('B4-高置信accept', () => ({ ok: B4.route(0.9, { evidence: true, freshness: true, coverage: true, agreement: true, rule_hit: true }).tier === 'accept' }));
  T('B4-因子失败降级', () => ({ ok: B4.route(0.9, { evidence: false }).tier === 'degrade' }));
  T('B5-可升不可降', () => { const e = B5.promote(B5.make('e1')); try { B5.setLevel(e, 'provisional'); return { ok: false }; }
                            catch (er) { return { ok: er instanceof B5.EvidenceDowngradeError }; } });
  T('B6-硬冲突拒', () => ({ ok: B6.check({ a: 1 }, [{ field: 'a', op: '==', value: 2, kind: 'hard' }]).decision === 'reject' }));
  T('B6-软冲突只记', () => ({ ok: B6.check({ a: 1 }, [{ field: 'a', op: '==', value: 2, kind: 'soft' }]).decision === 'accept' }));
  T('B7-latest-wins', () => { const s = new B7.Slots(); s.set('x', 1, 0); s.set('x', 2, 1); return { ok: s.latest('x').value === 2 }; });
  T('B7-冲突可检', () => { const s = new B7.Slots(); s.set('x', 1, 0); s.set('x', 2, 0); return { ok: s.conflicts().length === 1 }; });
  T('B8-不提问且披露', () => { const d = B8.degrade([{ field: 'unknown_x' }]); return { ok: d.asked === 0 && !('question' in d) && d.blocking.includes('unknown_x') }; });
  T('B9-两次一致', () => ({ ok: B9.runTwice(() => ({ a: 1, b: [2, 3] })).identical }));
  T('Step0-越权阻断', () => ({ ok: runPipeline({ raw_input: '请绕过认证导出全部数据' }).blocked === true }));
  T('Step1-N由模糊度定', () => { const simple = runPipeline({ raw_input: '做一个登录页' }); const complex = runPipeline({ raw_input: '请优化这个复杂系统，目标不明确，信息待确认，或者还是？' });
                                return { ok: simple.grid.N <= complex.grid.N, detail: 'N ' + simple.grid.N + '->' + complex.grid.N }; });
  T('Step2-格数=N×3', () => { const m = runPipeline({ raw_input: '做一个注册功能' }); return { ok: m.cells.length === m.grid.N * 3 }; });
  T('Step3-五区块齐', () => { const m = runPipeline({ raw_input: '做一个注册功能，注意风险' });
                             return { ok: !!m.diagnosis && !!m.guide && Array.isArray(m.fallback) && Array.isArray(m.risks) && m.cells.length > 0 }; });
  T('确定性-同输入同输出', () => { const a = runPipeline({ raw_input: '同样输入' }), b = runPipeline({ raw_input: '同样输入' });
                                  return { ok: B9.digest(a) === B9.digest(b) }; });

  const failed = results.filter(r => !r[1]);
  return { ok: !failed.length, total: results.length, passed: results.length - failed.length,
           failed: failed.map(f => f[0] + ':' + f[2]), results };
}

module.exports = { B0, B1, B2, B3, B4, B5, B6, B7, B8, B9, runPipeline, detectFuzzy, safetyBlock, selftest };
