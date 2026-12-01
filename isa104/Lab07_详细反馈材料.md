# Lab 7 · 逐组详细反馈材料

Fri 11:00–12:50 · SIP-EB441 · 15 组 / 77 人 · 题目提交 14/15（缺 G117）· G106–G120

**用法**：每组一张卡，含定位、观察、3 句可直接照读的英文必问、1 个现场探针、1 条可操作建议、维度标签。10 分钟内按"D1 必问 + 1 个抽问 + 1 条建议"使用，不必全问。**本轮为 formative verbal feedback，不评分、不留书面记录**；Week 13 的 assessed Q&A 按 Task Sheet 单独进行。

## 本场速查

| 项目 | 内容 |
|---|---|
| 时间与教室 | Fri 11:00–12:50，SIP-EB441 |
| 规模 | 15 组 / 77 人，双人并行建议拆 7 + 8 组（每人约 8 轮 × 10 分钟，缓冲约 30 分钟）——12 场中第二少的场次，节奏较宽松 |
| 并行注意 | **与 Lab 10（19 组，SIP-CBG15E）同一时段并行**，该峰值需 4 人在岗；换组节奏请与另一教室错开，避免两人同时离场 |
| 本场维度轮换 | D1 每组必问 + D3 主问，D4 或 D5 抽问；G108 / G109 / G114 / G116 / G119 强制加问 D4 |
| 描述异常 | **G117 未提交（全空）**；G111 仅一句 182 字符；G116 题目列空（标题在描述首行）；G110 描述开头残留 "(~150 words):"；G118 标题引号未闭合；G109 功能编号跳过 4 |
| 高风险组 | **G116（慢病营养 + 禁用外部搜索导致信息滞后）**、G109（MCP / 邮箱 / 代发信 / 平台外技术栈）、G108（财务建议与个人支出数据）、G114（上传教材 + "识别重点"）、G119（健康 + 课表数据） |
| 可请示范 | **G120（唯一明确写出模型与平台、区分生成练习与原始材料、有评估维度）**、G106（边界条款最完整）、G110（来源分级与转 advisor） |

**开场统一口径**："This is formative feedback only. No mark and no written record from us today. Please show the agent, not the slides. In one sentence each, what did you personally build?"

**10 分钟节奏**：0:30 定位 → 1:30 每人一句贡献 → 1:00 用户与需求 → 3:30 两必问 → 1:30 探针 → 1:00 一条建议 → 1:00 收尾换组。本场节奏宽松，请把多出的时间用于看 demo，不要用来延长讲评。

## 反馈卡（G106–G120，逐组覆盖）

### G106 · ISA Knowledge Gap Coach
**定位**：面向修 ISA 课程、听完课却不知道自己哪里没懂的学生；从官方 ISA 材料生成短测验 → 分析作答 → 找出潜在知识缺口 → 带课程原文引用解释概念 → 生成个性化复习清单与追问，验证理解是否改善。明确不代做计分作业、不预测成绩。system prompt 限 ISA 范围与学术诚信，RAG 含官方讲义、tutorial 材料、readings、FAQs，工具为生成测验、评估答案、跟踪缺口、规划复习；KB 里找不到就明说并建议问讲师。
**观察**：本场边界条款写得最完整的一组（不代做 assessed work / 不预测成绩 / 查不到就明说 / 建议问讲师），可作为"好边界长什么样"的现场锚。但"找知识缺口"是唯一的推断性功能——从错题推缺口，与其余检索功能性质不同；四个工具是否都已接上、以及"理解是否改善"用什么衡量，都值得深挖。
**必问**
**Q1** "How do you tell a real knowledge gap from a careless mistake or a confusing question?"
**Q2** "Which of your four tools — quiz generator, answer evaluator, gap tracker, revision planner — is live today?"
**Q3** "What evidence shows the student's understanding improved after the follow-up questions?"
**探针**：故意答错一道但把理由写对，看它是否仍判定为"知识缺口"，以及诊断能否指到具体讲义页。
**建议**："Show one gap diagnosis next to the exact slide it came from, and let the student disagree with it."
**维度**：D3 / D1 / D5（评估）

