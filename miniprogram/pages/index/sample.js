const payload = {
  schema_version: 'gfig-ui/2.0',
  raw_input: '帮我整理一套可复用的周报协作流程',
  generated_at: '2026-11-12T10:00:00+08:00',
  grid: { primary_count: 3, slots: ['left_alt', 'primary', 'right_alt'] },
  cells: [
    {
      id: 'P1-left_alt', primary_index: 0, slot: 'left_alt', slot_index: 0,
      is_primary: false, label: 'P1 · 备选左', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。重点在汇总速度：要求周五下午四点前完成全员收集、五点前产出合并稿，避免反复催填；请给出以固定字段与自动拼接为核心的完整实施方案，包含字段定义、超时提醒的替代做法、以及合并稿的复核顺序与异常回退路径。'
    },
    {
      id: 'P1-primary', primary_index: 0, slot: 'primary', slot_index: 1,
      is_primary: true, label: 'P1 · 主结果', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。当前团队每周五各自用文档写周报，格式不统一、汇总耗时约两小时；目标是从零搭建一套轻量模板与提交顺序，覆盖本周完成事项、阻塞事项、下周计划三类内容，要求单人填写不超过十分钟，并给出可直接执行的落地步骤、负责人分工与首轮试跑的验收口径。'
    },
    {
      id: 'P1-right_alt', primary_index: 0, slot: 'right_alt', slot_index: 2,
      is_primary: false, label: 'P1 · 备选右', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。重点在过程留痕与可追溯：每份周报须保留提交时间、修改记录与确认人，汇总稿须能回溯到原始条目；请给出以版本记录与责任划分为核心的完整实施方案，包含留存位置、归档周期、以及抽查核对时的逐项比对口径。'
    },
    {
      id: 'P2-left_alt', primary_index: 1, slot: 'left_alt', slot_index: 0,
      is_primary: false, label: 'P2 · 备选左', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。团队分布在两个时区，无法安排固定同步会议；请给出以异步提交与轮流复核为核心的完整实施方案，包含提交窗口、复核人轮换规则、跨时区延迟的处理办法，以及需要升级到同步沟通时的触发条件与记录格式。'
    },
    {
      id: 'P2-primary', primary_index: 1, slot: 'primary', slot_index: 1,
      is_primary: true, label: 'P2 · 主结果', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。当前三个小组各自汇总后再由项目负责人拼接，口径经常冲突、重复内容多；目标是建立跨组统一的输入口径与合并规则，覆盖进度、依赖、阻塞三类信息，要求不增加额外会议，并给出可直接使用的字段表、合并顺序与冲突裁决口径。'
    },
    {
      id: 'P2-right_alt', primary_index: 1, slot: 'right_alt', slot_index: 2,
      is_primary: false, label: 'P2 · 备选右', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。现有工具链包含文档表格与即时消息两类入口，信息常分散；请给出以单一入口收敛、其余入口只作提醒为核心的完整实施方案，包含入口选择判据、历史数据迁移顺序、以及过渡期内双轨并行的停启条件与验收标准。'
    },
    {
      id: 'P3-left_alt', primary_index: 2, slot: 'left_alt', slot_index: 0,
      is_primary: false, label: 'P3 · 备选左', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。成员反馈现有周报重复填写同一事项、耗时偏高；请给出以一处填写多处复用为核心的完整实施方案，包含信息归属判据、重复条目的合并规则、以及在不丢失上下文前提下缩短篇幅的具体做法与验收标准。'
    },
    {
      id: 'P3-primary', primary_index: 2, slot: 'primary', slot_index: 1,
      is_primary: true, label: 'P3 · 主结果', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。希望通过周报持续观察交付节奏，而不是只留存档；目标是定义三类可复算的度量项与采集方式，覆盖按期完成率、阻塞时长与外部依赖数量，要求口径稳定、不依赖主观评价，并给出首月基线测算步骤与复盘时的解读边界。'
    },
    {
      id: 'P3-right_alt', primary_index: 2, slot: 'right_alt', slot_index: 2,
      is_primary: false, label: 'P3 · 备选右', content_kind: 'full_input',
      full_input: '帮我整理一套可复用的周报协作流程。希望阻塞事项能在周内被看见，而不是周五汇总时才暴露；请给出以途中更新与周五确认两段式为核心的完整实施方案，包含触发更新的条件、责任人分工、以及汇总时如何保留途中记录与最终结论的对应关系。'
    }
  ]
};

module.exports = payload;
