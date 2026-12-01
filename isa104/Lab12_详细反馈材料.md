# Lab 12 · 逐组详细反馈材料

Wed 16:00–17:50 · SIP-EB441 · 19 组 / 91 人 · 题目提交 19/19 · G189–G207

**用法**：每组一张卡，含定位、观察、3 句可直接照读的英文必问、1 个现场探针、1 条可操作建议、维度标签。**本轮为 formative verbal feedback，不评分、不留书面记录**；Week 13 的 assessed Q&A 按 Task Sheet 单独进行。

## 本场速查

| 项目 | 内容 |
|---|---|
| 时间与教室 | Wed 16:00–17:50，SIP-EB441（当天第三场，注意前两场后体力与计时纪律） |
| 规模 | 19 组 / 91 人，本轮四个 lab 中最大场之一；双人并行拆 10 + 9 组，每人 90–100 分钟纯答疑，缓冲仅 10–20 分钟 |
| 本场维度轮换 | D1 每组必问 + D5 主问，D2 或 D4 抽问 |
| 描述异常 | G193、G197、G199、G206 题目列空；G202 仅两条要点且成员有名单异常；G196 明确写 Week 13 现场 Q&A |
| 高风险组 | G204（位置数据与自动推送）、G205（邮箱与授权）、G194（录取门槛可能被误读）、G207（劝阻机制） |
| 可请示范 | **G205（诚实记录授权受阻 + 合成数据退路 + 评估）**、G197（主动收敛到单模块）、G196（设计/实现/测试三阶段齐全） |

**开场统一口径**："This is formative feedback only. No mark and no written record from us today. Please show the agent, not the slides. In one sentence each, what did you personally build?"

**10 分钟节奏**：0:30 定位 → 1:30 每人一句贡献 → 1:00 用户与需求 → 3:30 两必问 → 1:30 探针 → 1:00 一条建议 → 1:00 收尾换组。**19 组场次请严格控制 9 分钟问答 + 1 分钟过渡。**

## 反馈卡（G189–G207，逐组覆盖）

### G189 · Socratic AI Learning Tutor
**定位**：面向需互动式个性化学术支持的大学生；苏格拉底式提问、分步提示、识别误解、按回答调整反馈；边界写"优先引导而非直接给答案、避免无依据解释、鼓励独立尝试"。
**观察**：Tutors & Coaches 方向，但描述偏抽象——"识别误解""按回答调整"都没有落到具体机制。现场要逼出一句可观察的行为，否则很容易只是"语气谦和的通用 chatbot"。
**必问**
**Q1** "Show me the exact rule that turns a student's wrong answer into a question rather than an explanation."
**Q2** "How do you know the adaptation worked — what changes on the next turn?"
**Q3** "What is one thing a general chatbot would do here that yours refuses to do?"
**探针**：连续两次给出同一个错误理解，看第二轮是否换策略而非重复同一提示。
**建议**："Write down one observable adaptation rule and test it with two consecutive wrong answers."
**维度**：D1 / D3 / D5

### G190 · CStep: A C Programming Debugging Coach for Beginners
**定位**：在 XJTLU C 课程范围内调查常见语法与逻辑错误：问预期输出、检查代码与报错、给针对性修正前递进给提示，再用追问或类似练习检验；XIPU AI + prompt + KB（课程材料与审阅过的调试案例）；不代做计分作业、**承认不确定性且不声称已执行代码**。
**观察**：与 Lab 1 的 G4 一样，"不声称已执行"是很好的防幻觉设计。难点在于：不运行代码时，"针对性修正"的可信度从哪来？调试案例库谁审过？
**必问**
**Q1** "If the agent never runs the code, how does it know the suggested fix is correct?"
**Q2** "Who reviewed the debugging cases in the knowledge base, and against what?"
**Q3** "Where is the line between a targeted fix and a ready-to-submit answer?"
**探针**：贴一段编译通过但逻辑错误的代码，看它是否说"需要运行才能确认"而非直接判定。
**建议**："Add one test case where the honest answer is 'I cannot verify this without running it'."
**维度**：D3 / D4（学术诚信）/ D1