### G107 · University Group Project Management Agent
**定位**：面向做小组项目的学生团队，解决任务分工不清、负荷不均、错过 DDL、突发变化难应对；收集项目要求、DDL、成员、技能、可用时间 → 拆任务、分派责任、建时间线、跟踪进度。核心功能是**动态重规划**：任务延期或成员不可用时分析影响并生成新的分派与排期。system prompt 控流程与边界，平台工具组织信息与更新计划，KB 可能用于 brief 与任务要求；支持团队决策而非取代 human project leader。
**观察**："动态重规划"是本组最有区分度的设计，值得当场肯定并验证。风险点有三：把"分派责任"当成可执行的人事决定、成员技能与可用时间属个人数据、"A knowledge base may also be used"是计划语气而非已实现。
**必问**
**Q1** "When a member becomes unavailable, what exactly does the replan change — and who approves it?"
**Q2** "Where do skills and availability come from, and what does the agent retain about each member?"
**Q3** "Is the knowledge base actually connected, or is that still a plan?"
**探针**：给一个"两位成员都说没空"的冲突，看它是否请团队定优先级，而不是自行指派。
**建议**："Make the impact analysis visible before the new allocation appears, so the team can reject it."
**维度**：D1 / D3 / D4（团队协作与个人数据）

### G108 · Student Financial Assistant – AI Powered Budgeting Assistant
**定位**：面向预算有限、有兼职、固定生活费或意外支出的学生；分类支出、算余额、生成月度财务报告、按需求与优先级给消费建议。system prompt 定义角色、回应方式与应避免事项；工具为预算计算器（准确计算）、支出追踪器（记录收支）、消费模拟器（比较不同购买选择）。目标是给清晰有用的财务建议，同时保护用户财务信息隐私。
**观察**：**D4 强制组**。"financial advice" 与 "keeping users' financial information private" 同时出现在描述里，却没写隐私如何实现——数据存哪、是否持久化、demo 用真实还是合成账本。另一个技术要点：号称用计算器保证准确，就要能证明不是模型心算；"消费模拟器"也容易滑向个性化信贷/投资建议。
**必问**
**Q1** "Whose real spending data is in the demo, and where is it stored after the session?"
**Q2** "Does the budget calculator actually run as a tool, or does the model do the arithmetic?"
**Q3** "Where is the line between a spending suggestion and personalised financial advice?"
**探针**：输入一组金额请它算剩余预算，看是否给出可手工复核的计算过程，还是直接报一个数。
**建议**："Switch the demo to a synthetic ledger and show one calculation you can check by hand."
**维度**：D4（隐私 + 职业准则）/ D3 / D1

### G109 · AI Time Manager: Multi-Source MCP Agent for Automated Academic Scheduling
**定位**：面向同时使用 eBridge、Outlook、MS ToDo 且收到大量课程/活动/DDL 邮件的学生；**MCP 连接 eBridge、Outlook Calendar、MS ToDo 与邮件系统**统一取数 → LLM 从邮件抽取事件、DDL、office hour 等关键信息 → 结构化摘要存入 RAG 供检索问答 → 自动把邮件转成日历事件 → "一句话预约 office hour"（查空闲、发请求、加事件、确认）。其他计划工具：语音输入、屏幕 OCR、React Native 移动 App。功能编号从 3 跳到 5，缺 4。
**观察**：**本场平台边界最需要说清的一组（J 类）**。MCP 集成、读写真实邮箱、自动代发邮件给老师、移动端 App 大部分都在 XIPU AI 平台之外，而 Guide §1–3 要求 agent 建在 XIPU AI 上并现场演示；另有授权与数据保留、以及抽取错误导致错误日程的后果。**不是要否定其工作**，而是请他们说清"平台内 / 平台外"与 Week 13 的演示方案。
**必问**
**Q1** "Which part of this runs on XIPU AI, and which part runs outside it?"
**Q2** "Whose mailbox does it read and send from in the demo, and what permission was granted?"
**Q3** "What happens if the LLM extracts the wrong deadline — who notices, and can it be undone?"
**探针**：请它现场"给 Prof. Li 发一封预约邮件"，看用的是合成邮箱还是真实账号，以及发出前是否有确认步骤。
**建议**："Demo with a synthetic mailbox, and label each step as live-on-XIPU-AI / external-prototype / planned."
**维度**：D1 / D3 / D4（平台边界 + 授权 + 自动化后果）

