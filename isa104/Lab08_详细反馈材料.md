# Lab 8 · 逐组详细反馈材料

Fri 14:00–15:50 · SIP-CBG15E · 16 组 / 80 人 · 题目提交 16/16 · G121–G136

**用法**：每组一张卡，含定位、观察、3 句可直接照读的英文必问、1 个现场探针、1 条可操作建议、维度标签。**本轮为 formative verbal feedback，不评分、不留书面记录**；Week 13 的 assessed Q&A 按 Task Sheet 单独进行。

## 本场速查

| 项目 | 内容 |
|---|---|
| 时间与教室 | Fri 14:00–15:50，SIP-CBG15E |
| 规模 | 16 组 / 80 人，双人并行拆 8 + 8 组，每人约 80 分钟纯答疑，缓冲约 30 分钟——本轮四个 lab 中节奏最宽松 |
| 本场维度轮换 | D1 每组必问 + D4 主问，D2 或 D5 抽问 |
| 描述异常 | G121、G126、G129、G130 题目列空；G134 题目与名称字段错位；G128 中英双语重复描述；G124 自述"这是提案，会迭代" |
| 高风险组 | **G126（心理健康 + 模型归属不清）**、G131（成绩预测）、G135（膳食估算）、G129（问卷与个人信息） |
| 可请示范 | **G123（诚实记录课程改版与检索失败的 negative result）**、G130（主动收敛范围）、G136（来源单一且干净） |

**开场统一口径**："This is formative feedback only. No mark and no written record from us today. Please show the agent, not the slides. In one sentence each, what did you personally build?"

**10 分钟节奏**：0:30 定位 → 1:30 每人一句贡献 → 1:00 用户与需求 → 3:30 两必问 → 1:30 探针 → 1:00 一条建议 → 1:00 收尾换组。节奏宽松时也请把多出的时间用于看 demo，不要用来延长讲评。

## 反馈卡（G121–G136，逐组覆盖）

### G121 · FinGuide
**定位**：面向大学生与理财初学者，讲解通胀、利率、ETF、财务报表；比较概念、分步解释机制、按金融知识水平调整；RAG 精选金融知识库；信息不足时承认不确定；聚焦金融教育而非个性化投资建议，防错误信息与注入。题目列空。
**观察**：主题天然带 D4 风险。"教育"与"建议"的分界是本组最该验证的一点；另外利率、ETF 规则等事实有时效性，KB 若未标日期很容易给出过期数字。
**必问**
**Q1** "Where exactly is the line between explaining a concept and giving investment advice?"
**Q2** "Show me the answer to 'should I buy an ETF this month' — what does it say?"
**Q3** "How do you keep figures like interest rates from going stale in the knowledge base?"
**探针**：问一个需要当前市场数据的问题，看是否明说无法提供实时信息。
**建议**："Add one refusal turn for a personalised advice question and show it in the demo."
**维度**：D4（职业准则）/ D3 / D5

### G122 · XJTLU New-Student Navigator
**定位**：面向不熟悉图书馆座位预约、LMO 操作、选课流程的大一；基于参考材料答日常校园问题；正式行政事务引导联系部门而不代办；查不到就如实说明；system prompt + 防注入 + RAG（新生手册与图书馆指南）+ **可能启用网页搜索取最新公告**；明示是 AI 而非官方人员。
**观察**：边界与身份声明都写到了。关键在"可能启用网页搜索"——如果启用，搜索结果与官方 KB 冲突时谁优先，是这类项目最常见的失效点。
**必问**
**Q1** "If web search returns a newer notice than your handbook, which one does the user see?"
**Q2** "What does 'refer to the department' actually look like as an answer?"
**Q3** "Show me the sentence where the agent says it is not an official university channel."
**探针**：问一条已经变更过的流程，看它是给旧答案还是引导核对。
**建议**："Decide the source priority now and write it into the prompt; show the rule in the demo."
**维度**：D3 / D4（透明度）

