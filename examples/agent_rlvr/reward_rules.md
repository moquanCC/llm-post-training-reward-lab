# Agent/RLVR Trajectory Reward 设计

本目录展示一个轻量的 trajectory 评分样例，用于对应 Long horizon agentic RL 中的多步任务轨迹收集与 reward 设计。

## 评分维度

- 任务完成度：最终是否解决用户目标。
- 步骤效率：是否在 `max_steps` 内完成任务。
- 工具/动作合理性：action 是否与当前 thought 和 observation 匹配。
- 错误恢复：出现错误后是否能调整策略。
- 最终答案质量：是否清楚、具体、可执行。

## 训练场景迁移

这些规则可以用于：

- 筛选高质量 agent 轨迹。
- 构造 preference pair。
- 对比不同策略模型在多步任务上的稳定性。
- 为 RLVR 或 verifier 提供可解释评分信号。