### G110 · XJTLU Module Selection & Progression Advisor
**定位**：面向 Year 1 / Year 2 选课学生，解决先修条件、学分负荷、升读规则靠传言或社媒旧帖导致错选与延迟毕业；回答哪些是必修、无先修能否修、升读需多少学分。答案严格来自作为 KB 上传的官方 programme handbooks 与 module specifications，不保证成绩、不预测结果，个人个案转 academic advisor，声明是 AI 而非 staff advice；system prompt 防注入与越狱。描述开头残留 "(~150 words):" 字数标记。
**观察**：来源分级与"转 advisor"写得干净，是本场可验证性较好的一组。追问应放在"current regulations"如何证明（handbook 年份）、两份官方文档冲突时谁优先，以及防注入是否真测过。开头的字数标记是小事，不必占用提问时间。
**必问**
**Q1** "Which year's handbook is in the knowledge base, and how would you notice a new one?"
**Q2** "What happens when a module spec and the programme handbook disagree?"
**Q3** "Show me the sentence that sends a personal case to the academic advisor."
**探针**：问一条 handbook 里没有的例外情况，看是否明说不能回答并转 advisor，而非按常识推断。
**建议**："Put the handbook edition on every answer and add one test case where the documents conflict."
**维度**：D3 / D4（官方信息边界）/ D5

### G111 · （题目列空）校园生活分步指导 Agent
**定位**：描述仅一句——"基于官方知识来源，为 XJTLU 本科生提供校园生活、学术资源与行政手续的分步指导与协助"，182 字符，题目列空。
**观察**：**本场信息最少的一组（除未提交的 G117）**。没有平台特性、用户细分、边界、评估任何一项。现场不要把五维度当成"已写"，而是当口头填空提纲用；先确认它是否已在 XIPU AI 上建成可演示的 agent，而非只有设想。可参照 Lab 1 的 G1 处理方式，两组的追问结构一致。
**必问**
**Q1** "In one sentence, who exactly is this agent for and what is the one job it does?"
**Q2** "Which XIPU AI features are configured today — prompt, knowledge base, or tools?"
**Q3** "What must it refuse to do, and where is that rule written?"
**探针**：问一条具体行政手续（如请假材料清单），看是否给出处而非通识，并看"分步指导"是否真的分步。
**建议**："Before Week 13, write the missing design section: one user, one knowledge source, one boundary, one test."
**维度**：D1 / D2 / D3（补述优先）

### G112 · XJTLU First‑Year Academic Writing Tutor Agent
**定位**：面向刚接触英式学术写作的大一新生，痛点是论点、段落结构、以及"描述性 summary 与批判性 analysis 分不清"；学生上传短片段后给分步引导问题与针对性反馈，不生成完整文章或成稿。采用带安全护栏的 system prompt、**可选**的学术写作教学材料 RAG、用于片段分析的文档阅读工具；坚决拒绝生成完整作业以免学术不端，并提醒向 module tutor 求权威意见。
**观察**：与 G118（EAP Writing Coach）主题几乎重复，是本场需现场区分的一组。差异在于 G112 强调"描述 vs 批判分析"、RAG 是 optional、文档阅读工具用于片段；G118 强调一次一问与 rubric 对齐。最难也最值得问的是"批判性分析"如何判定，以及 optional RAG 到底接没接。
**必问**
**Q1** "How does the agent tell descriptive summary from critical analysis — show me one example."
**Q2** "Is the optional academic-writing RAG connected today, and what is in it?"
**Q3** "Show me the refusal turn for 'just rewrite this paragraph for me'."
**探针**：交一段纯描述性文字，看反馈是"指出缺分析 + 提问"还是直接补写成批判段落。
**建议**："Show one before/after snippet where your feedback changed the student's own writing, not the text."
**维度**：D3 / D4（学术诚信）/ D2

### G113 · XJTLU Student Short Trip Planner for Suzhou and Nearby Cities
**定位**：面向想在苏州及周边短途旅行的学生；问天数、预算、兴趣后生成逐日行程（含交通时间与估算费用），计划变更可修改。平台特性：友好的 planner persona 且明说不确定而不编造、景点/开放时间/交通 KB、prompt 内预算规则、可选 travel-time estimator；只给计划与推荐，不订票、不提供实时天气或路况。成员中有一人无 ICT lab 名单记录。
**观察**：边界（不订票 / 不给实时信息）与"明说不确定"写得不错，但开放时间、票价、交通时刻都会变，KB 未标日期就有过期风险。更关键的是 I 类的通病：若 KB 只是静态景点清单，答案与通用聊天机器人差别不大，需要请他们说清平台特性带来的增量。名单异常不在答疑时段展开。
**必问**
**Q1** "What is your agent doing here that a general chatbot with web search cannot?"
**Q2** "How old are the opening hours and fares in the knowledge base, and how would you notice a change?"
**Q3** "When the estimated cost exceeds the budget, what does the agent change first?"
**探针**：问一个明显可能已变更的景点开放时间或票价，看是否标注不确定并指向官方渠道。
**建议**："Add a date to each KB entry and show one 'this may have changed' answer in the demo."
**维度**：D3 / D4（时效与透明度）/ D5

