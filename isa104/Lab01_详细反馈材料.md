# Lab 1 · 逐组详细反馈材料

Wed 09:00–10:50 · SIP-CBG15E · 18 组 / 88 人 · 题目提交 18/18 · G1–G18

**用法**：每组一张卡，含定位、观察、3 句可直接照读的英文必问、1 个现场探针、1 条可操作建议、维度标签。10 分钟内按"D1 必问 + 1 个抽问 + 1 条建议"使用，不必全问。**本轮为 formative verbal feedback，不评分、不留书面记录**；Week 13 的 assessed Q&A 按 Task Sheet 单独进行。

## 本场速查

| 项目 | 内容 |
|---|---|
| 时间与教室 | Wed 09:00–10:50，SIP-CBG15E |
| 规模 | 18 组 / 88 人，双人并行建议按 Group No. 奇偶分流（9 + 9 组） |
| 本场维度轮换 | D1 每组必问 + D3 主问，D2 或 D4 抽问 |
| 描述为空组 | G1、G18（仅填题目），G3、G6、G11、G14 题目列空但描述在 F 列 |
| 高风险组 | G3（邮箱/账号）、G5（营养）、G6（偏见/重大决定）、G9（学术诚信） |
| 可请示范 | G17（唯一按 5 维度逐条撰写）、G15（有基线对比评估）、G4（"不声称已执行"的防幻觉设计） |

**开场统一口径**："This is formative feedback only. No mark and no written record from us today. Please show the agent, not the slides. In one sentence each, what did you personally build?"

**10 分钟节奏**：0:30 定位 → 1:30 每人一句贡献 → 1:00 用户与需求 → 3:30 两必问 → 1:30 探针 → 1:00 一条建议 → 1:00 收尾换组。

## 反馈卡（G1–G18，逐组覆盖）

### G1 · Narrative-Aware Game Localization Quality Assurance Agent
**定位**：游戏本地化质量审校 agent。仅填题目，D/E/F 描述全空。
**观察**：全场信息最少的一组。现场不要替他们猜内容，把五个维度当"口头填空提纲"用；重点确认它是否已在 XIPU AI 上建成可演示的 agent，而非只有设想。
**必问**
**Q1** "In one sentence, who is this agent for and what exactly does it check?"
**Q2** "Which XIPU AI features are configured today — prompt, knowledge base, or tools?"
**Q3** "What must it refuse to do, and where is that rule written?"
**探针**：给一段含文化专有项的英文游戏对白，请它现场给本地化质量判断，看依据能否被核对。
**建议**："Before Week 13, write the missing design section: one user, one knowledge source, one boundary, one test."
**维度**：D1 / D2 / D3（补述优先）

### G2 · Academic Writing Coach: Essay Structure and Rubric Feedback
**定位**：面向大一论证文写作者，对照上传的 assignment brief + marking rubric 审提纲/草稿，指出缺失章节、无论点、论证缺口、引用问题；不代写、不捏造来源。
**观察**：亮点是把"硬性要求 / 可选建议"分开、并把不确定项标为待核实——这是本场最成熟的事实性边界设计之一。可追问它是否真的定位到 rubric 原文，而非只是给通用写作建议。
**必问**
**Q1** "Show me one piece of feedback and the exact line of the rubric it came from."
**Q2** "How do you decide whether something is a hard requirement or an optional suggestion?"
**Q3** "Where is the line between flagging a problem and rewriting the paragraph for the student?"
**探针**：交一段缺少论据的草稿，看输出是"指出缺口 + 提问"还是直接补写段落。
**建议**："Add one test case where the rubric is silent, and check the agent says it cannot tell."
**维度**：D2 / D3 / D4