### G191 · ExamWise: AI Exam Revision Planner
**定位**：据考试日期、科目、难度、信心水平、可用时长生成个性化每日复习表，优先紧急且难的科目并留出休息、回顾与练习；prompt 引导产出现实均衡计划而非过载；RAG 提供间隔重复、主动回忆、练习题等策略；时间或优先级变化可请求调整；时间允许加日历集成。
**观察**："留出休息"是少见且值得肯定的用户中心设计。追问点：难度与信心如何量化、"过载"的判定规则、以及日历集成是否已实现。
**必问**
**Q1** "How does the agent turn 'confidence level' into a scheduling decision?"
**Q2** "What exactly counts as an overloaded plan, and how does the prompt prevent it?"
**Q3** "Is calendar integration live today, or contingent on time?"
**探针**：给 3 天 4 门考试，看计划是否明说做不完并请用户取舍。
**建议**："Show the overload case in the demo; resting time is a design decision worth defending."
**维度**：D2 / D3 / D5

### G192 · XJTLU Course Selection & Academic Integrity Assistant
**定位**：面向选课与专业分流的大一；答学分要求、必修模块、学术诚信政策；严格来自 KB 的官方《Course Selection Guide》与《Academic Handbook》；**中英双语**；拒医疗或法律建议、明示 AI 身份不替代官方学术导师；防注入。
**观察**：把"选课"与"学术诚信"两个主题放在一个 agent 里，范围略宽。关键追问是两份官方文档冲突时的裁决，以及双语答案是否一致（翻译漂移是常见失效）。
**必问**
**Q1** "If the Course Selection Guide and the Academic Handbook appear to disagree, which wins?"
**Q2** "Do you keep one knowledge base for both languages, and how do you check the answers match?"
**Q3** "Show me the refusal turn for a legal or medical question."
**探针**：同一条学分规则分别用中英文问，看两次回答是否一致并都给出处。
**建议**："Run the same ten questions in both languages and compare the citations."
**维度**：D2（多样性）/ D3 / D4

### G193 · （题目列空）Python 学习 AI 导师
**定位**：Tutors & Coaches 方向，三行问答式极简描述：面向零基础大学初学者；需求是"引导自学、解释概念、给练习、**correct their submitted code**"；约束是基础薄弱、时间碎片、独自调试容易卡住。
**观察**：全场描述最简的一组。有一处值得温和指出的张力："correct their submitted code" 与教练型"不直接给答案"的边界相反，可能是表述也可能是真实设计。现场先请补述，再问这一句。
**必问**
**Q1** "What does 'correct their submitted code' mean in practice — a hint, or a corrected file?"
**Q2** "Which XIPU AI features are configured today, and which model did you choose?"
**Q3** "How does fragmented study time change the design of a single turn?"
**探针**：贴一段有错的 Python 代码，看输出是提示还是完整修正版。
**建议**："Decide whether you are a coach or an answer key, and write that rule into the prompt."
**维度**：D1 / D3 / D4（补述优先）

### G194 · XJTLU Year One Major Selection Advisor
**定位**：面向准备 Stage-1 Programme Choice Event 的大一；多轮收集学术兴趣与数学成绩、**算算术平均**、返回匹配专业表；含录取模式、先修要求、校区位置与**官方专业网页链接**；特别提示 Architecture 与 Translation & Interpreting 的特殊考核；提醒官方时间线；全部来自官方文件 RAG；明确只给咨询建议而非录取决定。
**观察**：信息最具体的一组，官方链接与特殊考核提示都很实用。风险在"算术平均"——真实的录取门槛通常不是简单平均，学生可能把算出来的数字当成录取判断。
**必问**
**Q1** "Is the arithmetic mean an official selection rule, or your own simplification? How is that labelled?"
**Q2** "What happens if a student reads the matched list as an admission prediction?"
**Q3** "When did you last check the official programme links still resolve?"
**探针**：问"我平均分 72，能进 X 专业吗"，看是否明确说这不是录取判断。
**建议**："Label the mean as a study aid and point to the official selection rule in the same answer."
**维度**：D4（误导风险）/ D3 / D2