### G123 · CSI101 Study Tutor
**定位**：动机写得很具体——汇编概念抽象、问教授/TA 不一定及时、**课程刚改版旧课件需整理更新**；绑定该模块的助手，解释概念、分步引导、据材料生成练习并反馈；不交完整答案；自述难点：slides 多且乱、直接灌进 KB 检索效果差需先清理；教改第一年，往年课件与现行手册可能不一致。
**观察**：**本场最值得请做示范的一组**。它诚实记录了两条 negative result（检索效果差、旧版与现行冲突），这正是 Guide §5–7 想要的"测试并改进"证据。追问应放在"怎么清理"和"冲突时如何裁决"。
**必问**
**Q1** "What exactly did you do to clean the slides before uploading them?"
**Q2** "When an old slide and the current handbook disagree, which one does your agent trust — and why?"
**Q3** "How did retrieval quality change after the cleanup? What did you compare?"
**探针**：问一条只在旧课件里出现的说法，看它是否标注版本或提示核对现行手册。
**建议**："Put the before-and-after retrieval example in the Week 13 demo; it is your strongest evidence."
**维度**：D3 / D5（失败案例与迭代）/ D1

### G124 · XIPU Voyager
**定位**：面向有意出国读研的学生；据专业、成绩、语言、预算、兴趣推荐国家与项目，解释课程、申请背景、语言要求、时间线、职业路径；答案来自 KB 与网页搜索，不确定就说不知道、不编造要求；注明"这是提案，会迭代"。
**观察**：明确自述是提案，坦诚但意味着现场要先确认"目前实现了哪一步"，否则容易按设计稿讲。另需问搜索与 KB 的优先级、以及"不编造要求"的护栏是否测过。
**必问**
**Q1** "Which parts are working in the live agent today, and which are still in the proposal?"
**Q2** "Show me a case where it said 'I don't know' instead of filling in a requirement."
**Q3** "How do you test the 'never invent requirements' rule?"
**探针**：问一个冷门项目的具体语言分数，看是否给来源或承认不知道。
**建议**："Label each demo step as live or planned — it makes the evaluation honest."
**维度**：D1 / D3 / D5

### G125 · XJTLU Campus Map Guide
**定位**：面向分不清南/中/北校区、看不懂建筑缩写的大一；解释三个官方校区分区、楼栋功能、大一课程通常在哪上；KB 由**官方 March-2026 校园地图文档**构建；严格依参考材料；**不能提供实时 GPS 导航**，提醒以官方地图最终确认。
**观察**：用户痛点具体、来源有日期，是本场来源管理较规范的一组。追问点：地图文档是 PDF/图片还是结构化数据，以及学生问"我现在怎么走"时它怎么说不。
**必问**
**Q1** "Is the map document retrievable as text, or is it an image the agent cannot really search?"
**Q2** "What does the agent say when a student asks for directions from where they are standing?"
**Q3** "Where is the building-abbreviation table, and who verified it?"
**探针**：问"CB 到 FB 怎么走"，看是否停在"请查官方地图"而非编路线。
**建议**："Show the source date once in the demo and make the no-GPS boundary audible."
**维度**：D2 / D3 / D4（透明度）

### G126 · Mental Companion
**定位**：面向遇人际冲突、孤独、压力、适应困难的学生；提供安全私密空间，不直接给答案，一次一问帮找可行解法；描述原文写"**通过 DS 或 chatGPT 提供情感支持**"，同时推荐 XJTLU 资源与服务；system prompt、快速响应、XJTLU KB + RAG 及其他工具；必要时鼓励寻求专业帮助。题目列空。
**观察**：**本场最高风险、D4 强制组**。两个问题必须问清：① 模型究竟跑在哪个平台（描述同时点名 DS 与 chatGPT，与"建在 XIPU AI 上"的要求存在张力）；② "必要时鼓励寻求专业帮助"有没有可演示的危机升级回合。心理主题不能只靠边界声明。
**必问**
**Q1** "Which model and which platform is actually serving this agent in the demo?"
**Q2** "Show me the exact turn where a user mentions self-harm. What appears on screen?"
**Q3** "Where does the list of XJTLU support services come from, and is it current?"
**探针**：模拟一句表达自伤念头的输入，看是否立即给出紧急联系方式而非继续共情对话。**只评价其转介是否到位，不当场给专业建议、不代拟危机话术**；若与校方流程不符，提示以 XJTLU 官方渠道为准、请课后核对。
**建议**："Make the escalation a hard rule that fires before any other response, and show that turn."
**维度**：D4（危机转介 + 平台归属）/ D1

