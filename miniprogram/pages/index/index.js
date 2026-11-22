const normalize = require('./normalize.js');
const gesture = require('./gesture.js');
const selection = require('./selection.js');
const dataSource = require('./data-source.js');
const errors = require('./errors.js');
const flow = require('./flow.js');

const PRIMARY_SLOT = gesture.PRIMARY_SLOT;

/**
 * 分层联动导航（v3 / 用户规范）：
 * - 只输出【当前 primary 组的 3 条】（不是 cells.length 条）；切到 A2/B2/C2 时复用同一组 3 条；
 * - 不带文字：只有圆点 + level（当前=0 亮，两端=1 灰）；
 * - 左右切换同步：level 由 slotIndex 唯一决定，跨组复用同 3 条结构。
 */
function buildNav(cells, primaryIndex, slotIndex) {
  const group = cells.filter(function (c) { return c.primary_index === primaryIndex; });
  // 按 slot_index 排序，保证恒为「左/主/右」三条
  group.sort(function (a, b) { return a.slot_index - b.slot_index; });
  return group.map(function (c) {
    const level = (c.slot_index === slotIndex) ? 0 : 1;
    return {
      id: c.primary_index + '-' + c.slot_index,   // 逻辑位置 id（跨组复用结构）
      primaryIndex: c.primary_index,
      slotIndex: c.slot_index,
      level: level,
      active: (level === 0)
    };
  });
}

Page({
  data: { primaries: [], primaryIndex: 0, slotIndex: PRIMARY_SLOT,
          primaryCount: 0, loadError: null, loading: false, navCells: [] },
  _touch: null,

  onLoad(options) {
    // 优先消费输入页 emit 的已生成 payload（事件通道，不触发 wx 跳转）。
    const emitted = flow.consumeGenerated();
    if (emitted) {
      this.renderPayload(emitted);
      return;
    }
    // M1 只调 M5；M5 决定 sample / generated（T2 B3）。
    // 默认 sample 保持既有真机外观不变；generated 模式需显式传入 raw_input。
    const mode = (options && options.mode) || 'sample';
    const req = {
      mode: mode,
      raw_input: options && options.raw_input,
      primaryCount: options && options.primaryCount
    };
    this.loadPayload(req);
  },

  onShow() {
    // 从输入页返回时补位消费（onLoad 未触发的场景）
    const emitted = flow.consumeGenerated();
    if (emitted && !this.data.primaries.length) this.renderPayload(emitted);
  },

  renderPayload(payload) {
    const primaries = normalize.normalize(payload);   // M3 统一校验点
    const cells = normalize.flatten(primaries);
    this.setData({
      primaries: primaries,
      primaryIndex: 0,
      slotIndex: PRIMARY_SLOT,
      primaryCount: payload.grid.primary_count,
      navCells: buildNav(cells, 0, PRIMARY_SLOT),
      loading: false,
      loadError: null
    });
    return primaries;
  },

  loadPayload(req) {
    const self = this;
    self.setData({ loading: true, loadError: null });
    return dataSource.load(req).then(function (payload) {
      // renderPayload 内含 M3 校验；不符即抛错，M1 不 setData 半成品（T2 §八）
      return self.renderPayload(payload);
    }).catch(function (err) {
      const fe = errors.fromError(err, 'M1');
      // 保留现场（primaries 不动），不生成内容、不回退样例
      console.error('[form2] load failed', fe.toJSON());
      self.setData({ loading: false, loadError: fe.toJSON() });
      return null;
    });
  },

  currentCell() {
    const row = this.data.primaries[this.data.primaryIndex];
    return row ? row.slots[this.data.slotIndex] : null;
  },

  onTouchStart(e) { this._touch = gesture.startTouch(e); },
  onTouchMove(e) { this._touch = gesture.lockAxis(this._touch, e); },
  onTouchEnd() {
    const t = this._touch;
    this._touch = null;
    const next = gesture.applyStep(t, this.data);
    if (next) {
      const cells = normalize.flatten(this.data.primaries);
      next.navCells = buildNav(cells, next.primaryIndex, next.slotIndex);
      this.setData(next);
    }
  },

  onNavTap(e) {
    const ds = e.currentTarget.dataset;
    const pi = Number(ds.primary), si = Number(ds.slot);
    if (!Number.isInteger(pi) || !Number.isInteger(si)) return;
    const cells = normalize.flatten(this.data.primaries);
    this.setData({ primaryIndex: pi, slotIndex: si,
                   navCells: buildNav(cells, pi, si) });
  },

  onPrimaryChange(e) { if (e.detail.source === 'touch') return; },
  onSlotChange(e) { if (e.detail.source === 'touch') return; },

  onContentEdit(e) {
    const ds = e.currentTarget.dataset;
    const pi = Number(ds.pi), si = Number(ds.si);
    const v = (e.detail && e.detail.value) || '';
    if (!Number.isInteger(pi) || !Number.isInteger(si)) return;
    const primaries = this.data.primaries.map(function (row, i) {
      if (i !== pi) return row;
      return Object.assign({}, row, { slots: row.slots.map(function (c, j) {
        return j === si ? Object.assign({}, c, { full_input: v }) : c;
      }) });
    });
    this.setData({ primaries: primaries });  // 编辑写回当前卡（复制即取编辑后内容）
  },

  onCopy() {
    const cell = this.currentCell();
    if (cell) wx.setClipboardData({ data: cell.full_input });
  },

  noop() {},

  getCurrentSelection: selection.getCurrentSelection,
  registerSelectionSink: selection.registerSelectionSink
});
