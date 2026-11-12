const AXIS_LOCK_THRESHOLD = 12;
const MOVE_STEP_THRESHOLD = 12;
const PRIMARY_SLOT = 1;

function clamp(n, lo, hi) { return Math.max(lo, Math.min(hi, n)); }

function startTouch(e) {
  const p = e.touches[0];
  return { x: p.clientX, y: p.clientY, axis: null, delta: 0 };
}

function lockAxis(touch, e) {
  if (!touch || touch.axis) return touch;
  const p = e.touches[0];
  const dx = p.clientX - touch.x;
  const dy = p.clientY - touch.y;
  if (Math.abs(dx) < AXIS_LOCK_THRESHOLD && Math.abs(dy) < AXIS_LOCK_THRESHOLD) return touch;
  const axis = Math.abs(dy) >= Math.abs(dx) ? 'vertical' : 'horizontal';
  return { x: touch.x, y: touch.y, axis: axis,
           delta: axis === 'vertical' ? -dy : -dx };
}

function applyStep(touch, state) {
  if (!touch || !touch.axis || Math.abs(touch.delta) < MOVE_STEP_THRESHOLD) return null;
  const step = touch.delta > 0 ? 1 : -1;
  if (touch.axis === 'vertical') {
    return {
      primaryIndex: clamp(state.primaryIndex + step, 0, state.primaryCount - 1),
      slotIndex: PRIMARY_SLOT
    };
  }
  return {
    primaryIndex: state.primaryIndex,
    slotIndex: clamp(state.slotIndex + step, 0, 2)
  };
}

module.exports = {
  AXIS_LOCK_THRESHOLD: AXIS_LOCK_THRESHOLD,
  MOVE_STEP_THRESHOLD: MOVE_STEP_THRESHOLD,
  PRIMARY_SLOT: PRIMARY_SLOT,
  clamp: clamp,
  startTouch: startTouch,
  lockAxis: lockAxis,
  applyStep: applyStep
};