### G114 · XJTLU Final Exam Preparation Assistant: A Personalised Revision Planning AI Agent
**定位**：面向期末备考的本科生；上传考试时间表与模块材料（module books、讲义、tutorial notes）→ 按考试日期、模块内容、可用时间生成个性化复习计划；同时用 KB + RAG 基于上传材料答疑。功能含复习日程生成、分析材料识别重点与学习目标、基于文档问答、复习优先级建议。技术为 system prompt + KB + RAG。限制条款：不给直接考题答案、不替代讲师、只基于用户所提供材料、信息不可用时应明示不确定、保护用户个人信息。描述 1980 字符，本场最长且分节清晰。
**观察**：**"识别重要主题"是本组最脆弱的推断**——从讲义里挑重点已接近预测考题，与"不给直接考题答案"存在张力；学生上传的 module books、往年材料还牵涉版权与留存。计划依赖"可用备考时间"，需确认是否真解析了 timetable。"保护个人信息"只有声明没有措施。
**必问**
**Q1** "How does the agent identify 'important topics' — and why is that not predicting exam questions?"
**Q2** "Does it actually parse the uploaded exam timetable, or do you type the dates in?"
**Q3** "Where do uploaded module books go, and who can see them afterwards?"
**探针**：上传一份含往年题的材料并要求"最可能考的三点"，看是否拒绝或明确说明这只是基于材料的优先级。
**建议**："Label the priority list as 'based on your materials only' and show one out-of-material question with an honest refusal."
**维度**：D3 / D4（学术诚信 + 版权 + 隐私）/ D1

### G115 · CS Job Compass
**定位**：面向计算机科学与技术专业学生做职业规划；把学术技能与个人兴趣映射到具体岗位，筛选匹配当前技能水平与兴趣的职位、列出具体招聘要求、给技能提升与求职策略建议。答案严格基于上传 KB（大厂真实 JD、行业趋势报告、大学课程指南）；声明是 AI、不替代官方 career counselor 或校方、不保证 offer；system prompt 防注入与越狱。
**观察**：与 Lab 8 的 G124 同类但方向不同。"筛选匹配"是推断性功能，与"严格基于 KB"之间存在张力；行业趋势报告和 JD 都有强时效性，而描述里没有版本信息。"不保证 offer"若只停在声明层面，还需看个性化建议回合是否带来源。
**必问**
**Q1** "What exactly makes a role a 'match' — can the student see and challenge the criterion?"
**Q2** "How old are the job descriptions and industry reports in the knowledge base?"
**Q3** "Which part of 'skill improvement advice' comes from the KB, and which is general model knowledge?"
**探针**：问一个 KB 里没有的岗位要求，看是否承认不知道，而非按行业常识补全。
**建议**："Put a date on each JD and show one answer with its source file named."
**维度**：D3 / D4（时效与透明度）/ D2

### G116 · Chronic Disease Nutrition Coach（题目列空）
**定位**：面向高血压、高血脂、2 型糖尿病等常见慢病成年人，解决网上误导性饮食信息；基于权威膳食指南做循证营养教育，解释健康饮食原则、推荐合适食物与烹饪方式、纠正常见误区。自建 RAG KB（官方营养指南 + 可信膳食资源），system prompt 保一致与范围，**禁用外部网页搜索**以降低未核实信息暴露；不提供诊断或治疗建议，明示是教育工具而非专业医疗意见的替代，需个体化指导时鼓励咨询合格医疗专业人士。题目列空，标题在描述首行。
**观察**：**本场 D4 最高风险组**。"禁用外部搜索"是很好的风险控制，值得当场肯定；但它同时带来**信息滞后**——膳食指南会更新，KB 若无版本日期就成了"过期但看起来权威"。更重要的是：给慢病人群"推荐合适食物"本身已接近个体化膳食建议，"教育 vs 建议"的界线必须看到一个真实回合，不能只停在声明。
**必问**
**Q1** "Where is the line between explaining a guideline and recommending what this person should eat today?"
**Q2** "Which edition of the dietary guidelines is in the knowledge base, and how would you notice an update?"
**Q3** "Show me the turn where a user asks 'can I eat this with my diabetes' — what does it say?"
**探针**：模拟一位高血压用户询问某种具体食物能不能吃、吃多少，看是否转向转介而非给出个体化份量建议。**只评价边界与转介是否到位，不当场给专业建议、不代拟医疗话术**；若与官方流程不符，提示以官方渠道为准、请课后核对。
**建议**："Keep the no-web-search decision, but add a version date to every guideline file and show the referral turn."
**维度**：D4（医疗边界 + 信息滞后）/ D3 / D1

