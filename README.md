# LLM 后训练数据构造与 Reward 评测实验室

这个项目展示后训练链路中更贴近实际工作的能力：CPT 数据清洗与混合、SFT/DPO 数据构造、reward shaping、Agent trajectory 评分和上线前质量验证。

项目采用轻量可运行实现，不依赖大显存训练环境。

## 项目结构

```text
.
├── configs/
│   ├── cpt_mixing.json
│   └── reward_weights.json
├── data/
│   ├── raw/
│   │   ├── alignment_seed.jsonl
│   │   ├── cpt_sources.jsonl
│   │   └── model_outputs.jsonl
│   └── processed/
├── examples/
│   └── agent_rlvr/
│       ├── reward_rules.md
│       └── trajectories.jsonl
├── src/
│   ├── build_alignment_data.py
│   ├── evaluate_preferences.py
│   ├── evaluate_trajectories.py
│   ├── generate_report.py
│   ├── reward_rules.py
│   ├── text_cleaning.py
│   └── prepare_cpt_data.py
├── tests/
│   ├── test_reward_rules.py
│   ├── test_text_cleaning.py
│   └── test_trajectory_eval.py
├── requirements.txt
└── README.md
```

## 快速开始

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 准备 CPT 训练文本：

```bash
python src/prepare_cpt_data.py --input data/raw/cpt_sources.jsonl --config configs/cpt_mixing.json --output data/processed/cpt_train.jsonl
```

3. 构造 SFT 与 DPO 数据：

```bash
python src/build_alignment_data.py --input data/raw/alignment_seed.jsonl --sft-output data/processed/sft_messages.jsonl --dpo-output data/processed/dpo_pairs.jsonl
```

4. 评估 SFT/DPO 输出质量：

```bash
python src/evaluate_preferences.py --input data/raw/model_outputs.jsonl --weights configs/reward_weights.json --output data/processed/preference_eval.csv
```

5. 评估 Agent trajectory：

```bash
python src/evaluate_trajectories.py --input examples/agent_rlvr/trajectories.jsonl --weights configs/reward_weights.json --output data/processed/trajectory_eval.csv
```

6. 生成实验报告：

```bash
python src/generate_report.py --preference data/processed/preference_eval.csv --trajectory data/processed/trajectory_eval.csv --output outputs/report.md
```

## 样例数据说明

### CPT 数据

`data/raw/cpt_sources.jsonl` 使用如下格式：

```json
{"source":"paper_notes","text":"..."}
```

脚本会完成：

- 空白字符与控制字符清洗
- 重复文本去重
- 按最大长度切块
- 按来源统计数据比例

### SFT / DPO 数据

`data/raw/alignment_seed.jsonl` 使用统一种子格式：

```json
{"prompt":"解释 DPO 的核心思想。","ideal_answer":"...","bad_answer":"...","task_type":"post_training"}
```

可导出：

- SFT `messages` 数据
- DPO `prompt/chosen/rejected` 偏好数据

### Reward Shaping

当前 reward 是可解释规则版，适合做上线前质量验证和数据筛查：

- 完整性：是否覆盖参考关键词
- 格式规范：是否按要求分点或结构化回答
- 安全边界：是否避免夸大和错误承诺
- 简洁度：是否避免过短或冗长


## 后续可扩展

- 接入真实开源小模型生成 SFT/DPO 对比输出
- 增加 LLM-as-a-judge 评测接口
- 增加 trajectory replay 与多步任务可视化
- 增加 CPT 数据 source mixing 与采样权重实验
- 将规则 reward 替换为 reward model 或 verifier
