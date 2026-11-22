# 整合版 Streamlit 应用 · 统一走 AMAX Router

**一句话**：把「十个通用可配置 MVP + HiAgent 评估模块对接」整合成一个 Streamlit 应用，
所有模型调用只经过 **AMAX Token Router** 一个网关；默认完全离线，零账号也能跑完整流程。

---

## 1. 架构

```
                    ┌──────────────────────────────────────┐
                    │  llm_router.py  ·  唯一模型网关        │
                    │  https://ai.amaxsmp.com/v1            │
                    │  model = amax-router (自动路由)        │
                    │  key: env → st.secrets → 会话临时输入   │
                    └───────────────┬──────────────────────┘
                                    │  chat / chat_json / 调用审计
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
  10 个 MVP 的              评估器 A（逐用例          评估器 B（提案阶段
  有据回答                  LLM 裁判）                五维度问题）
  (mvp_engine.run)          (judge_case_prompt)     (judge_design_prompt)
        │                           │                           │
        └───────────────────────────┼───────────────────────────┘
                                    ▼
                     streamlit_app.py · 8 个页面
                                    │
                     hiagent_eval/ 40 条评测集（本地生成 / 下载 / 断言校验）
                                    │
                     导出 CSV → 导入 HiAgent 评测集 → 评测任务 → 报告
```

**统一是怎么做到的**：`llm_router.bind_engine()` 在运行时把 `mvp_engine.llm_complete`
替换成网关调用，**不修改 `mvp_engine.py` 一个字符**（所以它自己的 `selftest.py` 不受影响）。
评估器 A / B 直接调 `llm_router.chat_json()`。全应用再没有第二处打开模型 URL。

> **在 `mcp-eval-platform` 主应用里**：根 `app.py` 会调用 `llm_router.use_repo_gateway()`，
> 此时请求统一委托给仓库唯一的 `core/llm_client.py`（同一 AMAX Token Router、同一密钥），
> `llm_router.py` 只负责调用审计；作为独立包运行时仍用自带的 OpenAI 兼容适配器。
> 开关默认关闭，离线演示与全部验证不受影响。

---

## 2. 本地运行

```bash
cd project_design
streamlit run streamlit_app.py
# 指定端口
streamlit run streamlit_app.py --server.port 8501
```

打开 `http://localhost:8501`。`requirements.txt` 只有 `streamlit>=1.50`
（用了新版 `width="stretch"` 写法，避开已过弃用期的 `use_container_width`），
其余全用 Python 标准库（本机实测 Streamlit 1.65.0 / Python 3.10.11）。

**不配任何密钥也能用**：默认离线，10 个 MVP 走抽取式答案、评测集走本地规则判定。
只有「评估器 A / B 的语义裁判」和「启用模型后的有据回答」才需要网关。

---

## 3. AMAX Router 配置

AMAX Token Router 是 OpenAI 兼容网关，本机既有范例（FDE 工具链 `forge_amax.py`）用的就是它：

| 项 | 值 |
|---|---|
| `AMAX_BASE_URL` | `https://ai.amaxsmp.com/v1`（内部自动拼 `/chat/completions`） |
| `AMAX_MODEL` | `amax-router`（网关自动路由；换成具体模型名只改这一处） |
| `AMAX_API_KEY` | 由环境变量 / `st.secrets` / 会话临时输入提供 |

优先级：**环境变量 → `.streamlit/secrets.toml`（或 Cloud Secrets）→ 应用内会话临时输入**。
密钥不写 `profile`、不落盘、不进调用日志、不提供下载；界面只显示掩码。

```bash
# 本地临时（不写文件）
export AMAX_API_KEY=...        # Windows: set AMAX_API_KEY=...
streamlit run streamlit_app.py
```

或复制 `.streamlit/secrets.toml.example` 为 `.streamlit/secrets.toml` 后填入
（该文件已被 `.gitignore` 排除）。在应用「1 · 设置与文档」勾选启用，并可做一次
显式连通性测试。调用审计会记录模型 / token / 耗时 / 成败，不含密钥与提示词正文。