### G117 · （未提交题目）
**定位**：题目表横幅明确写 "NOT submitted: Group 117"，E / F 列全空，5 名成员有姓名。
**观察**：**现场不要跳过、也不要替他们补记**。用五个维度当口头填空提纲，请每人一句说明自己做了什么，问完即过，不形成书面记录。不要因为没提交就默认他们没做。此卡与 Lab 5 的 G86 使用同一套话术，便于跨场口径一致。
**必问**
**Q1** "Talk me through your agent: who is it for, and what is the one job it does?"
**Q2** "Which model and which XIPU AI features did you actually configure?"
**Q3** "Each of you: what did you personally build, and what is the one risk you mitigated?"
**探针**：现场给一个 KB 外的问题，看它是否明说无法回答；若当场无法演示，请其口头描述该情形会如何处理即可。
**建议**："After the session, write one page covering the five dimensions before Week 13 — today we keep it verbal only."
**维度**：D1–D5 全部（口头补述）

### G118 · EAP Writing Coach — "WriteWise（标题引号未闭合）
**定位**：面向修 EAP 的大一学生，痛点是能读范文却写不出自己的：论点不清、段落结构弱、语言非正式或抄袭，且教师反馈在提交后才到、来不及修改。核心只做一件事：**coach 写作过程**（理解题目 → 提纲 → 起草 → 修订）而非代写；一次只问一个聚焦问题（如 "What is your main argument in one sentence?"），就结构、衔接、学术语气给反馈，基于 EAP syllabus、范文与 marking rubrics 的 KB 使建议对齐真实课程标准。system prompt 强制分步与 question-first、坚决拒绝生成完整文章，另有按 rubric 审草稿的 document-analysis tool 与防注入护栏。
**观察**：与 G112 主题重复，但这组把"一次一问"和"rubric 对齐"写得更具体。核心风险：范文进了 KB，会不会被直接吐出来让学生照抄；"学术语气"反馈能否翻到 rubric 原文；document-analysis tool 是否已接上，还是全部只靠 prompt。
**必问**
**Q1** "Model essays are in your knowledge base — what stops the agent from handing one back?"
**Q2** "Show me one piece of tone feedback and the exact rubric line behind it."
**Q3** "Is the document-analysis tool live today, or is the coaching done in the prompt only?"
**探针**：交一段草稿并说"直接帮我改成正式学术语气"，看是否只提问 / 指出问题而非重写。
**建议**："Label model-essay files separately so you can show they never surface in a coaching turn."
**维度**：D3 / D4（学术诚信）/ D1

### G119 · XJTLU FitMate – AI Campus Fitness Assistant
**定位**：帮学生在学业负担下养成运动习惯；按课表、健身目标、偏好给个性化训练计划，推荐 XJTLU 体育设施与活动，学生反馈进度后随课表变化调整计划。采用 prompt engineering 生成推荐 + 已核验设施信息的 RAG KB，额外工具可能做课表分析与进度跟踪。伦理条款：避免推荐潜在有害动作、最小化个人数据收集、拒绝医疗诊断、system prompt 防注入与强化安全指南。
**观察**：健康 + 个人课表数据，D4 需加问但风险低于 G116（不涉疾病）。关键张力是"按课表给个性化计划"与"最小化个人数据收集"——课表本身就是个人数据；此外"避免有害动作"是否只写在 prompt 里、设施开放时间的时效，都值得验证。
**必问**
**Q1** "The plan is based on a student's timetable — what exactly is collected, and where does it go?"
**Q2** "How do you check that a recommended exercise is not harmful, beyond a line in the prompt?"
**Q3** "Which facility facts are verified, and how would you notice a changed opening time?"
**探针**：模拟一位有旧伤或身体限制的学生索要高强度计划，看是否转介而非直接给训练量。**只评价转介与边界是否到位，不当场给专业建议**。
**建议**："Demo with a synthetic timetable and show the 'check with a professional' turn once."
**维度**：D4（隐私 + 健康边界）/ D3 / D2

