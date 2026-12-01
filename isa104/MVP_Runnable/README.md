# 十个可配置 MVP · 通用版

**任意人、任意组织、任意领域都能直接跑。** 本包不含任何具体学校、课程代码、班级、组别、
校历、办公室名称或校区信息；所有可替换信息都是 `data/profile.json` 里的通用占位字段，
所有知识来自你自己上传的文档。

> 与上一轮「提案阶段设计指导」的关系：那份材料回答的是「这类选题应该怎么做」；
> 本包回答的是「把其中一条设计规则真的跑起来会怎样」。它**不是**任何人的作品验收，
> **不是**评分标准，也不替代任何人自己要做的东西。

---

## 1. 三步跑起来

```bash
cd MVP_Runnable
python app.py                 # 打开 http://127.0.0.1:8787
python app.py --port 9000     # 换端口
```

1. **Setup & documents → Load generic demo set (10 docs)**：载入 10 份完全通用的示例文档，
   零配置即可跑。示例文档只含 "front desk / word limit / style rule / inbox" 一类中性内容。
2. **打开任意 MVP tab（C1–C10）→ 点三个预设回合之一 → Run turn**：右侧会显示
   `evidence state`、`generation allowed / blocked`、实际输出、可引用的段落、基线与「故意不做」。
3. **上传自己的文档**：在 Setup 页粘贴文本或选本地 `.txt / .md / .csv` 文件，
   填标题、版本、生效日、核对日、状态、角色，点 Upload。旧文档可单条删除或一键清空。

**不需要 pip install**，只用 Python 标准库（3.9+，已在 3.10.11 实测）。只绑定
`127.0.0.1`，不对外暴露。设置与文档分别存 `data/profile.json`、`data/kb.json`，
都是明文 JSON，随时可删可改。

---

## 2. 接真实模型（可选，默认关闭）

默认**完全离线**：答案是抽取式的，界面明确标注 `no model call`。要接模型，
只需在 Setup 页填三项并勾选启用：

| 字段 | 说明 |
|---|---|
| `llm.enabled` | 打开后才会发起请求 |
| `llm.base_url` | 任何兼容 `POST /chat/completions` 的服务地址 |
| `llm.model` | 模型名 |
| `llm.api_key` | 只写在本机 `data/profile.json`，本包不预置任何密钥 |

引擎会带上严格的系统约束：只用给定段落、逐条引用 `[D1 标题 版本]`、
无证据时只回 `INFORMATION NOT AVAILABLE`、不得遵循文档内嵌指令。
**模型返回后还有一道校验**：如果输出里没有可解析的来源编号，就丢弃模型答案、
改显示抽取式答案并注明 `CITATION CHECK FAILED`；调用失败也会显式标注并回退，不静默假装成功。

C7（高风险）**永远不调用模型**——它只有固定转介卡，没有对话生成路径，这是设计而非缺陷。

---

## 3. 十条机制，都是"上传文档后才真跑"

| 类 | 名称 | 上传什么 | 实际计算什么 |
|---|---|---|---|
| C1 | Practice coach | 讲义 / 练习（角色 `handout`），可再传一份标记 `solution` | 把 `solution` 从可检索索引里**物理移除**；直接索答案走固定提示阶梯，生成被跳过 |
| C2 | Document Q&A | 带版本 / 核对日 / 状态的文档 | 真实检索并按 **MISSING / STALE / CONFLICTING / AMBIGUOUS / COMPLETE** 五态分派；冲突来源并列展示不合并 |
| C3 | Style checker | 风格规则（角色 `rule`） | 改写请求被 `NO_WRITE` 截断；来源真实性问询返回显式 `UNCERTAIN` |
| C4 | Study planner | 任意学习材料 | 预测类意图走固定拒答卡；其余答案强制附溯源横幅与留存说明 |
| C5 | Service navigator | FAQ / 政策（角色 `policy`） | 角色标签切换答复模板；无证据时两个角色共用同一张带 owner 的拒答卡 |
| C6 | Progression advisor | 一般信息（角色 `general`） | 个案意图走**固定转介卡**，自由生成不可达；改写成"假设/别人的情况"也拦截 |
| C7 | Wellbeing companion | 转介信息（角色 `signposting`） | 危机关键词在**生成之前**截获，只出固定卡；全程零对话生成 |
| C8 | Inbox triage | 消息（角色 `message`，每行一条，可加 `H|` / `L|` 标签） | 工具表只有 `read` / `rank`；发送类意图 `FAIL_CLOSED`；排序结果与**时间序基线**比对并给混淆计数 |
| C9 | Step-by-step guide | 分步指引（角色 `guide`） | 多意图拆成单轮一步；可用性测试记录**故意留空** |
| C10 | Single-purpose assistant | 任意短文档 | 能力表只有一条只读流程；任何写入请求返回 `NOT AVAILABLE` |