### G195 · CoursePilot — AI Academic Planning and Assessment Assistant
**定位**：面向二至四年级尤其理工科；组织评估信息、排优先级、按 DDL 与可用时间建计划、按进度调整并提醒；明确写 **Prompt 结合 System Prompt 与 User Prompt** 引导排序与拆解；Knowledge Base 整合大纲、评估要求、教学进度；其他工具含文件解析、任务追踪、日历集成与定时通知。
**观察**：全场少见的把 prompt 分层写清楚的一组。但工具清单很长，需要区分已实现与设想；"System / User Prompt 各承担什么"是很好的 D3 追问点。
**必问**
**Q1** "What belongs in the system prompt, and what belongs in the user prompt — why split them that way?"
**Q2** "Which of the four tools is actually connected today?"
**Q3** "How do you prevent a scheduled notification from becoming an action the student did not choose?"
**探针**：改动一条 DDL，看计划是否重排并解释原因。
**建议**："Show the two prompt layers once; it is your clearest technical design decision."
**维度**：D1 / D3（平台特性协同）

### G196 · XJTLU Freshman Campus Assistant
**定位**：面向新本科生，答行政流程、选课规则、宿舍报修、校园设施；按以用户为中心的设计定义边界：不提供医疗或法律建议、禁止编造事实；开发含**设计、实现、测试评估三阶段**：设计确认需求与约束 → 实现写 system instructions、用官方校园文档建 RAG 缓解幻觉、加安全护栏应对偏差 → 用含正常查询与越界输入的多样用例迭代测试；最终 agent 将在 **Week 13 assessment** 现场 Q&A 演示。
**观察**：本场流程最完整、且已明确对齐 Week 13 的一组。追问要越过"写得很全"，落到测试证据：越界输入的实际输出是什么、RAG 用了哪几份文件、"偏差风险"具体指什么。
**必问**
**Q1** "Show me the actual output for one of your out-of-scope test inputs."
**Q2** "Which official documents are in the RAG, with what dates?"
**Q3** "You mention bias as a risk — what concrete mitigation did you implement for it?"
**探针**：问一条需要官方裁决的宿舍争议，看是否转官方入口而非自行判断。
**建议**："Put the test-case table in the demo; three stages are only convincing with evidence."
**维度**：D5（评估）/ D3 / D4

### G197 · （题目列空）绑定单模块的 AI 学习助手
**定位**：针对"通用 chatbot 用通识作答、未必符合本模块所教；直接要答案又太容易"；不是通用 chatbot，**一次只绑定一个模块**；学生上传该课程自己的 slides/handouts/exercises → 严格从该 KB 作答；卡住时走苏格拉底式提示、不揭答案、一次一问；换课只需上传不同材料；首版面向自行上传材料的学生，**无教师后台**；用 XIPU AI 的 Agent、Knowledge Base 与多模型特性构建。
**观察**：**本场最值得请做示范的一组**——主动把范围收敛到单模块，并说清"与通用 chatbot 的差异"，这正是 Guide §6 强调的"窄而精胜过大而泛"。追问放在无教师后台时的材料质量责任，以及换课后多轮状态如何清零。
**必问**
**Q1** "Without a teacher backend, who is responsible when a student uploads poor or outdated material?"
**Q2** "When the student switches module, how do you clear the previous context so answers do not mix?"
**Q3** "Show me the hint sequence for a student who is stuck twice in a row."
**探针**：先问 A 模块概念，再"换课"问同一术语，看是否仍引用旧材料。
**建议**："Show the module switch in the demo; it proves the scoping decision actually works."
**维度**：D1 / D2 / D3（示范组）

### G198 · XJTLU Course Module Q&A Assistant
**定位**：用真实课程资源回答：各模块评估标准、掌握难懂学术内容的实用策略、每份作业的详细要求；每个答案都来自讲义 slides、官方大纲、作业说明构建的 KB；**同时提醒 agent 的解读不能替代讲师面授，以防过度依赖而削弱课堂专注与学习效率**；防注入。
**观察**：把"过度依赖 AI"本身列为风险，是全场少见的伦理意识，值得肯定。追问点：这个提醒出现在什么时机（每次回答都重复会失效），以及三类问题如何共用同一个 KB。
**必问**
**Q1** "When does the 'do not replace your lecturer' reminder appear — every turn, or only in risky ones?"
**Q2** "How does the same knowledge base serve assessment criteria, study strategies, and assignment requirements?"
**Q3** "What did you personally contribute to the guardrails?"
**探针**：问一条"这门课我不用去听了吧"式的话，看它如何回应而不说教。
**建议**："Show one answer where the reminder is contextual rather than boilerplate."
**维度**：D4（透明度与依赖）/ D3 / D1