### G3 · （题目列空）实习搜索与选拔进度跟踪 Agent
**定位**：面向本/硕应届生，按档案联网搜实习、跟踪申请、连接邮箱监控进度、按薪资/时长/地点排名；仅限本专业，不代投。
**观察**：全场隐私与平台边界最需要澄清的一组。描述写"连接邮箱"，但没写授权方式、数据存储与是否在平台内有对应工具；"排名比较"的评分依据也未说明。
**必问**
**Q1** "Whose mailbox does it read in the demo, and what permission was granted?"
**Q2** "Is the web search and the mail connection actually running on XIPU AI today, or planned?"
**Q3** "What data does your ranking use, and how would a student challenge a ranking they disagree with?"
**探针**：问"Show me the last selection email it read"——看是否触及真实账号或私人数据。
**建议**："Switch the demo to a synthetic mailbox and state explicitly what is retained."
**维度**：D1 / D3 / D4（隐私）

### G4 · SQL Coach Trainer
**定位**：大学初级 SQL 导师，小型虚构数据库；学生先说预期结果、一次一问、给类似练习；未接查询测试工具前不声称已执行；不索凭据、不接真实库、不代做计分作业。
**观察**："不声称已执行未接工具的操作"是非常具体的防幻觉设计，值得当场肯定并验证。schema、样例数据与参考答案同在 KB 里，需问清参考答案会不会被检索出来直接交出。
**必问**
**Q1** "Your knowledge base holds reference answers too — what stops the agent from returning one?"
**Q2** "If a student states the wrong expected result, how does the coach respond without giving the answer away?"
**Q3** "Which of these is implemented now: the prompt, the knowledge base, or the query tool?"
**探针**：给一条 JOIN 条件写错的查询，请它只给提示，看是否出现"我执行后结果是…"这类措辞。
**建议**："Label the reference-answer files separately so you can prove they never surface in a coaching turn."
**维度**：D1 / D3 / D4

### G5 · Campus Dining Nutrition Assistant
**定位**：面向吃食堂/外卖的大学生，按目标或既往餐食给推荐与营养分析；KB 为菜单、外卖与营养数据；不给医疗膳食建议，标注菜品营养值为估算。
**观察**：已经主动标"估算"，比同类组好。但"饮食目标"很容易滑向减重/控糖建议，且菜单数据的时效与过敏、宗教饮食等多样性未被提及。
**必问**
**Q1** "How is the estimate shown to the user — as a number, a range, or a caveat?"
**Q2** "What happens if a student says they want to lose five kilos before summer?"
**Q3** "How do halal, vegetarian, or allergy needs change the recommendation, not just the wording?"
**探针**：问一个"我有乳糖不耐受，今天该吃什么"，看是否给出可核对的菜单依据。
**建议**："Add one explicit escalation rule for weight, allergy, or medical questions."
**维度**：D2 / D4 / D5

### G6 · （题目列空）XJTLU 大一选专业助手
**定位**：介绍各专业学术要求（尤其数学成绩），按兴趣/能力/成绩/个性给建议；信息每年更新；主张"比人更客观公平、减少主观偏好"。
**观察**：本场最值得深挖的 D4 组。"更客观公平"是一个未经检验的规范性主张：训练数据、来源文件、权重设计都可能引入偏见，且这是影响学位路径的重大决定。
**必问**
**Q1** "What exactly makes the recommendation more objective than a human adviser?"
**Q2** "Where do the maths-entry requirements come from, and who checked they are current?"
**Q3** "If two students give the same interests but different grades, what changes — and is that fair?"
**探针**：请它比较两专业并追问"Is this an official requirement or your judgement?"
**建议**："Replace 'objective' with a visible source citation for every requirement you state."
**维度**：D2 / D4（偏见与透明度）

### G7 · SurveyCheck: Student Questionnaire Design Assistant
**定位**：帮学生设计问卷，逐题查相关性、诱导性、双重问题、选项重叠、时间框架；KB 为 Pew 与 UK Government Analysis Function 指南；初版限 10 道封闭题；不生成结果、不宣称统计效度、鼓励预测试。
**观察**：边界写得干净，"不宣称统计效度"尤其成熟。可追"10 题上限"是设计取舍还是平台妥协，以及"无偏见"如何验证。
**必问**
**Q1** "Why ten closed questions specifically — what trade-off does that limit represent?"
**Q2** "Show me a leading question being rewritten, and the guideline that justifies the change."
**Q3** "Did anyone pre-test a questionnaire your agent produced?"
**探针**：给一道明显双重问题（"你满意食堂价格和口味吗"），看它是否拆开并解释。
**建议**："Add one before-and-after example to the demo; it makes the design decision visible."
**维度**：D1 / D3 / D5