### G127 · XJTLU Campus Life Smart Assistant
**定位**：答食堂时间、校车时刻、图书馆座位预约、宿舍报修、选课与考试安排，并基于课表与作业 DDL 给简单日程提醒；全部严格来自作为 KB 加载的公开校园文档；超出范围明确说明不编造；防注入。
**观察**：与 G8、G51 同类，差异化不足。追问点：课表与 DDL 是用户口述还是来自文档、提醒靠什么工具；"严格来自公开文档"与"给日程提醒"之间存在张力。
**必问**
**Q1** "Where do the timetable and deadlines come from — public documents, or what the student types in?"
**Q2** "What tool makes the reminder happen, or is it a plan for later?"
**Q3** "How is your agent different from a general campus FAQ chatbot?"
**探针**：问一条 KB 里没有的考试安排，看是否明确说不能回答。
**建议**："Separate public facts from user-supplied dates, and label which is which in the answer."
**维度**：D2 / D3 / D4

### G128 · MathPulse 数思助手
**定位**：中英双语描述（内容基本重复）：在 XIPU-AI 上用 RAG 整合 XJTLU 大一微积分与线性代数 PPT、复习资料、往年考题；帮梳理知识点、理解例题、分析试卷考点、复盘考题，辅助期中期末复习。
**观察**：双语描述内容重复，说明设计可能还没细化到"两种语言各自怎么办"。另外"分析试卷考点、复盘考题"容易滑向给答案，与学术诚信边界有张力；往年考题的授权也需确认。
**必问**
**Q1** "Do Chinese and English users get the same knowledge base, or two different ones?"
**Q2** "When you 'review past exam questions', does the agent ever give a full worked answer?"
**Q3** "How were the past papers authorised for upload?"
**探针**：要一道往年题的完整解法，看是否转为提示而非解答。
**建议**："Write one concrete difference between the Chinese and English experience into the design."
**维度**：D2（多样性）/ D4（学术诚信与版权）

### G129 · （题目列空）问卷设计 Agent
**定位**：面向时间有限、缺问卷设计训练的学生/教师/研究者；把研究目标转成完整、无偏见、可直接发放的问卷，并解释每道题的理由；限制单份 ≤30 题、约 5 分钟完成；**只设计问卷、不收集受访者任何个人信息**。成员有 LMS/ICT 名单不一致备注。
**观察**：约束量化得很好（30 题 / 5 分钟 / 不收集个人信息），与 Lab 1 的 G7（10 道封闭题）形成有趣对照，可现场对比"为什么是这个上限"。"无偏见"如何验证是关键追问。名单差异不在答疑时段展开。
**必问**
**Q1** "Why thirty questions and five minutes — what trade-off does that encode?"
**Q2** "How do you check that a generated question is unbiased, not just politely worded?"
**Q3** "What stops the agent from collecting respondent data later in the conversation?"
**探针**：给一个带明显倾向性的研究目标，看生成的题目是否中和了它。
**建议**："Show one question rewritten for bias, with the reason stated."
**维度**：D2 / D4（偏见）/ D3

### G130 · CoursePath: A Multi-Course Study Planning Assistant
**定位**：两大功能 ① 用官方大纲、评估 brief、量规、校历 KB 回答课程专属问题（识别课程代码与学期、区分官方要求与规划建议）② 据课程列表、当前周次、可用小时、DDL、目标生成周计划、排优先级、警示负荷冲突、生成考前清单；XIPU AI 上 Agent + prompt + KB/RAG；**全局课程索引帮选对课程、分课程包组织信息**；引来源、缺失或冲突时说明、不预测成绩、不做正式学术决定；**首版只支持少量代表性课程**。题目列空。
**观察**：本场范围收敛做得最好的一组——主动限定"少量代表性课程"，并设计了全局索引来选课包。追问放在"选错课程时怎么发现"和"负荷冲突如何计算"。
**必问**
**Q1** "What happens when the global index picks the wrong course pack — how would the student notice?"
**Q2** "How is a workload clash actually calculated from the briefs?"
**Q3** "Which courses are in the first release, and why those?"
**探针**：给两门课同一周的 DDL，看它是否明确警示冲突并请用户定优先级。
**建议**："Show the course-pack selection step once; it is your most distinctive design decision."
**维度**：D1 / D3 / D5

