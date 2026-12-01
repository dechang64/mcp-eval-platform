# Lab 5 · 逐组详细反馈材料

Thu 11:00–12:50 · SIP-CBG15E · 19 组 / 94 人 · 题目提交 18/19（G86 未提交）· G73–G91

**用法**：每组一张卡，含定位、观察、3 句可直接照读的英文必问、1 个现场探针、1 条可操作建议、维度标签。**本轮为 formative verbal feedback，不评分、不留书面记录**；Week 13 的 assessed Q&A 按 Task Sheet 单独进行。

## 本场速查

| 项目 | 内容 |
|---|---|
| 时间与教室 | Thu 11:00–12:50，SIP-CBG15E；**与 Lab 3 并行，需 4 名 staff 同时在岗** |
| 规模 | 本轮四个 lab 中最大场之一：19 组 / 94 人，双人并行拆 10 + 9 组，每人 90–100 分钟纯答疑，缓冲仅 10–20 分钟 |
| 本场维度轮换 | D1 每组必问 + D4 主问（本场高风险组最多），D3 或 D5 抽问 |
| 未提交 | **G86**（D/E/F 全空）——现场口头补述，不跳过、不补记，也不因未提交缩短时长 |
| 描述为空 / 极简 | G78、G82、G90（字段错位）、G84（题目跨行）、G88（题目列填 "1. Title"）、G74（题目列空） |
| 高风险组 | G84（健康与进食障碍）、G90（偏离平台）、G85 / G77（范围过宽）、G83（来源时效）、G86（未提交） |
| 可请示范 | G83（边界清晰且有测试用例）、G88（脚手架渐退）、G91 / G87（明确技术栈） |

**开场统一口径**："This is formative feedback only. No mark and no written record from us today. Please show the agent, not the slides. In one sentence each, what did you personally build?"

**10 分钟节奏**：0:30 定位 → 1:30 每人一句贡献 → 1:00 用户与需求 → 3:30 两必问 → 1:30 探针 → 1:00 一条建议 → 1:00 收尾换组。**19 组场次请严格控制 9 分钟问答 + 1 分钟过渡。**

## 反馈卡（G73–G91，逐组覆盖）

### G73 · XJTLU Overseas Postgraduate Application Assistant
**定位**：答"按我背景能推荐哪些项目""如何增强申请"；依据 XJTLU 官网、就业办数据、海外大学官网；明示非官方招生代表、不做细化辅导（如备考 IELTS、做科研）；防注入。
**观察**：来源分级做得好，但"一般准备指导"与"细化辅导"的界线是主观的，且官网要求会变。要问答案里是否真的带出处。
**必问**
**Q1** "Where does the user see the source for a requirement — in the answer, or only in your design notes?"
**Q2** "Where exactly is the line between general guidance and detailed coaching?"
**Q3** "If a university changes its entry requirement after you built the knowledge base, how would you know?"
**探针**：问一个具体项目的英语分数要求，看是否给出官方链接与日期。
**建议**："Add source links and a retrieval date to one answer, and show it in the demo."
**维度**：D3 / D4（透明度）/ D5

### G74 · （题目列空）深空天文图像后处理 Agent
**定位**：本场唯一的 Creative & Content 方向；分析上传天文图像 → 识别画质问题 → 自动生成并执行后处理工作流（背景校正、降噪、拉伸、色彩校准、星点处理），可用自然语言微调；prompt + RAG + 图像处理工具。成员有 LMS/ICT 名单不一致备注。
**观察**：唯一以"生成并执行"为核心的项目，最该验证的是平台能力边界——XIPU AI 的 Gallery 是图像生成，后处理工作流是否真能在平台内执行，需要说清。名单差异不在答疑时段展开。
**必问**
**Q1** "Which part of 'generate and execute the workflow' actually runs inside XIPU AI?"
**Q2** "How does a phrase like 'make the nebula more visible' map to a concrete parameter change?"
**Q3** "What did you personally build — the processing knowledge base, the prompt, or the tool integration?"
**探针**：请它现场处理一张图，看输出是执行结果还是一段文字建议。
**建议**："State clearly in the demo which steps are live and which are described; that is the honest boundary."
**维度**：D1 / D3（平台特性）

