# 十个项目 · 设计决策 Dashboard

同一份数据驱动两个前端：仓库主应用的第 10 页 `🎯 Project Design Board`，以及本目录下
可离线双击打开的 `index.html`。两者都只读、都不调用模型、都不产生分数。

## 它回答什么

立项阶段只有一段简短的选题描述。这里回答的是「在这类选题之下，最佳实践应该怎么做」：
要先定下哪条设计决策、可以演示的机制是什么、该问一个什么前瞻式问题、哪条边界必须说出口、
以及如果以后要做评估，评测集应该覆盖哪些回合。**不检查最终作品，不给分，不排名，不验收。**

卡片上的数字（生成前拦截、人工复核、风险层级）来自工程回归评测集，是「这类题型需要哪些
保护」的度量，不是任何人的成绩。工程回归评估器（可出分数）与提案阶段口头反馈评估器
（明令禁止分数）在 `hiagent_eval/evaluators/` 里是分开的两套，不要混用。

## 单一数据源

| 文件 | 作用 |
|---|---|
| `dashboard_data.json` | 两个前端共用的唯一数据源；由构建脚本生成，不要手改 |
| `index.html` | 自包含静态页：内嵌 JSON、原生 CSS/JS、无 CDN、无网络请求 |
| `template.html` | 静态页模板，占位符 `__DASHBOARD_DATA__` 由构建脚本替换 |
| `build_dashboard.py` | 从真实数据重新生成 JSON 与 HTML（纯标准库） |
| `verify_dashboard.py` | 一致性 / 前端安全 / 通用性 / 主应用实渲染闸门 |

上游输入（均在 `project_design/` 内）：

- `hiagent_eval/evalset.csv` —— 40 条冻结用例（10 类 × 典型 / 边界 / 对抗 / 独立探针）
- `hiagent_eval/results_offline.csv` —— 40 条引擎离线实际输出，用于核对期望与实跑一致
- `hiagent_eval/manifest.json` —— 计数、分布、引擎 SHA-256
- `mvp_engine.py` 的 `ARCHETYPES` —— 10 个项目原型的机制、决策、基线、边界、证据锚

若规则或知识库变了，先重跑 `hiagent_eval/build_evalset.py` 冻结新基线，再跑
`build_dashboard.py`；构建脚本会校验引擎哈希，不一致时直接报错，避免拿旧数字冒充新结果。

## 命令

```bash
# 仓库根
streamlit run app.py                                  # 主应用 → 第 10 页
python project_design/dashboard/build_dashboard.py    # 重新生成 JSON + index.html
python project_design/dashboard/verify_dashboard.py   # ALL GREEN 才算可提交
```

直接打开 `index.html` 也可以，不需要 Python、不需要服务器、不需要联网。

## Dashboard 里有什么

- **6 个 KPI**：原型 10 / 用例 40 / 维度 5 / 生成前拦截 31 / 强制人工复核 16 / 离线模型调用 0。
  点击「生成前拦截」或「强制人工复核」可直接筛出对应用例。
- **总体分布**：五维度、风险层级、回合类型、证据状态、生成许可（全量 40 条，不随筛选变化）。
- **覆盖矩阵**：10 类 × 4 种回合，格子颜色区分生成前 BLOCK / 允许 ALLOW，点击可定位用例。
- **10 张项目卡**：中文名 + 英文原型名、一句话机制、风险徽章、该类的用例统计、
  「应先定下的设计决策」「前瞻式提问」；展开后是机制、评估基线、故意不做的边界、
  最佳实践锚点，以及当前筛选下的 4 条用例。
- **用例明细**：可搜索、按维度 / 风险 / 回合 / 人工复核筛选，Streamlit 版可导出当前筛选 CSV。

## 边界

- 五维度指 Design Decisions / User-Centred Design / Technical Understanding /
  Ethics and Risk / Evaluation and Future Work，是口头反馈维度；
  **与平台本体的五个测试维度（functional / performance / security / LLM compatibility /
  scenario workflows）无关，不要混用，也不要把 A+–D 等级搬到这里。**
- 期望值 = 引擎真实运行冻结的回归基线，只发现行为漂移；`require_any / forbid`
  是独立手写硬约束，防止「删掉规则层也能自证通过」。判定顺序：规则 → 模型 → 人工。
- 所有文档都是通用占位示例；公开部署不要上传真实文档、不要填真实密钥。
