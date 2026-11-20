/**
 * projector.js — 视图投影器（P2）
 *
 * 职责：把 engine 产出的完整中间产物 meal（五区块 + B0-B9 执行痕迹）
 *       投影为 gfig-ui/2.0 载荷——**只显示 9±3 卡**，其余区块照常运行但不显示。
 *
 * 纪律（用户诉求核心）：
 *   - 机制在 engine 内 100% 执行（诊断/建议/兜底/风险/模糊评估都已产出）；
 *   - 视图层只消费 projector 的输出，看不到其余区块（不是"没生成"，是"不投影"）；
 *   - gfig-ui/2.0 契约不污染：不往 payload 塞 _debug 等非契约字段（默认严格）。
 */
'use strict';

const SLOTS = ['left_alt', 'primary', 'right_alt'];

/**
 * @param {object} meal - engine.runPipeline 的完整产物
 * @param {{keepDebug?:boolean}} options - keepDebug=true 时附 _engine_trace（仅调试，不进视图）
 * @returns {object} gfig-ui/2.0 payload
 */
function project(meal, options) {
  if (!meal || meal.blocked) {
    const err = new Error('ENGINE_BLOCKED_OR_EMPTY');
    err.meal = meal;
    throw err;
  }
  if (!meal.grid || !Array.isArray(meal.cells) || meal.cells.length !== meal.grid.N * 3)
    throw new Error('MEAL_GRID_MISMATCH');

  // 只投影 cells → gfig-ui/2.0；主/备语义由 engine 的 C_{行}{列} 映射
  const cells = meal.cells.map(function (c) {
    const slotIndex = Math.max(0, SLOTS.indexOf(c.col_label === '稳妥' ? 'left_alt'
      : c.col_label === '效率' ? 'primary' : 'right_alt'));
    const pIdx = 'ABCD'.indexOf(c.row);
    return {
      id: 'P' + (pIdx + 1) + '-' + SLOTS[slotIndex],  // gfig-ui/2.0 §2.1: P{p}-{slot}
      primary_index: pIdx,
      slot: SLOTS[slotIndex],
      slot_index: slotIndex,
      is_primary: c.is_primary === true,
      label: 'P' + ('ABCD'.indexOf(c.row) + 1) + ' · ' +
             (slotIndex === 1 ? '主结果' : slotIndex === 0 ? '备选左' : '备选右'),
      view_theme: c.theme || (c.row_label + '处理'),                 // 标签栏主题（设计阶段定死左置）
      view_axis: c.axis_basis || ('行=' + c.row_label + '/列=' + c.col_label),  // 标签栏纵横轴依据
      content_kind: 'full_input',
      full_input: c.full_input
    };
  });

  const payload = {
    schema_version: 'gfig-ui/2.0',
    raw_input: meal.raw_input,
    generated_at: 'engine-driven',
    grid: { primary_count: meal.grid.N, slots: SLOTS.slice() },
    cells: cells
  };
  // 其余区块（diagnosis/guide/fallback/risks/meta）已随 engine 执行完毕，
  // 但按用户诉求"视图层只展示 9±3 卡"，默认不进入 payload。
  if (options && options.keepDebug) {
    payload._engine_trace = {
      diagnosis: meal.diagnosis, guide: meal.guide,
      fallback: meal.fallback, risks: meal.risks,
      meta: { fuzzy: meal.meta.fuzzy, steps: meal.meta.steps, modules: meal.meta.modules }
    };
  }
  return payload;
}

module.exports = { project, SLOTS };