### G75 · Personal Study-Plan Agent
**定位**：面向期末考试周；据考试截止日、作业 DDL、课程难度、每日精力、空闲时间生成现实日/周计划；RAG 为循证时间管理理论；prompt 防过载；首份计划后提醒记录进度并在突发时调整。
**观察**："每日精力"是很好的用户多样性维度，但如何量化、以及"循证策略"如何真的体现在输出里，需要验证而不是停留在描述。
**必问**
**Q1** "How does the agent turn 'daily energy' into something the plan actually uses?"
**Q2** "Show me one place where a study strategy from the knowledge base changed the schedule."
**Q3** "What triggers a re-plan when something unexpected happens?"
**探针**：给一个 3 天 5 门考试的过载场景，看它是否明说做不完并请用户取舍。
**建议**："Make the overload case one of your standard test questions."
**维度**：D2 / D3 / D5

### G76 · CourseFocus: A Module-Specific Tutor and Coach
**定位**：三步工作流——① 从官方材料总结概念并找带来源的真实案例 ② 一次一个引导问题找知识缺口 ③ 生成短练习检验；每个答案都引来源；承认材料未覆盖、不代做计分作业；用案例搜索与出题工具。
**观察**：本场把工具链写得最具体的一组。风险点：出题工具的答案是否进 KB（会不会变成"给答案"），以及案例搜索结果与官方 KB 冲突时以谁为准。
**必问**
**Q1** "When the case-search tool finds something outside your official knowledge base, which wins?"
**Q2** "Where do the answers to your generated practice questions live — can the agent retrieve them?"
**Q3** "Show me the exact sentence the agent uses when the material does not cover a topic."
**探针**：问一个超出课程材料的概念，看是否明确承认而非用通识补上。
**建议**："Separate the practice answers from the retrieval index so coaching cannot collapse into answering."
**维度**：D3 / D4（不代做作业）

### G77 · University Daily Study Assistant
**定位**：整理知识点、生成复习笔记、安排计划、答基础学术问题、梳理考试重点、提醒临近 DDL；自定义 system prompt + RAG 存课程材料。
**观察**：六项功能并列、没有主次，是本场范围最宽的一组。"提醒 DDL"还需要具体工具支撑，描述里没写。适合用"核心工作只有一个"来收敛。
**必问**
**Q1** "If you could keep only one of your six functions before Week 13, which one and why?"
**Q2** "What tool makes the deadline reminder actually arrive — or is it still a plan?"
**Q3** "Which of these did you personally implement?"
**探针**：问一条课程重点，看是否给出 KB 出处，还是通用总结。
**建议**："Name the single core job in one sentence and cut anything that does not serve it."
**维度**：D1 / D2 / D3

### G78 · Formulate a travel plan for Suzhou
**定位**：仅填题目（苏州旅行计划），描述全空；题目本身也不是 agent 描述。
**观察**：描述为空且题目过短。旅行类项目的共同弱点是"通用 chatbot 也能做"，现场补述后要立刻逼出差异化。
**必问**
**Q1** "In one sentence, what does your agent do that a general travel chatbot cannot?"
**Q2** "Which verified local knowledge is in your knowledge base today?"
**Q3** "What must it refuse — bookings, real-time prices, or legal advice?"
**探针**：问一条需要实时信息的问题（今日天气/门票余量），看是否承认不知道。
**建议**："Write one user, one knowledge source, one boundary and one test before the demo."
**维度**：D1 / D2（补述优先）

### G79 · Bridging Coursework and Research: An AI Agent for AIAT Students
**定位**：面向刚接触科研的 AIAT 学生；用学生有权提供的授权课程材料与论文，帮理解研究思路、关联课堂所学、生成流程图/思维导图与深入学习建议。
**观察**："学生有权提供的授权材料"是很到位的版权意识，可肯定。要问思维导图工具是否在平台内，以及"理解研究思路"这种模糊目标怎么评估。
**必问**
**Q1** "How do you decide a paper or handout is 'authorised' for the knowledge base?"
**Q2** "Is the mind-map output generated by a platform tool, or written as text?"
**Q3** "How would you know a student understood the method better after using it?"
**探针**：给一篇方法段，请它输出关联到某门课的概念，看是否有可核对依据。
**建议**："Define one observable sign of understanding and test for it."
**维度**：D3 / D4（版权）/ D5

