const normalize = require('./normalize.js');
const gesture = require('./gesture.js');
const selection = require('./selection.js');
const dataSource = require('./data-source.js');
const errors = require('./errors.js');

const PRIMARY_SLOT = gesture.PRIMARY_SLOT;

Page({
  data: { primaries: [], primaryIndex: 0, slotIndex: PRIMARY_SLOT,
          primaryCount: 0, loadError: null, loading: false },
  _touch: null,

  onLoad(options) {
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

  loadPayload(req) {
    const self = this;
    self.setData({ loading: true, loadError: null });
    return dataSource.load(req).then(function (payload) {
      // M3 校验；不符即抛错，M1 不 setData 半成品（T2 §八）
      const primaries = normalize.normalize(payload);
      self.setData({
        primaries: primaries,
        primaryIndex: 0,
        slotIndex: PRIMARY_SLOT,
        primaryCount: payload.grid.primary_count,
        loading: false,
        loadError: null
      });
      return primaries;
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
    if (next) this.setData(next);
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