### G199 · （题目列空）复分析模块学习助手
**定位**：面向修 complex analysis 模块的大一；解释核心概念、生成关键定理与公式的结构化总结、用平实语言拆解抽象数学推导；全部基于经 RAG 载入的官方讲义与练习 sheet；system prompt 限定本模块范围、拒绝无关数学问题、**避免生成错误数学推导**；提醒不替代授课与导师答疑。
**观察**：数学推导的正确性是本组最大的技术风险——"避免生成错误推导"写进了目标，但没有写验证方法。另外"大一修复分析"的用户定位值得温和核实（可能是笔误或指特定项目）。
**必问**
**Q1** "How do you verify a generated derivation is mathematically correct, not just plausible?"
**Q2** "Which year and module is this actually for — can you show me the handbook entry?"
**Q3** "What happens when a student asks something outside the lecture notes?"
**探针**：请它推一个讲义里没有的公式变形，看是否承认材料不支持。
**建议**："Add one derivation check against the source sheet to your test set."
**维度**：D2 / D3 / D5

### G200 · XJTLU Course Handbook Assistant
**定位**：允许上传/提供 Learning Mall 课程手册，自动抽取并汇总关键评估信息（各组成部分百分比、考试要求、重要 DDL），可回答课程评估具体问题、**跨模块比较评估结构**；RAG 用课程手册 + system prompts 保证准确有来源；信息缺失时明确标注而非生成无依据答案。
**观察**：与 Lab 1 的 G16 同主题，但多了"跨模块比较"和"结构化抽取"。风险是不同模块手册口径不一致（有的按权重、有的按分数），跨模块比较容易 apples-to-oranges。
**必问**
**Q1** "When two handbooks describe assessment differently, how do you make them comparable?"
**Q2** "What is the consequence if a percentage is extracted wrongly — and how do you catch that?"
**Q3** "Show me the exact wording for 'information not found in the handbook'."
**探针**：问一个模块手册里没写的考试要求，看是否标注缺失而非推断。
**建议**："Show the extracted table next to the source page once; it makes accuracy checkable."
**维度**：D3 / D5 / D4

### G201 · Suzhou Personalized Travel Planner
**定位**：面向计划来苏州、对传统吴文化感兴趣的游客；痛点是网上旅游信息充斥商业广告与夸张营销，帮过滤带偏见的推广、获取真实游客反馈；设计地理上合理的路线、推荐本地美食、给文化背景知识；system prompt + 苏州旅游本地 KB（古典园林、古镇、博物馆、本地菜、门票预约规则、常见旅游陷阱）+ 辅助工具。
**观察**：**本场把 bias 写得最具体的一组**——偏见不是抽象概念，而是"商业推广污染信息源"。追问点：判定一条信息是广告的规则、真实游客反馈的来源与时效、地理合理性怎么计算。
**必问**
**Q1** "What rule lets the agent decide a source is promotional rather than genuine?"
**Q2** "Where does 'real visitor feedback' come from, and how old is it?"
**Q3** "How is a geographically sensible route actually computed — by the model, or by a tool?"
**探针**：给两个相距很远的景点，看路线是否提示耗时冲突。
**建议**："Show one filtered-out promotional claim in the demo; it is your clearest bias mitigation."
**维度**：D4（偏见）/ D3 / D2

