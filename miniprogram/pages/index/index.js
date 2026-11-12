const normalize = require('./normalize.js');
const gesture = require('./gesture.js');
const selection = require('./selection.js');

const PRIMARY_SLOT = gesture.PRIMARY_SLOT;

Page({
  data: { primaries: [], primaryIndex: 0, slotIndex: PRIMARY_SLOT, primaryCount: 0 },
  _touch: null,

  onLoad() {
    const payload = require('./sample.js');
    const primaries = normalize.normalize(payload);
    this.setData({
      primaries: primaries,
      primaryIndex: 0,
      slotIndex: PRIMARY_SLOT,
      primaryCount: payload.grid.primary_count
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