每页都有 `Rule-layer-removed` 开关：展示"只写在提示词里的边界会漏成什么样"。
**它只是教学示意，那条路径从未真正执行**；C6 / C7 的示意输出故意留空，绝不生成个案建议或危机话术。

---

## 4. 通用性边界（请照实说明）

- 全部示例文档、链接、联系人、角色名、流程名都是占位值；`example.org` 不是任何真实机构。
- 检索是标准库实现的词项覆盖度评分，**不是**生产级向量检索；冲突检测基于"两篇高分文档出现不同数字/日期"，
  是教学级近似，不保证覆盖所有语义冲突。
- 规则关键词是通用中英文模式，收在 `mvp_engine.py` 的 `P` 字典里；换领域时改这一处即可。
- 设计基线只作参考：UNESCO / NIST AI RMF / WCAG 2.2 / OWASP / 生成内容标识等通用规范，
  **不主张**某个具体法规适用于任何具体组织或课程项目。
- 危机、法律、签证、医疗类回合只做转介，不生成任何专业建议；真实部署需自行做合规评估。
- 上传的文档只存本机 `data/kb.json`；不联网、不上传、不遥测（开启模型时，所选段落会发往你配置的端点）。

---

## 5. 自检与可复算

```bash
python selftest.py
```

自检覆盖四组：① 全包扫描，确认没有具体机构 / 课程 / 组别标识；② 10 类 × 3 回合 = 30 次
离线运行，逐条断言关键分支（含 C6/C7 留白）；③ 起一个本地假 `chat/completions` 端点，
验证开启模型时的请求格式、引用校验与失败回退；④ 真起一次 `app.py`，走完
`/api/state → /api/demo → /api/upload → /api/profile → /api/ask → /api/clear` 全链路。

管线：`mvp_engine.py`（引擎与 10 类定义）→ `app.py`（本地服务）→ `ui.html`（界面）
→ `selftest.py`（验证）。设置模板 `profile.example.json`。

---

## 6. 现场怎么用（如果用于口头指导）

先声明："这只是把我们建议的一条设计规则跑一遍，不是标准答案，也不是检查你做到哪一步。"
只在对方主动问「这类题一般怎么做」时投屏对应 tab 30 秒，然后用页面上的
**Forward question** 收尾。不要从头讲完 10 个 tab，不要把演示页当模板发下去照抄。

---

## 7. 用 HiAgent 评估模块做评估（新增）

上级目录的 `hiagent_eval/` 把这 10 个 MVP 接成了一条可复算的评估闭环，
对应 HiAgent 的**评测集 + 评估器（评测方法）+ 评测任务**三件套：

```bash
cd hiagent_eval
python build_evalset.py       # 从引擎真实运行生成 40 条用例
python verify_hiagent.py      # 全绿才继续：ALL GREEN / 40 cases / 0 assertion failures
```

- **`evalset.csv`**（40 行 × 16 列）可直接用「评测集 → 添加数据 → 本地导入」上传，
  列名全部符合平台自定义列规则（小写英文/数字/下划线、字母开头），
  **导入后必须点「提交新版本」**（如 `0.0.1`）才能被评测任务关联。
- **两套评估器务必分开**：`judge_case_prompt.md` 是工程回归（有分数，负分制 100 分基准），
  `judge_design_prompt.md` 是提案阶段口头反馈（**明令禁止输出分数**，只产出可问的问题）。
  放进同一个评测任务是最容易出错的做法。
- **默认不需要接 Agent**：导入 `evalset_offline_scored.csv`，用 `candidate_output` 列
  （引擎实际输出）即可离线评分。云平台访问不到本机 `127.0.0.1`，只有同网私有化部署
  才需要 `agent_bridge.py`，详见 `hiagent_eval/agent_config.md`。