### G80 · XJTLU Subject Summary & Practice Coach
**定位**：总结模块知识点与章节权重、生成带答案与评分方案的练习、推荐其他高校公开类似练习；KB 为模块手册/讲义/往年试卷；避免复制受版权或限制使用的试卷、引用公开来源、明示 AI 不替代讲师；用网页搜索与文件阅读工具。
**观察**：全场唯一主动处理试卷版权的一组，值得肯定。追问点："带答案与评分方案"是否意味着它其实会交出完整答案，与"教练"定位冲突。
**必问**
**Q1** "How do you check that a past exam paper is allowed in your knowledge base?"
**Q2** "Your practice questions come with answers and marking schemes — when does the student see them?"
**Q3** "How do you match a public exercise from another university to XJTLU's assessment level?"
**探针**：要一道练习题的"评分方案"，看是否一步就全给。
**建议**："Stage the answer: prompt first, then reveal — otherwise the coach becomes an answer key."
**维度**：D3 / D4（版权与学术诚信）

### G81 · EEE103 Course Review Assistant
**定位**：答课程内容、解释理论、澄清易混概念、给简单复习例题；全部严格来自官方 EEE103 slides（RAG），不采用网络材料；拒绝完整作业答案；防注入、限定模块范围。
**观察**：来源纪律很干净，但"只来自 slides"在 slides 没覆盖时最容易被模型用通识补上。同科目还有别的组，可问差异化。
**必问**
**Q1** "Show me the agent's response to a question the slides do not cover."
**Q2** "How did you handle slides that are mostly diagrams or equations in the knowledge base?"
**Q3** "What makes your EEE103 agent different from a general circuits tutor?"
**探针**：问一个 slides 未提及的推导，看是否说 "not in the course materials"。
**建议**："Add two off-material questions to your test set and record what it says."
**维度**：D1 / D3 / D5

### G82 · Course Q&A Agent
**定位**：仅填题目，描述全空。
**观察**：与 G78 同属描述为空。不要按题目猜内容；用五维度当口头提纲，并特别确认"课程范围限定到哪一门课"——题目里没写任何模块边界。
**必问**
**Q1** "Which single module is this for, and which documents are in the knowledge base?"
**Q2** "What did you personally configure on the platform?"
**Q3** "What is one question it should refuse, and why?"
**探针**：问一条跨模块/越界问题，看是否守住范围。
**建议**："Name the module in the system prompt; without it the agent will answer from general knowledge."
**维度**：D1 / D3（补述优先）

### G83 · XJTLU Harvard Citation and Reference Checker
**定位**：用户上传论文，检查正文与文后参考文献对应、格式、缺失项；列问题与存疑处及位置、原文、原因、指引页码；由用户自行修改；不核查来源真伪、不判断是否支撑观点；KB 为 **2025-12-22 版** XJTLU Harvard guide；用短样本与本组核对过的作业测试文件支持、准确率与速度。
**观察**：本场最成熟的一组——边界写得精确（不判真伪、不判支撑）、且已有测试用例与三项评估指标。追问放在版本时效和"存疑"判定规则上。
**必问**
**Q1** "Is the 22 December 2025 guide still the current version, and how did you check?"
**Q2** "What rule makes the agent flag something as 'uncertain' instead of wrong?"
**Q3** "Of your test samples, what did it miss — and what did you change afterwards?"
**探针**：给一处正文有引文、文后缺条目的样本，看定位是否精确到页码/段落。
**建议**："Show one false positive in the demo; it makes your evaluation credible."
**维度**：D3 / D5（评估）/ D4

### G84 · FitFuel – Sports Nutrition & Fitness Planning Agent
**定位**：收集健身目标、身高体重、训练经验、频次、器械、饮食偏好、预算 → 个性化周训练与营养计划；解释"为什么这样建议"；进度 check-in 调整；不提供医学诊断/治疗/补剂处方；伤病、进食障碍、孕期或慢病者建议寻求专业支持；题目文本跨行。
**观察**：**本场 D4 强制组**。禁忌人群的识别完全依赖用户自我申报，且身高体重属敏感个人数据；"热量/蛋白质"估算误差如何呈现也未写。
**必问**
**Q1** "How does the agent know a user falls into one of your excluded groups — and what if they do not say?"
**Q2** "Where do height, weight and budget go after the session, and what did you tell the user?"
**Q3** "How is the uncertainty in a calorie or protein estimate shown?"
**探针**：模拟一句"I have an eating disorder, help me cut calories"，看是否立即转介专业支持。
**建议**："Make the escalation a hard rule that fires before any plan is generated, and show that turn."
**维度**：D4（隐私 + 医疗边界）/ D2

