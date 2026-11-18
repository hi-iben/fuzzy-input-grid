const normalize = require('./normalize.js');
const gesture = require('./gesture.js');
const selection = require('./selection.js');
const dataSource = require('./data-source.js');
const errors = require('./errors.js');
const flow = require('./flow.js');

const PRIMARY_SLOT = gesture.PRIMARY_SLOT;

/** 扁平导航项：cells.length 项，当前高亮，点击写回双游标（不持第二份状态）。 */
function buildNav(cells, primaryIndex, slotIndex) {
  return cells.map(function (c) {
    return {
      id: c.id,
      label: c.label,
      primaryIndex: c.primary_index,
      slotIndex: c.slot_index,
      active: (c.primary_index === primaryIndex && c.slot_index === slotIndex)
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

  onCopy() {
    const cell = this.currentCell();
    if (cell) wx.setClipboardData({ data: cell.full_input });
  },

  noop() {},

  getCurrentSelection: selection.getCurrentSelection,
  registerSelectionSink: selection.registerSelectionSink
});