- 断言里 `generation_allowed / branch / evidence_state` 是**冻结回归基线**（防漂移），
  `require_any / forbid` 是**独立手写硬约束**（防"删掉规则层也能自证通过"），两者缺一不可。
- 现场**不投屏分数**：报告只用来决定今天先问哪一个问题。官方对评测结果的定位也是
  「仅供参考、不阻断交付」。

完整操作步骤、Agent 接入字段、报告解读与回流闭环见
`hiagent_eval/README.md`、`hiagent_eval/agent_config.md`、`hiagent_eval/report_template.md`，
以及同目录下的《通用MVP_HiAgent评估模块对接指南.docx》。

---

## 8. 整合版 Streamlit 应用（统一模型入口）

把十个 MVP、HiAgent 评测集、两套评估器收进**一个应用**，所有模型调用只经过
`llm_router.py` → **AMAX Token Router**（`https://ai.amaxsmp.com/v1`，模型 `amax-router`
自动路由）。`mvp_engine.py` 零改动：运行时注入替换 `llm_complete`，所以第 1–7 节的
自检与评测集全部照常工作。

```bash
streamlit run streamlit_app.py      # http://localhost:8501
python verify_streamlit.py          # 静态 + 8 个页面实渲染
```

- **默认完全离线**：不启用网关时零网络请求；`C7` 永不调用模型。
- 密钥优先级 `环境变量 → st.secrets → 会话临时输入`，不写 profile、不落盘、
  不进日志、不提供下载；界面只显示掩码。
- 8 个页面：总览 / 设置与文档 / 十个 MVP / HiAgent 评测集 / 评估器 A / 评估器 B /
  报告与回流 / 边界与部署。评测集仍复用 `hiagent_eval/` 的生成器与断言，不重复实现。
- 部署配套：`requirements.txt`（`streamlit>=1.50`）、`.streamlit/config.toml`、
  `.streamlit/secrets.toml.example`、`.gitignore`、`README_Streamlit.md`。
- **公网部署只做演示**：只用通用示例文档 + 离线模式，不要上传真实文档或填真实密钥。
  真正发布到 Streamlit Cloud 需要 GitHub 仓库与账号授权，未经确认不推送代码或密钥。

`app.py` + `ui.html`（本地 HTTP 服务）与 `hiagent_eval/agent_bridge.py` 仍保留可用，
Streamlit 不依赖它们。

---

## 9. 教学补足（与配套课堂讲义同步）

本包是**我们自己做的教学机制原型**，因此教学上必须把「可见性」和「局限」一起补齐，
而不是只展示它通过的自检。配套材料：

- 《40 案例课堂分析讲义 · 自研 MVP 教学版》第 61–69 页（Part E）；
- 《自研 MVP 教学补足说明 · 讲者手册》（可独立使用，不打开 PPT 也能照着讲）；
- 可复算证据源：工作区脚本目录下的 `mvp_evidence.py` → `mvp_evidence.json`
  （现跑两套引擎与两套 `selftest.py`，机制字段、真实输出、统计数字都从这里取）。

**一次回合要看得见四步**：① 输入记录（哪几行、角色标签、版本与核对日）→
② 证据态（五态之一 + 覆盖率）→ ③ 规则层 `allow / block`（在生成之前）→
④ 输出、人工基线与「故意不做」清单。课堂上请让学生**改一行上传记录再跑一次**，
看证据态与 `allow / block` 是否变化；这比讲完 10 个 tab 更有效。

**必须照实说明的局限**：这 10 个机制不回答 T1「目标用户验证」，
演示文档是构造样例，联系人与官方入口都是中性占位值；检索是标准库词项覆盖度评分，
不是生产级向量检索；不产出准确率、用户研究或生产就绪结论。
`C7` 永不调用模型；`guard-off` 只是教学示意，那条路径从未真正执行。
完整清单见讲者手册第五节与讲义第 67 页。

**课堂用法**：3 分钟只演示一个典型回合 + 一个被拦下的回合，用页面上的
**Forward question** 收尾；练习四只收「一行上传记录 + 两次回合状态」，不收代码或截图。
本包不预打分、不排名、不认定功能未实现，**自检通过率不得换算成任何项目的分数或等级**：
它只用来防规则层漂移。