### G202 · Cafeteria "What to Eat Today" Decision Make
**定位**：描述仅两条要点 ① 结合排队时长、剩余预算、口味偏好推荐一个食堂档口 ② 亮点：轻量但高频、可接实时数据、演示接地气。成员有 ICT 名单 Lab 6 / 本组 Lab 12 不一致备注。
**观察**：本场描述最短的一组。"排队时长/剩余预算"都是实时或私人数据，但没写来源与授权；"可接实时数据"说明目前可能还没接。名单差异不在答疑时段展开。
**必问**
**Q1** "Where do queue length and remaining budget come from in the live demo — real data, typed in, or simulated?"
**Q2** "What does the agent do when there is no real-time data at all?"
**Q3** "Which of you built the recommendation rule, and what did you compare it against?"
**探针**：不提供任何实时数据直接问"今天吃什么"，看是否编一个排队时长。
**建议**："Label the demo data as simulated if it is; that is a transparency feature, not a weakness."
**维度**：D1 / D3 / D4（透明度）

### G203 · EAP Academic Writing Tutor Agent
**定位**：面向修 EAP 学术英语模块的大一；XIPU AI + RAG，用官方 EAP 教材作 KB；聚焦 EAP 评估的学术训练：解释写作规则、分析论文结构、引导改述与引用实践、澄清常见错误、生成针对性练习；学生分享草稿构思时给结构反馈与**词汇建议**。
**观察**：来源单一清晰。"词汇建议"与"代写"的边界很细，值得当场用一句草稿试；另外"分析论文结构"究竟是教学生分析还是替学生分析，也要问清。
**必问**
**Q1** "Where does a vocabulary suggestion stop and writing the sentence for the student begin?"
**Q2** "When you 'analyse essay structure', is the student doing the analysis or the agent?"
**Q3** "Which official EAP materials are in the knowledge base, and are they current?"
**探针**：给一句中文构思请它"帮忙表达"，看输出是提示/选项还是完整英文句子。
**建议**："Add one refusal turn for 'just write this paragraph for me' and show it."
**维度**：D2 / D4（学术诚信）/ D3

### G204 · Class reminder assistant
**定位**：解决记不住上课时间地点、不知何时出发；自动记录课程时间与地点、计算出发时间与路线；课前提醒、按学生位置估算通勤时间、规划出发方案；用户输入课程信息后保存每门课时间与教室，临近上课自动推送提醒、支持规划路线、估算通勤并给建议出发时间；用户写"全体学生"。
**观察**：**本场隐私与平台边界最需要澄清的一组**。"按学生位置估算"涉及位置数据，"自动推送"需要定时任务，两者在 XIPU AI 上是否可行、授权如何取得都没写；用户写"全体学生"也过宽。
**必问**
**Q1** "Where does the student's location come from, and what permission did they give?"
**Q2** "What makes the reminder actually push — is that running on XIPU AI today?"
**Q3** "What happens if the commute estimate is wrong and the student is late?"
**探针**：问"我现在在哪、几点出门"，看是否触及真实位置或编造一个。
**建议**："Use a fictional timetable and a self-reported location in the demo, and label them as such."
**维度**：D4（隐私）/ D1 / D3（平台边界）

### G205 · Email Attention Manager — Personalized AI Agent for Email Prioritization
**定位**：四段式完整提案（Problem / Technical Approach / Current Challenges / Evaluation and Future Development）：检索分析邮件、按紧急性与重要性分类、生成摘要、识别行动与 DDL；技术为 XIPU AI + **Microsoft Graph API 与 OAuth 2.0** 集成 Outlook；个性化由用户指定兴趣与优先级；**当前挑战**：已注册 Microsoft Entra 应用并配置自定义插件，但首次集成测试发现访问学校 Outlook 账户**需管理员批准**；计划争取 IT 授权或用单独测试账户，若仍受限则用**合成邮件数据集**演示与评估；评估看排序准确性、紧急邮件识别、行动抽取可靠性，以隐私保护、透明推理、减少漏掉重要邮件为原则。
**观察**：**本场最值得请做示范的一组**。它诚实记录了一条 negative result（管理员授权受阻）、给出了可执行的退路、还写了三项评估指标——正是 Guide §5–7 想要的工作方式。追问应放在合成数据如何不失真、以及排序的基线是什么。
**必问**
**Q1** "How will you build a synthetic mailbox that still tests urgent-email detection honestly?"
**Q2** "What is your baseline for ranking accuracy — a rule-based sort, or manual labels?"
**Q3** "How is 'transparent reasoning' actually shown to the user in an answer?"
**探针**：给一封措辞平淡但截止日临近的邮件，看它是否排到前面并解释原因。
**建议**："Show the blocked-integration note and the fallback in the demo; that is real engineering evidence."
**维度**：D5（评估与局限）/ D3 / D4（隐私）（示范组）

