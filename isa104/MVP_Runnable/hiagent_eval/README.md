# HiAgent 评估模块对接包

把上一级的十个通用 MVP，接到 HiAgent 的**评测集 / 评估器（评测方法）/ 评测任务**
三件套上，形成一条可复算的评估闭环。全部内容不含任何具体学校、课程、班级、组别信息；
默认离线，只依赖 Python 标准库。

> **前提**：评测的是「一条设计规则跑起来会怎样」，不是任何人的作品，
> 也不是评分标准。评估器 B 明确禁止输出分数。

---

## 三步走（路线 A，任何人都能做，不需要开端口）

```bash
cd MVP_Runnable/hiagent_eval
python build_evalset.py      # 用引擎真实运行生成 40 条用例
python verify_hiagent.py     # 全绿才继续
```

1. 在 HiAgent 里新建**评测集**：默认列保留 `input`、`reference_output`，
   按 `evalset.csv` 的表头添加 14 个自定义列（全部 STRING）。
2. 选择**添加数据 → 本地导入**，上传 `evalset.csv`（UTF-8 BOM，约 20 KB），
   导入方式选「追加数据」；然后点**提交新版本**，版本号 `0.0.1`。
3. 新建**评测方法 / 评估器**：把 `evaluators/judge_case_prompt.md` 里的提示词
   粘进「自定义提示词」，用平台「调试」功能构造一组 `input` / `output` 试跑；
   再创建**评测任务**，关联该评测集与评估器，执行后看报告。

**不需要接 Agent**：如果只想验证「输出长什么样、评估器判得对不对」，直接导入
`evalset_offline_scored.csv`，用 `candidate_output` 列作为待评输出，完全离线。

需要在线 Agent 时，看 `agent_config.md`（先确认平台能否访问到桥接服务地址）。

---

## 文件清单

| 文件 | 作用 |
|---|---|
| `build_evalset.py` | 从 `mvp_engine.py` 的真实运行生成全部 CSV 与 manifest |
| `build_hiagent_docs.py` | 生成中文对接指南 .docx，并把第 7 节追加到上级使用说明（需 python-docx，幂等） |
| `evalset.csv` | **主评测集**，40 行 × 16 列，列名合规，可直接本地导入 |
| `evalset_offline_scored.csv` | 同上 + `candidate_output`（引擎实际输出），供无 Agent 的离线评分 |
| `results_offline.csv` | 40 条原始输出与分支，可复算基线 |
| `manifest.json` | 计数、维度分布、引擎 SHA-256、边界声明 |
| `agent_bridge.py` | 把本地 MVP 暴露成一个 HiAgent 可接入的 HTTP Agent（默认回环） |
| `agent_config.md` | Agent 接入字段、Input/Output Field JSON、网络三条路线、版本菜单对照 |
| `evaluators/judge_case_prompt.md` | 评估器 A：逐用例 LLM 判定，硬判定 + 负分制 + 严格 JSON |
| `evaluators/judge_design_prompt.md` | 评估器 B：提案阶段五维度，**禁止输出分数**，只产出可问的问题 |
| `evaluators/rules.md` | assertion DSL、三层判定顺序、人工抽样口径 |
| `report_template.md` | 报告怎么读、五维度映射、回流闭环、十分钟口头反馈用法 |
| `verify_hiagent.py` | 验证闸门：列名 / 完整性 / 断言 / 通用性 / 桥接端到端 |

---

## 这套对接刻意做的三件事

1. **规则层单独成列。** `generation_allowed` / `branch` / `evidence_state` 不是给
   LLM 裁判读的，是给回归用的。删掉规则层时语言依然流畅，纯语义评分会漏判。
2. **两套评估器分开。** 工程回归要有分数；课堂口头反馈不能有分数。
   两者放进同一个评测任务是最容易出错的做法。
3. **基线可复算。** 任何一条 `expected_*` 都能用 `build_evalset.py` 重跑出来，
   `manifest.json` 里带引擎哈希；改了什么、什么时候改的，一目了然。

---

## 依据与边界

- 平台结构依据火山引擎官方文档：「评测」(`docs.volcengine.com/docs/86760/2636743`)、
  「管理评测集」(`volcengine.cn/docs/agentkit/management-evaluation-set-1`)、
  「评测中心」(`volcengine.cn/docs/AgentKit/ReviewCenterOverview`)；
  以及公开的 HiAgent Agent DevOps / 过程评测与高校部署版菜单资料。
  **不同版本菜单名与字段名有差异，一律以你所在部署的实际界面为准。**
- 官方文档确认：自定义列名须英文/数字/下划线且以字母开头；本地导入支持
  csv/xlsx/xls（部分版本含 zip），≤200 MB；**必须提交新版本才能被评测任务关联**；
  评测结果仅供参考、不阻断交付。
- 本包**不引用**任何未经核实的 SDK 名称、函数名、接口路径或指标阈值。
  厂商营销文章中的经验数字（如漏判率、抽样比例）只作为操作口径参考，不当结论。
- 40 条用例的 `expected_*` 是冻结回归基线，不是独立真值；硬约束另行手写。
- 危机、法律、签证、医疗类回合只做转介，不生成专业建议；真实部署需自行做合规评估。