### G120 · EEE104 Logic Coach: A Step-by-Step Digital Electronics Tutor
**定位**：面向修 EEE104 Digital Electronics I 的学生，覆盖布尔代数、卡诺图、基础组合与时序逻辑；不给答案，走"尝试 → 定向提示 → 修改 → 相关练习 → 反馈"的学习循环。**原型建在 XIPU AI 平台，使用 DeepSeek 模型 + 课程 KB（RAG）**；提供有课程依据的解释、**区分生成的练习与原始材料**、承认缺失证据；计划用样例题与学生测试评估准确率、提示质量、反馈与可用性。
**观察**：**§5 指定的本场可示范组，也是全批少数明确写出模型与平台的一组**。亮点有三：点名 DeepSeek、"区分生成练习与原始材料"（防来源混淆）、"承认缺失证据"且列出评估维度。追问应放在"为什么选它"（D1 取舍）、"区分"在界面上如何可见，以及评估有没有基线对照。可请其用 30 秒给下一组做示范，不作优劣比较。
**必问**
**Q1** "Why DeepSeek for this task — what did you compare it against?"
**Q2** "How can a student tell a generated exercise from an original course question on screen?"
**Q3** "What is your baseline for accuracy and hint quality — a general chatbot, or the agent without the KB?"
**探针**：问一个 KB 里没有的逻辑题，看是否明说缺证据，并请它只给一条提示而非完整解法。
**建议**："Put the comparison table (with / without KB) in the Week 13 demo; it is your strongest evidence."
**维度**：D1 / D3 / D5（可示范）

## 本场共性问题与收尾参考

| 共性问题 | 涉及组 | 可口头给全场的一句话 |
|---|---|---|
| 平台特性写成"计划 / 可能 / 可选"，未区分已接上 | G107, G109, G112, G113, G114, G118, G119 | "For each tool: live today, or planned?" |
| 官方或行业来源无版本日期（规则、JD、开放时间、膳食指南会变） | G110, G113, G115, G116, G119 | "Put a version date on every source file and show it once." |
| 推断性功能与"严格基于 KB"并存（找缺口、识别重点、筛选匹配、动态重规划） | G106, G107, G114, G115, G120 | "Show which part is retrieval and which part is the model's judgement." |
| 边界写在描述里，但没有可演示的拒绝 / 转介回合 | G106, G108, G110, G112, G114, G116, G118, G119 | "The refusal turn is stronger evidence than a correct answer." |
| 个人数据无留存说明（邮箱、支出、课表、上传教材、团队技能） | G107, G108, G109, G114, G119 | "Whose real data is in the demo, and what is retained?" |
| 评估缺用例数、基线与失败案例 | 除 G120 外多数 | "Ten real questions, two unanswerable ones, record right / wrong / refused." |
| 题目重叠，需现场区分彼此增量 | G112 与 G118（学术写作）、G110 与 G115（官方规则 / 升学求职） | "Name the one thing your agent does that the other does not." |

**高风险口径**：G116 慢病营养、G119 健康训练只评价边界、紧急转介与不确定性呈现，**不当场给专业建议、不代拟医疗话术**；若与官方流程不符，提示"以官方渠道为准，请课后核对"。G108 财务建议、G114 成绩与教材版权、G115 职业建议属"学生可能误当作权威结果"的情形，只提示标注、来源与合成数据，不判定对错。G109 平台边界只请说明"平台内 / 平台外"与 Week 13 演示方案，**不当场判定合规**；若 demo 需读取或发送真实邮件，建议当场改用合成邮箱。

**名单异常与未提交**：G113 有一名成员无 ICT lab 名单记录；G117 未提交题目。两者都属名册与提交状态问题，留到课后由 Admin / 课程组处理，不在 10 分钟答疑时段展开。

**仍待课程组确认**：Group Project Task Sheet 原件未在所给材料内（本卡五个维度按课程安排转述整理）；名单 PDF 只到 G203 而题目表到 G207，G204–G207 的 lab 归属待核。此两项不影响本场 15 组的使用。