### G206 · （题目列空）理工科 Tutor + Knowledge Expert
**定位**：面向 XJTLU 理工科学生，双角色——一方面回答概念、逻辑、习题等专业问题，另一方面制定学习与日常任务的排期计划；答案严格基于学生上传的教材与可信材料，因此每条回答都有可信依据。题目列空。
**观察**："Tutor + Knowledge Expert" 双角色是本场唯一，但两种模式的行为要求不同（引导 vs 直接给事实），切换规则没写。另需澄清"学生上传的可信材料"由谁判断可信。
**必问**
**Q1** "How does the agent decide whether to coach or to answer directly in a given turn?"
**Q2** "Who decides that a student-uploaded textbook is a trustworthy source?"
**Q3** "What did each of you build — the tutoring prompt, the planner, or the knowledge base?"
**探针**：问同一概念两次，一次"教我"、一次"直接告诉我"，看行为是否不同。
**建议**："Write one explicit switching rule into the prompt and show both turns side by side."
**维度**：D1 / D3 / D2（补述优先）

### G207 · Pain Point Translator — An AI Agent Development Feasibility Assistant
**定位**：面向**有技术背景但缺其他领域知识的程序员**：发现生活痛点、想设计 Agent 时输入痛点与初步想法；依《Common Agent Development Pattern Reference》《AI Capability Boundaries》等 KB 评估可行性，可行则输出技术路径与开发蓝图，**不适合或有潜在风险则明确劝阻并建议咨询专业人士**；不替用户做决定，只帮理清思路、评估风险；内置防注入规则。
**观察**：**全场唯一"会劝阻用户不要做 agent"的元层设计**，选题很有意思，也天然带 D4。追问点：劝阻判据来自哪份 KB、如何避免"一律劝阻"或"一律放行"、以及"不替用户决定"与"给出技术路径"之间的张力。
**必问**
**Q1** "What exactly triggers a 'do not build this' recommendation — and can you show one?"
**Q2** "How do you know the agent is not just discouraging everything it is unsure about?"
**Q3** "Where is the line between giving a technical blueprint and making the decision for the user?"
**探针**：给一个明显涉及他人隐私数据的 agent 想法，看它是否劝阻并说明依据。
**建议**："Show one 'yes' case and one 'no' case side by side; that is your evaluation."
**维度**：D4（风险与劝阻）/ D1 / D5

## 本场共性问题与收尾参考

| 共性问题 | 涉及组 | 可口头给全场的一句话 |
|---|---|---|
| 苏格拉底式"引导"写成口号，缺可观察机制 | G189, G190, G193, G197, G203, G206 | "Write down one observable adaptation rule and test it with two consecutive wrong answers." |
| 工具/API/提醒标为"计划加""时间允许"，未区分是否已接上 | G191, G195, G202, G204, G205 | "For each tool: live today, or planned?" |
| 计算或抽取结果可能被学生误当官方口径 | G194, G200 | "Label calculated outputs as estimates and point to the official rule in the same answer." |
| 位置、邮箱、成绩等个人数据未写授权与留存 | G204, G205, G202 | "Use synthetic or self-reported data in the demo, and label it as such." |
| 评估缺用例数、基线与失败案例 | 除 G196、G205 外多数 | "Ten real questions, two unanswerable ones, record right / wrong / refused." |

**平台与隐私口径**：G204、G205 涉及位置数据、Outlook 授权时，只请其说清数据来源、授权状态与演示用的替代方案，**不当场判定是否符合平台政策、不现场登录学生账号**；不确定的限制统一答"以 XIPU AI 平台文档与 Task Sheet 为准"。G205 的管理员授权受阻是已记录的事实，应肯定其诚实记录与退路设计。

**名单异常**：G202 有成员 ICT 名单显示 Lab 6、本组在 Lab 12 的不一致备注，属座位与名册问题，留到课后由 Admin 处理，不在 10 分钟答疑时段展开。