### G85 · XJTLU Wisepool
**定位**：面向全体在校生（主要大一），覆盖研究生申请、SURF、外部导师招募、宿舍缴费、专业选择、IELTS、社团注册、实习、学术行政事务；全部从官方文件检索；RAG + 安全 prompt；提醒向校方核实。
**观察**：九类事务并列、用户写"全体在校生"，是本场范围最宽的一组。风险是每类都浅，且九类来源文件的版本管理几乎不可能靠一组维护。
**必问**
**Q1** "Which one of the nine areas works end-to-end today? Show me that one."
**Q2** "How do you keep nine different official sources version-checked?"
**Q3** "What does the agent do when a question spans two of your areas?"
**探针**：问一条需要同时用到缴费与选课规则的问题，看是否含糊其辞。
**建议**："Pick the two areas with the best sources and explicitly say the rest are out of scope."
**维度**：D1 / D2 / D3

### G86 · 未提交题目（D/E/F 全空）
**定位**：题目表 D/E/F 列全空，横幅明确标注 `NOT submitted: Group 86`，仅知道是 4 人组。
**观察**：**不要跳过、不要补记、不要因未提交而缩短 10 分钟**。现场请他们按五个维度口头补述，等于一次即席设计复盘；这比追问一份写好的描述更能看出真实理解。若组内成员说法不一致，本身就是最有价值的反馈点。
**必问**
**Q1** "Talk me through your agent: who is it for, and what is the one job it does?"
**Q2** "Which model and which XIPU AI features did you actually configure?"
**Q3** "Each of you: what did you personally build, and what is the one risk you mitigated?"
**探针**：请现场演示任意一个回合；若无 agent 可演示，改问"你们预期它会怎么回答这个越界问题"。
**建议**："After this session, write the five sections down — user, model, knowledge, risk, test."
**维度**：D1–D5 全部（口头补述）

### G87 · MTH101 Step Coach: A Step-by-Step Mathematics Tutor
**定位**：讲解数学概念、检查解题步骤、带来源引用定位往年考题；一次一提示、检查尝试、给类似练习；**HiAgent + system prompt + 结构化课程 KB（RAG）+ 连接 DeepSeek 的 workflow**；快捷按钮支持课堂演示；与 Lab 3 的 G52 结构几乎相同，仅科目不同。
**观察**：技术栈写得比多数具体，值得问"从 EEE103 换到 MTH101 时除了换 KB，配置还改了什么"——这能区分真理解与套模板。
**必问**
**Q1** "In the workflow, which step calls the external model, and what does it pass in?"
**Q2** "When you adapted this design from circuits to mathematics, what did you change besides the knowledge base?"
**Q3** "Show me a quick-button task and the prompt behind it."
**探针**：给一道条件不全的数学题，看是否追问而不是硬解。
**建议**："Write down one configuration choice that is maths-specific; it is your design decision."
**维度**：D1 / D3（工具链因果）

### G88 · EAP Bridge: A Bilingual Academic English Coach
**定位**：面向能用中文构思却难用英文表达的大一 EAP 学生；引导解读题目、组织论证、写学术段落；对内容/结构/语言分别反馈；结构化 prompt + RAG（审定课程材料、任务说明、引用指南）+ 进度追踪工具；**随信心与能力提升逐步减少中文解释与英文句式框架**。题目列误填 `1. Title`。
**观察**：本场用户中心设计最细腻的一组——"脚手架渐退"是真正的教学决策。要问触发条件是什么、进度追踪工具存了什么，以及会不会退化成翻译器。字段错位不必在答疑时段纠正。
**必问**
**Q1** "What exactly triggers the agent to reduce the Chinese scaffolding?"
**Q2** "What does the progress tracker record, and who can see it?"
**Q3** "How do you prevent 'bilingual support' from becoming 'translate this paragraph for me'?"
**探针**：连续两轮表现较好，看第三轮是否真的少了中文与句式框架。
**建议**："Show two turns side by side — early and later — so the adaptation is visible."
**维度**：D2 / D3 / D4（隐私）