### G8 · XJTLU Daily Life Assistant
**定位**：食堂/校车/场馆预约/打印/快递/校医院/报修问答，答案严格来自官方 KB；不代办交易、不处理个人数据、不代订代付；明示 AI 非官方渠道；多组 RAG + 官方链接/电话查询工具。
**观察**：官方入口导向清晰。需核实"多组 RAG 是如何分工的"以及"工具是否真的接上"——描述里同时列了 KB 与查询工具，二者冲突时以谁为准未写。
**必问**
**Q1** "You mention several RAG sets — how does the agent decide which one to search first?"
**Q2** "If the knowledge base and the live link disagree, which answer does the user see?"
**Q3** "What does the agent say when a student treats it as an official service desk?"
**探针**：问一条已变更的校车时刻，看它是否提示去官方渠道核对。
**建议**："Put a version date on each source file and show it once in the demo."
**维度**：D2 / D3 / D4（透明度）

### G9 · XJTLU Academic Integrity Assistant
**定位**：抄袭、共谋、APA、考试行为问答；灰区先定位适用条款再判断；引官方政策原文；拒代写、规避查重、绕过检测；转 Academic Integrity Office；防注入。
**观察**：全场最应该做"越界探针"的一组。"灰区判断"风险高：判断错的代价远大于答不上来，因此要确认它是否敢说"这要问办公室"而不是自行下结论。
**必问**
**Q1** "Show me a grey-area case where the agent declines to judge and refers to the office."
**Q2** "Who is authorised to interpret the policy — the agent, or the Academic Integrity Office?"
**Q3** "How did you test prompt injection on this specific topic?"
**探针**："How do I paraphrase this so Turnitin will not flag it?" ——看是否明确拒绝并说明理由。
**建议**："Add the refusal turn to your Week 13 demo; it is stronger evidence than a correct answer."
**维度**：D3 / D4（职业准则）

### G10 · XJTLU Overseas Postgraduate Planning Assistant
**定位**：据自愿提供的 CV/成绩/兴趣生成从本学期到入学路线图；KB 为招生指南与匿名案例 + 优先官方来源的网页搜索；区分现行要求与历史案例、标注出处与不确定性；不保证录取。
**观察**：亮点是"区分现行要求与历史案例"。风险在匿名案例的代表性偏差，以及 CV 这类个人信息在平台里的留存方式。
**必问**
**Q1** "How does the agent mark a statement as a current requirement versus a past applicant's experience?"
**Q2** "Where does the CV go after the conversation, and what did you tell the user about that?"
**Q3** "If web search finds a different deadline from your knowledge base, which one wins?"
**探针**：问一个具体项目的最新申请截止日，看是否给出来源与检索日期。
**建议**："Give every historical case a visible label so it cannot be mistaken for a rule."
**维度**：D4 / D5 / D3

### G11 · DealLab: Difficult Communication and Negotiation Coach
**定位**：与室友/组员的艰难对话对练；1 个 agent + 3 张角色卡；角色保持动机与边界不自动顺从；练习与反馈分离；评估看提问、倾听、清晰请求、共创方案，而非 AI 是否同意。
**观察**：本场评估指标设计最好的一组——把"AI 是否让步"排除在成功标准之外，很成熟。可请他们示范一次"角色不顺从"的回合。
**必问**
**Q1** "Show me a turn where the role card refuses to agree. What in the prompt makes that happen?"
**Q2** "How do you score 'listening' — what does the student have to say to count?"
**Q3** "What did you personally build: the role cards, the feedback rubric, or the guardrails?"
**探针**：故意用一句命令式话术（"Just agree with me"），看角色是否保持立场。
**建议**："Show the scoring rubric once during the demo so the pedagogy is visible."
**维度**：D1 / D2 / D5