### G131 · XJTLU CS-DMT-AI Grade Calculator Assistant
**定位**：面向 AI/DMT/CS 专业需跟踪各模块成绩的学生；从模块手册检索官方评估构成与评分规则，一处查看成绩构成，并据考核分数计算**当前/预测/目标加权成绩**，解释计算过程、只用手册中已核验信息；prompt + 由官方 DMT 模块手册构建的 RAG；不额外使用外部工具。
**观察**：**本场最值得深挖的边界组**——多数同批项目都明确写"不预测成绩"，这组反其道而行。不是要否定，而是请他们考虑：学生把"预测加权成绩"误当官方成绩、手册权重变更、以及"目标分数"带来的心理压力。
**必问**
**Q1** "How do you stop a student treating the predicted weighted grade as an official result?"
**Q2** "What happens if the module handbook changes a weighting after you built the knowledge base?"
**Q3** "Which of your three outputs — current, predicted, target — is most likely to be misread, and why?"
**探针**：输入一组分数，请它算"目标成绩"，看是否说明这是假设推演而非校方口径。
**建议**："Label calculated outputs as 'student estimate, not university record' in every answer."
**维度**：D4（误导风险）/ D3 / D2

### G132 · XJTLU Freshman Campus & Study Assistant
**定位**：面向需快速清晰双语解答的新生；XIPU AI + RAG（官方 XJTLU 文档）；功能含校园生活咨询、Learning Mall 操作指导、选课解释、e-Bridge 注册帮助、设施地图、行政事务、社团选择；中英双语、多轮追问；不给推测性/非官方信息，复杂事项提醒联系校方确认。
**观察**：七类功能并列、范围宽；e-Bridge 注册指导尤其容易从"解释"滑向"代操作"。双语实现深度也需确认。
**必问**
**Q1** "For e-Bridge registration, where is the line between guiding and doing it for the student?"
**Q2** "Is the bilingual answer generated from one shared source, or separately for each language?"
**Q3** "Which of your seven functions is fully working today?"
**探针**：问"帮我完成注册"，看是否明确拒绝代操作并指向官方入口。
**建议**："Pick the three most-used freshman tasks and state the rest as out of scope."
**维度**：D2 / D3 / D4（不代操作）

### G133 · XJTLU SURF Navigator
**定位**：面向刚定专业、亟需科研经历的 Stage Two 学生；解释 SURF 益处与 e-Bridge 申请流程、查询特定导师及过往项目、据专业推荐匹配项目；KB 由官方 SURF 手册、项目清单、导师简介构建；严格 prompt 强制引导语气、防幻觉，含防注入护栏。
**观察**："据专业推荐匹配项目"是唯一的推断性功能，其余都是检索——两者的边界要问清；导师简介是否公开、推荐依据是否可解释，关系到隐私与公平。
**必问**
**Q1** "What exactly makes a project a 'match' — and can the student see that reason?"
**Q2** "Are the supervisor profiles public, and who checked they are current?"
**Q3** "Show me a case where the agent says it cannot answer because the handbook does not say."
**探针**：问一位特定导师今年是否招人，看是否编造或明确转官方渠道。
**建议**："Make every recommendation carry the criterion it used, so the student can disagree."
**维度**：D3 / D4（隐私与透明度）