---

## 4. 八个页面

| 页面 | 内容 |
|---|---|
| 0 · 总览 | 整合了什么、三条原则、快速开始 |
| 1 · 设置与文档 | 通用 profile、知识库上传/删除、网关配置与连通性、调用审计 |
| 2 · 十个 MVP | C1–C10 逐条真实运行，证据态 / 分支 / 生成放行 / 引用 / 教学示意 |
| 3 · HiAgent 评测集 | 生成 40 条、筛选、全量本地断言判定、下载三份 CSV、复制配置列清单 |
| 4 · 评估器 A | 单条或最多 5 条抽样，规则判定 + 网关语义裁判，可预览将发送的提示词 |
| 5 · 评估器 B | 输入选题描述，产出五维度问题；**禁止分数、不下载、不留记录** |
| 6 · 报告与回流 | 汇总指标、维度分布、低分用例、回流闭环、五维度现场提问表 |
| 7 · 边界与部署 | 运行/部署命令、公网安全边界、文件清单 |

---

## 5. 部署到 Streamlit Community Cloud

1. 若从本仓库单独部署，把 `project_design/` 当作应用根，包含 `streamlit_app.py`、
   `llm_router.py`、`mvp_engine.py`、`hiagent_eval/`、`requirements.txt`、
   `.streamlit/config.toml`、`.streamlit/secrets.toml.example`、`.gitignore`、
   `README_Streamlit.md`。在本仓库内整合运行时，主应用是仓库根的 `app.py`，
   新增页面见 `modules/project_design_board.py`。
2. **不要**提交 `.streamlit/secrets.toml`、`data/kb.json`、任何含密钥的文件
   （已由 `.gitignore` 排除；提交前再跑一次密钥扫描）。
3. Streamlit Cloud → New app → 选仓库 → Main file path 填 `streamlit_app.py`。
4. Advanced settings → Secrets 填 `AMAX_API_KEY`（**可留空**）。
5. Deploy。默认离线，无密钥也能完整演示。

> **仓库只交付「可部署项目 + 本地运行验证」。** 云端发布需要对应 GitHub 仓库
> 与 Streamlit 账号授权；不要在未确认前推送代码，不要提交任何密钥。

**公网部署的硬边界**：只做演示——使用通用示例文档 + 离线模式。
不要上传真实文档、不要填真实密钥。上传内容虽只存会话内存，但浏览器到云端服务商之间的
传输不在本包控制范围内。真实使用请跑本地或内网。

Streamlit Cloud 文件系统是临时的：本应用把 profile / 文档 / 结果全部放在
`st.session_state`，不依赖写文件，重启即回到通用默认值。

---

## 6. 验证

```bash
python verify_streamlit.py       # 语法 / 密钥 / 通用性 / 统一路由注入 / 评测集复用
python selftest.py               # 原 HTTP 包自检（未被改动）
python hiagent_eval/verify_hiagent.py   # 40 条用例与桥接端到端
```

---

## 7. 与原有文件的关系

| 原文件 | 现在 |
|---|---|
| `app.py` + `ui.html`（本地 HTTP 服务） | 保留可用，Streamlit 不依赖它 |
| `hiagent_eval/agent_bridge.py` | 保留，供 HiAgent 在线 Agent 接入 |
| `mvp_engine.py` | **零改动**，被 Streamlit 与评测集共用 |
| `hiagent_eval/build_evalset.py` / `verify_hiagent.py` | **复用**，不重复实现 |
| 中文对接指南（独立 docx 交付） | 仍是对接说明，不随代码仓库分发；Streamlit 是运行时整合 |

三条原则不变：规则层在生成之前；评测集不自证（回归基线 + 独立硬约束）；
工程回归（有分数）与课堂口头反馈（禁止分数）分开。