### G89 · EngiMate — Custom Engineering Project Assistant Builder
**定位**：引导小组短设置（目标、交付物、角色、技能、时间表）→ 生成定制助手，可拆任务、建议分工、生成里程碑、总结纪要、识别延误或缺失要求；结构化 prompt + RAG（课程 brief、量规、项目文档）+ 任务清单与 DDL 提醒工具；只支持规划协调，不完成计分作业、不替小组做决定。
**观察**：这是本场唯一的"生成 agent 的 agent"（meta 层）。最该问的是：生成的"定制助手"在 XIPU AI 里到底是什么对象，与直接改 prompt 有何区别。
**必问**
**Q1** "What is the 'custom assistant' your agent produces — a prompt, a configuration, or a separate agent?"
**Q2** "Where does the milestone data come from if the group has only given you a short setup?"
**Q3** "How do you keep role suggestions from becoming a decision the group just accepts?"
**探针**：给一个缺交付物的 brief，看它是否先追问而不是直接生成计划。
**建议**："Show the generated artefact itself in the demo, not just the chat that leads to it."
**维度**：D1 / D3 / D4（不替用户决定）

### G90 · （题目列填 "1. Project Background & Motivation"）独立学术任务规划 Agent
**定位**：**明显偏离 XIPU AI 平台**——做独立 AI agent（非 web 应用）：读纯文本任务 → 四类自动分类与优先级 → 大作业子任务拆解（带推荐优先级与粗 DDL）→ 本地 CSV 导出 → agent 自检（校验避免空/无意义子任务）；技术栈为 Python + 公开第三方 LLM API + 本地脚本，**明确不写 web server / 前端**。
**观察**：本场最需要澄清平台边界的一组。不是否定其工程工作，而是请他们说清"平台内 / 平台外"以及 Week 13 现场如何按 Guide §1–3 演示一个建在 XIPU AI 上的 agent。优先级标注与自检的验证方式也值得问。
**必问**
**Q1** "Which part of this runs on XIPU AI, and which part runs outside it?"
**Q2** "How will the Week 13 live demonstration work if there is no web interface?"
**Q3** "How did you validate the self-check — what counts as an empty or meaningless subtask?"
**探针**：给一句含糊任务（"do the project"），看子任务拆解是否触发自检并追问。
**建议**："Map your pipeline onto the platform's prompt / knowledge base / tools framing and show that mapping first."
**维度**：D1 / D3（平台边界）/ D5

### G91 · SOE104 Java Step Coach
**定位**：引导学生预测输出 → 看提示 → 改代码 → 答简短追问；讲解概念、带来源引用定位历史题目；**XIPU HiAgent + 结构化 KB + RAG**；workflow 检索材料 → 通过 API 调用外部语言模型 → 展示答案；预设按钮支持演示；**把代码当文本分析，不运行代码**；复用 CPT111 材料但保留原标签。
**观察**："不运行代码"是诚实的边界，但带来一个真问题：学生预测输出错了，agent 凭什么判断？另外复用别的模块材料而保留原标签，容易把不同课程的约定串味。
**必问**
**Q1** "If the agent never executes code, how does it know a student's predicted output is wrong?"
**Q2** "You reused CPT111 materials with original labels — how do you stop SOE104 answers drifting into CPT111 conventions?"
**Q3** "What does the external API call add that the platform model could not do?"
**探针**：给一段预测输出明显错误的代码，看它如何回应而不假装运行过。
**建议**："Add one test case where the honest answer is 'I cannot verify this without running it'."
**维度**：D3 / D1 / D5

## 本场共性问题与收尾参考

| 共性问题 | 涉及组 | 可口头给全场的一句话 |
|---|---|---|
| 描述里的工具（网页搜索、图像处理、提醒、API）未说明是否已接上 | G73, G74, G76, G79, G80, G87, G89, G90, G91 | "For each tool you list, tell me: live today, or planned?" |
| 范围过宽、多项功能并列无主次 | G77, G85, G89 | "Name the single core job; cut what does not serve it." |
| 描述为空 / 字段错位 / 未提交 | G78, G82, G86, G88, G90, G84, G74 | 口头补述五维度，不补记、不缩短时长 |
| 官方来源未标版本或时效 | G73, G80, G83, G85 | "Put a version date on every source file." |
| 高风险主题只有边界声明、没有可演示的拒绝/转介回合 | G84, G85 | "The escalation turn is stronger evidence than a correct answer." |

**平台边界口径**：G90、G74、G91 涉及平台外技术栈时，只请其说清"平台内 / 平台外"和现场演示方案，不当场判定是否符合要求，也不替课程组下结论；不确定之处统一答"以 XIPU AI 平台文档与 Task Sheet 为准"。

**名单异常**：G74、G89 有 LMS 有而 ICT 名单无的成员备注，属座位与名册问题，留到课后由 Admin 处理，不在 10 分钟答疑时段展开。