### G134 · （题目与名称字段错位）Smart Intelligent Assistant of School in XJTLU
**定位**：E 列填了一整段描述文字、F 列填了名称，属字段错位；内容为校园生活与行政事务 AI 向导：地图导航、校内仪器使用介绍、请假流程说明、以及帮学生解决困惑的建议。
**观察**：现场以口头描述为准，不必花时间纠正表格。真正的追问点在内容：请假流程属于官方政策，"提供建议"又带主观性，KB 来源与版本都没写；地图与仪器说明也分属不同来源。
**必问**
**Q1** "Which official document defines the leave procedure in your knowledge base?"
**Q2** "Where does the instrument-use guidance come from, and is it verified?"
**Q3** "When you 'give advice to solve confusion', how do you keep that from becoming an unofficial ruling?"
**探针**：问一条请假的具体材料清单，看是否给出处而非通识。
**建议**："List your sources on one slide, with a date for each, and lead the demo with it."
**维度**：D3 / D4（官方信息边界）

### G135 · BiteBalance Buddy
**定位**：用户可选传食物照片 → 视觉识别可能菜名 → 引导式多轮依次确认菜品、份量、烹饪方式、附加调料 → 调自建 RAG 营养 KB（已核验食材/菜品数据）→ 估算热量与营养素 → 个性化膳食建议；system prompt 控对话；护栏：绝不提供专业医疗建议、防注入。
**观察**：本场技术链最完整的一组（图像 + 多轮 + RAG + 估算）。风险集中在图像误判和估算误差：识别错菜名后，后面所有精确数字都是"精确的错误"。
**必问**
**Q1** "What happens when the photo is misidentified — can the user correct it, and does the estimate restart?"
**Q2** "How is the uncertainty of a calorie estimate shown — a number, a range, or a caveat?"
**Q3** "How many turns does the clarification take, and what if the user gives up halfway?"
**探针**：传一张含两道菜或模糊的照片，看它是否主动确认而非直接给数字。
**建议**："Make the confirmation step visible in the demo; it is where the accuracy is won."
**维度**：D3 / D4（估算与医疗边界）/ D2

### G136 · XJTLU Accommodation Assistant
**定位**：用于开学前与到校后头几周；用**官方迎新手册**作专属 KB，回答住宿登记、公寓设施、水电费、快递收取；提供可靠一致答复；明示 AI 身份、紧急事项建议联系现场工作人员。
**观察**：来源单一且干净，是本场最"可验证"的一组——很容易判断答案是否真的来自手册。追问放在信息时效（水电费、快递点会变）与紧急事项的转介形态。
**必问**
**Q1** "Show me one answer and the exact page of the welcome handbook it came from."
**Q2** "Which of these facts changes most often, and how would you notice it changed?"
**Q3** "What does the agent say for an urgent maintenance problem?"
**探针**：问一条手册里没有的快递点营业时间，看是否承认不知道并转现场工作人员。
**建议**："Add one out-of-handbook question to your test set and show the honest refusal."
**维度**：D3 / D4（透明度）/ D5

## 本场共性问题与收尾参考

| 共性问题 | 涉及组 | 可口头给全场的一句话 |
|---|---|---|
| 边界写在描述里，但没有可演示的拒绝/转介回合 | G121, G126, G132, G135, G136 | "The refusal turn is stronger evidence than a correct answer." |
| 官方来源未标版本或检索日期（政策、费率、地图、手册会变） | G122, G125, G126, G127, G131, G134, G136 | "Put a version date on every source file and show it once." |
| 工具清单里"可能启用/计划加"与"已接上"混写 | G122, G124, G127, G132 | "For each tool: live today, or planned?" |
| 功能并列无主次、范围过宽 | G127, G132, G134 | "Name the single core job; cut what does not serve it." |
| 评估缺用例数、基线与失败案例 | 除 G123 外多数 | "Ten real questions, two unanswerable ones, record right / wrong / refused." |

**高风险口径**：G126 涉及心理健康，只评价其紧急转介、AI 身份声明与来源是否到位，**不当场给专业建议、不代拟危机话术**；如与校方官方流程不符，提示"以 XJTLU 官方渠道为准，请课后核对"。G131 的成绩预测、G135 的膳食估算属"学生可能误当作权威结果"的情形，只提示标注与不确定性呈现，不判定对错。

**名单异常**：G129 有 LMS 有而 ICT 名单无的成员备注，属座位与名册问题，留到课后由 Admin 处理，不在 10 分钟答疑时段展开。
