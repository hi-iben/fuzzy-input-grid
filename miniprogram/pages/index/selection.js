let selectionSink = null;

function registerSelectionSink(fn) { selectionSink = fn; }

function getCurrentSelection(ctx) {
  const row = ctx.data.primaries[ctx.data.primaryIndex];
  return row ? row.slots[ctx.data.slotIndex] : null;
}

function emitSelection(payload) {
  if (typeof selectionSink === 'function') selectionSink(payload);
}

module.exports = {
  registerSelectionSink: registerSelectionSink,
  getCurrentSelection: getCurrentSelection,
  emitSelection: emitSelection
};
