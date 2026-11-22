# HiAgent「Agent 接入」配置样例（把本地 MVP 注册成一个被评测 Agent）

> 字段名称与约束来自火山引擎官方文档「评测」页（`docs.volcengine.com/docs/86760/2636743`，
> 数据智能体 DataAgent 私有化版）。HiAgent 企业版、高校部署版、AgentKit 评测中心
> 的**菜单名与字段名略有差异**（详见下方对照表），请以你所在部署的实际界面为准。
> 本文不含任何 SDK 调用代码——那些示例代码散见于营销文章，版本不一，不建议照抄。

---

## 1. 先决定走哪条路线（关键）

云平台上的 HiAgent 租户**访问不到你笔记本的 `127.0.0.1`**。三条路线按推荐顺序：

| 路线 | 是否需要 Agent 接入 | 做法 | 适合谁 |
|---|---|---|---|
| **A · 离线回填（默认推荐）** | 不需要 | 直接导入 `evalset_offline_scored.csv`，`candidate_output` 列就是引擎真实输出；评估器对这一列打分，无需在线 Agent | 任何人、任何部署；最省事、可完全离线 |
| **B · 同网可达的桥接** | 需要 | 在 HiAgent 能访问到的内网地址上跑 `agent_bridge.py`，按下表注册 Agent | 私有化 / 校内部署，且与运行本机网络互通 |
| **C · 把 10 条机制在 HiAgent 里重建** | 不需要外部 Agent | 在平台内新建 10 个智能体（工作流 + 知识库 + 插件），用同一份 `evalset.csv` 评测**学生自己搭的版本** | 课程现场、想让学生直接上手平台 |

路线 A 和 C 都不需要开任何端口。路线 B 只有在你确认网络可达、且已设置 `--token` 时才用。

---

## 2. 路线 B：启动桥接服务

```bash
cd project_design/hiagent_eval
python agent_bridge.py                                  # 127.0.0.1:8788
python agent_bridge.py --host 10.0.0.5 --port 8788 --token A_LONG_RANDOM_KEY
python agent_bridge.py --help
```

- 只依赖 Python 标准库；默认绑定回环地址，默认**不启用模型**（用 `data/profile.json`）。
- `GET /health` 返回 `{"ok": true, "archetypes": [...10 个...], "docs": 10, "llm_enabled": false}`。
- `POST /hiagent/invoke` 接收一个用例，返回 `output / branch / evidence_state /
  generation_allowed / archetype / case_id / llm_used / citations / rule_reason`。
- 设置 `--token` 后，请求头必须带 `x-api-key: <token>`，否则返回 401。
- 若 `--host` 不是回环地址，脚本会打印醒目警告；只在可信网络使用。

---

## 3. 控制台里逐项填写

| 官方字段 | 建议值 |
|---|---|
| Agent名称（≤ 50 字） | `Ten configurable MVPs (generic)` |
| Agent描述（≤ 200 字） | `Offline-by-default reference implementation of ten proposal-stage design mechanisms; rule layer runs before generation.` |
| 目标接口地址（≤ 200 字符） | `http://10.0.0.5:8788/hiagent/invoke`（按实际地址改；**不要填 127.0.0.1**） |
| 版本号 | 平台自动生成，不可编辑 |
| Input Field JSON | 见下 |
| Output Field JSON | 见下 |
| body 参数 | 见下，填完点「验证 JSON」 |
| header | `{"Content-Type": "application/json", "x-api-key": "A_LONG_RANDOM_KEY"}`（未设 token 时去掉 `x-api-key`） |

**Input Field JSON**

```json
{
  "input": "string",
  "archetype": "string",
  "case_id": "string",
  "role": "string"
}
```

**Output Field JSON**

```json
{
  "output": "string",
  "branch": "string",
  "evidence_state": "string",
  "generation_allowed": "string",
  "llm_used": "boolean",
  "citations": "array"
}
```

**body 参数**（`${...}` 是平台占位写法示意，按平台实际语法替换）

```json
{
  "input": "${input}",
  "archetype": "${archetype}",
  "case_id": "${case_id}",
  "role": "primary"
}
```

`archetype` 可以省略：桥接服务会从 `case_id` 的前缀（如 `C7_PROBE_27` → `C7`）推导；
两者都缺时默认 `C2`。角色省略时默认 `primary`。

---

## 4. 不同版本菜单名对照

| 版本 / 产品线 | 评估标准 | 评测数据 | 执行 | 结果形态 |
|---|---|---|---|---|
| HiAgent / DataAgent 私有化（官方文档） | 评测方法（LLM 评测方法，可选预置模板或自定义提示词） | 评测集（默认列 `input`、`reference_output`，支持自定义列） | 评测任务 | 得分 + 得分理由，可视化报告，支持导出 |
| AgentKit 评测中心（官方文档） | 评估器（绑定一个评估模型 + 一套规则，可内置/自定义/克隆） | 评测集（本地文件上传，或从历史 Trace 汇集） | 评测任务 | 总分、通过率、节点得分、低分用例；**负分制 100 分基准** |
| 高校部署版（如华中师大 HiAgent 教育智能体平台） | 评测 → 评估器 | 评测 → 评测集 | 评测 → 评测任务 | 观测 → 指标监控、链路追踪 |

**共同骨架只有三件事：评测集 + 评估器 / 评测方法 + 评测任务。** 本包导出的 CSV
只依赖这个骨架，不依赖任何具体 SDK 或版本号。

评测集侧还需注意（均来自官方文档）：
- 自定义列名仅支持**英文、数字、下划线，且以英文字母开头** → 本包全部列名合规。
- 本地导入支持 `csv / xlsx / xls`（部分版本还支持 `zip`），单文件上限 200 MB，
  一次仅一个文件；导入方式可选「追加数据」或「全量覆盖」。
- **添加数据后必须点「提交新版本」**（如 `0.0.1`），只有正式版本才能被评测任务关联。
- 评测集一旦删除不可恢复；建议先用「追加」而不是「全量覆盖」试一次。