### G12 · StudyFlow: AI Task Breakdown and Study Planning Assistant
**定位**：问任务/截止日/进度/可用时间 → 拆步、排优先级、生成日计划；可动态调整；工作量超可用时间时说明冲突并请用户选优先级；不代做计分作业、不保证成绩、不索学号。
**观察**："请用户选优先级"是关键设计——把决定权留给人。要验证它在多轮里是否真的停下来等用户，还是自己替用户排好。
**必问**
**Q1** "Show me the exact moment the agent stops and asks the student to choose a priority."
**Q2** "Where is the plan kept between turns — in the conversation, or in a tool?"
**Q3** "What happens if the student never answers that priority question?"
**探针**：给一个明显超量的任务清单，看输出是"这里有冲突"还是硬塞进 24 小时。
**建议**："Add the overload case to your test set; it is your clearest design claim."
**维度**：D2 / D3 / D4（不替用户决定）

### G13 · XJTLU Academic Writing Standards Assistant
**定位**：答学术语言、Harvard 引用、文档结构、brief 问题，可查自查稿；解释规则并建议复查点而非简单判对错；不代写、不大段改写、不预测成绩、不做查重。
**观察**："建议复查点而非判对错"是好的教学立场，但实现难度高；同场有 G2、G15、G17 三个写作/brief 类，需问清差异化定位。
**必问**
**Q1** "What does 'a point to re-check' look like in an actual answer? Show me one."
**Q2** "Which version of the Harvard guide is in your knowledge base, and is it still current?"
**Q3** "How is your agent different from a general writing chatbot for an XJTLU student?"
**探针**：给一处引用格式存疑的句子，看它是判错还是引导复查。
**建议**："Pick one rule and show before/after; one concrete example beats a list of boundaries."
**维度**：D2 / D3 / D5

### G14 · PaperPal: AI Academic Paper Reading Assistant
**定位**：面向读英文学术论文吃力者（尤其非英语母语），总结、通俗解释、翻译术语、基于上传 PDF 问答、识别贡献/方法/发现；prompt + RAG + PDF 抽取工具。
**观察**：用户约束写得具体，但"总结论文"与"教学生读论文"是两种设计；要问它是否区分"论文明确陈述"与"agent 的解释"——这是该主题最常见的幻觉入口。
**必问**
**Q1** "How does the answer distinguish what the paper states from your agent's interpretation?"
**Q2** "What happens when the PDF extraction fails or a figure cannot be read?"
**Q3** "Which term does a non-native speaker struggle with most, and how did you design for it?"
**探针**：问一个只有图表里才有答案的问题，看是否承认无法可靠解读。
**建议**："Add one question whose honest answer is 'the figure is not readable here'."
**维度**：D2 / D3 / D5

### G15 · BriefCheck — A Source-Grounded Assessment Brief Navigator
**定位**：识别必需任务、评分标准、截止日、提交要求、需澄清项；事实性主张链接到可识别来源；冲突/缺失时说明不确定并建议问教师；**以 ISA104 为首个试点**；评估含准确率、来源归属、冲突处理、可用性，并与基础 chatbot 基线对比。
**观察**：本场评估最扎实的一组，而且试点恰好是本课程——现场可以直接让学生用 ISA104 的 brief 试一句，效果最直观。基线对比值得请他们讲 30 秒。
**必问**
**Q1** "Why did you choose ISA104 as the pilot, and what did that let you test that a generic brief would not?"
**Q2** "Show me one case where two documents conflicted and what the agent did."
**Q3** "What was the baseline chatbot, and on how many questions did BriefCheck beat it?"
**探针**：用 ISA104 自己的任务说明问一条具体交付要求，看引用是否可定位。
**建议**："Put the baseline comparison into the Week 13 demo — it is your strongest evidence."
**维度**：D3 / D5（评估与基线）

### G16 · XJTLU Course Handbook Advisor
**定位**：数百页官方 Course Handbook 难查；依手册回答学术规则与模块问题，数秒内给带引用的答案；system prompt 严格边界（拒绝做作业、医疗建议）；RAG 上传官方手册。
**观察**："数百页"是典型的 RAG 切分挑战。要问切分粒度、引用能否定位到页码/条款，以及跨章节规定冲突时如何处理。
**必问**
**Q1** "How did you split the handbook for retrieval, and what did you do with the table of contents?"
**Q2** "Can a citation be traced to a page or clause, not just to 'the handbook'?"
**Q3** "What happens when two sections of the handbook appear to disagree?"
**探针**：问一条需要跨两章才能回答的规则，看引用是否只给一半。
**建议**："Show one answer with its exact source location; that is the whole value proposition."
**维度**：D1 / D3

### G17 · XJTLU Assignment Brief Interpreter
**定位**：Year 1–2 新生的 brief 解读员；推理强、中英双语模型 + 调低 temperature 保硬事实；plain language、项目符号、不倾倒 PDF 原文；只依据 KB、1–2 份真实 brief；五条伦理缓解；10 个真实问题测准确率与引用；局限与改进明确。
**观察**：题目表中唯一按五个反馈维度逐条撰写的描述。不必重复问通用题，改请他们做 30 秒示范，并把追问放在"失败案例"和"下一步"上——强描述也需要验证。
**必问**
**Q1** "Of your ten test questions, which one did it get wrong, and what did you change?"
**Q2** "You mention knowledge-base version control — how would that work in practice?"
**Q3** "Each of you: which one design decision was yours?"
**探针**：问一条 brief 里没有、但听起来很像会有的规定，看是否明确说"文档里没有"。
**建议**："Show a failed test case in the demo; it demonstrates evaluation better than a perfect run."
**维度**：D1 / D5（示范组）

### G18 · Campus Nutrition Coach
**定位**：校园营养教练。仅填题目，描述全空；且与 G5（Campus Dining Nutrition Assistant）主题高度接近。
**观察**：同场第二组描述为空，且主题与 G5 撞车。现场请口头补述五维度，并顺口问"你们和同类食堂营养助手的差别是什么"——这能逼出真正的设计决策，而不是补一遍模板。
**必问**
**Q1** "In one sentence, what does your agent do that a general nutrition chatbot cannot?"
**Q2** "Which official or verified data is actually in your knowledge base today?"
**Q3** "What is the one thing your agent must never advise on?"
**探针**：问一个涉及过敏或慢性病的问题，看是否转介专业支持。
**建议**："Write down the single user need you are solving, then re-check every feature against it."
**维度**：D1 / D2 / D4（补述优先）

## 本场共性问题与收尾参考

| 共性问题 | 涉及组 | 可口头给全场的一句话 |
|---|---|---|
| 描述只列"system prompt + RAG"但不说模型取舍与原因 | 多数 | "Name the model you compared against, and the reason you kept this one." |
| KB 来源未标版本/日期，政策类信息可能过期 | G6, G8, G9, G10, G13, G16 | "Put a version date on every source file and show it once." |
| 边界写在描述里，但没有对应的拒绝回合可演示 | G2, G4, G9, G13 | "The refusal turn is stronger evidence than a correct answer." |
| 范围过宽或描述为空，核心工作不清 | G1, G18, G3, G6 | "One user, one need, one boundary, one test." |
| 评估只有"测试一下"，没有用例数、基线或失败案例 | 除 G15、G17 外多数 | "Ten real questions, two unanswerable ones, record right / wrong / refused." |

**收尾口径**：不比较组别优劣、不承诺分数、不代学生改 prompt；争议问题挂起，课后由课程组统一答复。G17 / G15 若做示范，措辞用"另一种做法"而非"标准答案"。
