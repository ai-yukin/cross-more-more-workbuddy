---
name: cross-more-more-workbuddy
slug: cross-more-more-workbuddy
version: 1.1.2
displayName: 跨多多-跨账号会话接续-WorkBuddy电脑版专用©Yukin
display_name: 跨多多 · 跨账号会话接续
display_name_en: Cross-More-More · Cross-Account Session Handoff
summary: "为 WorkBuddy 量身定制的跨账号会话接续 Skill。在同一台电脑的 WorkBuddy 上，A 账号聊到一半，切到 B 账号新开一个窗口，还能接着把 A 账号没干完的工作继续干下去。"
summary_en: "A cross-account session handoff Skill built for WorkBuddy. On the same computer, start a task in account A, switch to account B and open a new window — B picks up right where A left off."
description: 为 WorkBuddy 量身定制的跨账号会话接续 Skill。在同一台电脑的 WorkBuddy 上，A 账号聊到一半，切到 B 账号新开一个窗口，还能接着把 A 账号没干完的工作继续干下去。 国内版、国际版中英文对话都能用，两版之间也能互相接续。 Works for both Chinese and international WorkBuddy (desktop / WorkBuddy AI), in Chinese or English conversations, and hands work over even between the two editions.
description_zh: 为 WorkBuddy 量身定制的跨账号会话接续 Skill。在同一台电脑的 WorkBuddy 上，A 账号聊到一半，切到 B 账号新开一个窗口，还能接着把 A 账号没干完的工作继续干下去。
description_en: A cross-account session handoff Skill built for WorkBuddy. On the same computer, start a task in account A, switch to account B and open a new window, and continue right where A left off. Works for both Chinese and international WorkBuddy (WorkBuddy AI), in Chinese or English, and hands work over even between the two editions.
author: Yukin
license: MIT
category: productivity
tags: [跨账号会话接续, 多账号并行, 换号续做, 积分告急, 工作连续性, 会话接续, 接上次, 换号继续, 跨多多, 交接件, 上下文桥, 记忆接续, WorkBuddy, WorkBuddy电脑版, WorkBuddy AI, 会话交接, 项目账本, 跨账号, cross-more-more, session handoff, cross-account, multi-account, context bridge, WorkBuddy]
agent_created: true
visibility: public
homepage: https://skillhub.cn/skills/user_c23d5798/cross-more-more-workbuddy
---

# 跨多多 · 为 WorkBuddy 量身定制的跨账号会话接续 Skill

**一句话**：在同一台电脑的 WorkBuddy 上，A 账号聊到一半，切到 B 账号新开一个窗口，还能接着把 A 账号没干完的工作继续干下去。

**适合谁**：拥有多个 WorkBuddy 账号，且在同一台电脑上操作 WorkBuddy 的用户。本技能适配 **WorkBuddy 电脑版**（国内版）与 **WorkBuddy AI**（国际版），中文对话、英文对话都能用；只覆盖同一台电脑、同一个系统账号下的会话（换电脑、换系统用户接不上）。

**Who it is for**: users with more than one WorkBuddy account on the same computer. Works with both WorkBuddy desktop (China) and WorkBuddy AI (international), in Chinese or English conversations. It only covers sessions under the same computer and the same OS user account.

**五种组合都支持（同一份 Skill）**：

| 场景 | 老号（A）→ 新号（B） | 支持 |
| --- | --- | --- |
| ① 国内版 · 中文对话 | 国内版 A → 国内版 B，全程中文 | ✅ |
| ② 国内版 · 英文对话 | 国内版 A → 国内版 B，全程英文 | ✅ |
| ③ 国际版 · 英文对话 | WorkBuddy AI A → WorkBuddy AI B，全程英文 | ✅ |
| ④ 国际版 · 中文对话 | WorkBuddy AI A → WorkBuddy AI B，全程中文 | ✅ |
| ⑤ 国内版 ↔ 国际版 | 国内版 A ↔ WorkBuddy AI B，双向、中英文皆可 | ✅ |

版本与界面语言只决定触发词说中文（「跨多多」）还是英文（Cross-More-More），不影响能否接续；混着来（中文老号 → 英文新号、国内版老号 → 国际版新号）同样成立。两个版本都装时各自装一次同一份 Skill，账本共享。

**什么时候需要它**

- **A 账号积分告急，B 账号还有富余**：在 A 账号把一件事聊到一半、积分快用完 → 同一台电脑切到还有积分的 B 账号，新开窗口说一句「用跨多多继续上次的项目」，A 账号的进度原样接过来，接着把没干完的活干完。
- **几个人、几个号，接力做同一个项目**：同一台电脑上几个人各有各的 WorkBuddy 账号，这次用甲的号推进、下次换乙的号、再下次换丙的号——各花各的积分，互不冲突；每次交接前在旧号说一句「用跨多多记住这个项目」。
- **工作号和私人号分工**：白天用工作号把方案聊到一半，晚上用私人号接着做；或一个号做调研、另一个号做落地——不用重新讲一遍背景，也不用翻聊天记录复制粘贴。

**它是什么**：只做一件事，也只做在 WorkBuddy 上——把用户在**另一个账号**里聊过的工作，原样接到**当前账号**的这次对话里，让当前会话知道「上次做到哪、还有什么没定、最后一条回复说了什么」，然后停下来等用户发话。

- **接着干**：换号后说一句话，新账号直接拿到「上次做到哪、还有什么没定、最后一条回复说了什么」
- **只读**：不修改、不写回任何账号的会话记录；只把用户自己的内容读出来交给当前会话
- **不外发**：不联网、不上传；只有用户主动导出的交接件才会离开当前会话，而且默认脱敏
- **不搬运**：把会话内容读出来交给当前对话，**不搬运会话列表、不搬家、不跨设备**

## 什么时候用（认「跨多多」+ 意图，句式不限）

只要用户句子里**含「跨多多」**且表达下面某种意图就触发，不要求一字不差。英文对话里同样触发：句子里含 **Cross-More-More**（大小写、空格不限，如 cross more more）加对应意图词即可。

| 用户在英文里说什么 | 做什么 |
| --- | --- |
| Cross-More-More + remember / note / mark this project | 动作 A：记住并准备交接 |
| Cross-More-More + continue / resume / pick up this project | 动作 B：接续（只呈现，不续做） |
| Cross-More-More + projects / list / what projects | 列已标记项目（`projects`） |
| Cross-More-More + hand off / export handoff | `handoff` / `handoff --export` |
| Cross-More-More + accounts / read <session> | `accounts` / `ledger` / `show` |

| 用户说什么 | 做什么 |
| --- | --- |
| 含「跨多多」+ 记住 / 记一下 / 标记 / 标记这个项目 | 动作 A：记住并准备交接（扫待确认、写总结、写账本、回执） |
| 含「跨多多」+ 继续 / 接续 / 接着 / 继续这个项目 | 动作 B：接续（只呈现，不续做） |
| 含「跨多多」+ 有哪些项目 / 看看项目 / 项目列表 | 列已标记项目（`projects`） |
| 含「跨多多」+ 交接 / 导出交接件 | `handoff` / `handoff --export` |
| 含「跨多多」+ 看看账号 / 读一下 \<会话\> | `accounts` / `ledger` / `show` |

**兜底（只问不做）**：句子里**没有**「跨多多」时，绝不直接跑命令，最多先问一句「要不要用跨多多接续？」——用户答要，再走对应动作。触发兜底的情形包括：

- 只是习惯性地说「接着上次继续」「继续上次的项目」；
- 明显在问换号续做，例如「积分快用完了，换个号接着做」「怎么让另一个账号接上刚才的工作」「工作号和私人号怎么接力」；
- 英文里只说 "continue where we left off" / "pick up my last task" / "switch accounts and keep going" 而没带 Cross-More-More → 只问一句 "Would you like to resume with Cross-More-More?"。

**回复语言**：用用户当前对话的语言回复。英文对话时把脚本输出的中文标签转述为英文（如 结论→Conclusions、待决→Open questions、断点→Resume point），但**引用老会话的原文一律照录，不翻译、不缩写**。

不适用：查询实时信息、跨设备同步、修改或删除任何会话、**把旧账号的会话搬进新账号的侧边栏/项目列表**。用户问「能不能把老号会话弄到新号列表里」→ 明确回答不能：本技能不做界面搬运，只把该带的内容读出来交给当前会话。

## 硬边界（必须遵守）

1. **只读**：只以只读方式打开数据根下的 `workbuddy.db` 与 `projects/*/*.jsonl`；**绝不写回**任何会话数据文件。数据根自动识别：国内版 `~/.workbuddy`、国际版（WorkBuddy AI）`~/.workbuddy-ai`，两个都装时两边都读；`CMM_WORKBUDDY_HOME`（逗号分隔）可强制指定。
2. **唯一的写**：`note` 写数据目录 `state/projects/<项目名>.md`，`handoff --export` 写 `handoff/`，`init` 写 `accounts.json`。数据目录默认 `~/.workbuddy/cross-more-more`（国内版在就用它，只有国际版时落 `~/.workbuddy-ai/cross-more-more`），可用环境变量 `CMM_HOME` 改；账本本机共享，国内版账号与国际版账号之间也能接力。
3. **不联网、不启动本地服务、不读凭据**。输出里不许出现令牌/密码。
4. `resume` / `show` 的输出留在本机当前会话，**不要整段贴到外部**；要外发只用 `handoff --export` 的交接件。
5. **接续 ≠ 继续干活**：做动作 B 时**只呈现，然后停住**。不许联网、不许执行账本里的待决/待确认、不许替用户拍板、不许自行给「下一步 A/B/C」、不许写 `note`（除非用户明确要）。

## 命令入口

```
python "$HOME/.workbuddy/skills/cross-more-more-workbuddy/scripts/wbctx.py" <子命令> [参数]          # 国内版
python "$HOME/.workbuddy-ai/skills/cross-more-more-workbuddy/scripts/wbctx.py" <子命令> [参数]     # 国际版
```

哪个客户端里调用就写哪个路径（两个版本各装一份同一技能，账本共享）。Windows 下 `$HOME` 可写成 `%USERPROFILE%` 或直接展开后路径。首次使用先跑 `init`（只需一次，登记本机账号别名）。

| 命令 | 作用 | 典型用法 |
| --- | --- | --- |
| `init` | 首次初始化：登记本机账号别名表（只补缺，不改已登记） | `init` |
| `whoami` | 识别当前账号 | `whoami` ／ `whoami --self 1234` |
| `accounts` | 列出本机可见账号与统计 | `accounts` |
| `ledger` | 会话台账（不返回正文） | `ledger --account WorkBuddy1234 --limit 5` ／ `ledger --grep 关键词` |
| `show` | 取某条会话正文片段 | `show a1b2c3d4 --last 2` ／ `show <id> --rounds 1-50` ／ `show <id> --grep 关键词` ／ `show <id> --with-tool-output` |
| `projects` | 列出已标记的项目账本 | `projects` |
| `pending` | 扫某会话全轮次，找「还等用户确认/选择」的候选 | `pending <会话 ID 前缀>` |
| `handoff` | 可接续清单 + 接续提示词 + 导出交接件 | `handoff` ／ `handoff --export <会话>` |
| `resume` | 把上次的活接到当前会话（三段输出） | `resume` ／ `resume --project 跨多多` ／ `resume --back 1` |
| `note` | 把结论/待确认/待决/产出物追加到项目账本 | `note --project 跨多多 --conclusion "…" --pending "第48轮 ｜ …" --breakpoint "…"` ／ 多窗口并行时加 `--session <会话ID前缀>` |
| `--selftest` | 自检（只读；本机缺样本时自动跳过） | `wbctx.py --selftest` |

全部命令都支持 `--json`（返回结构化 JSON）。退出码：0 成功｜2 参数错（含「需选项目」）｜3 未找到｜4 数据不可解析｜5 越界｜6 写入失败。

## 标准动作

### A. 记住这个项目（老号收到含「跨多多」+ 记住/记一下 时）

**不是只跑一下 `note` 就完，要做 4 步**：

1. **扫待确认**：跑 `pending <当前会话 ID>`（不知道 ID 就先 `ledger --limit 1` 看；`note` 的 JSON 也会回给你会话 ID）。
   它扫**本会话全部轮次**，列出「还等用户确认/选择」的候选（启发式，带轮次 + 原句）。
   把候选清单贴给用户过一眼，问一句哪些仍待确认、哪些已决（已决的当场剔除）。
2. **写总结**：把项目到目前为止的阶段结论写下来（3–8 条 `--conclusion`，覆盖前面多轮讨论的概述）；有产出物路径的用 `--artifact`，没定的用 `--open`。
3. **写账本**：
   ```
   note --project <项目名> --conclusion "…" --conclusion "…" \
        --pending "第48轮 ｜ 「…」" --pending "第50轮 ｜ 「…」" \
        --open "…" --artifact "<路径>" --breakpoint "断点一句话"
   ```
   - 项目名：用户说了用用户的；没说用当前会话标题截短（≤12 字），**回显时告诉用户用了哪个名字，并说明可以改**。
   - `根会话`「会话」指针由脚本自动写，不用管。
   - **多窗口并行时**（可能同时开着几个窗口，自动判定可能记到别的窗口头上）：加 `--session <本窗口会话 ID 前缀>` 显式指定；拿不准自己是不是并行，加一次最稳。
4. **回执 + 告知可以交接**，例如：
   > 已登记：3 条结论、2 条待确认（第 48 轮 / 第 50 轮）、断点 1 条、产出物 0 个。
   > 待确认清单：…（逐条贴出来）
   > 可以了，去新号说 **「用跨多多继续这个项目」** 即可接续。

### B. 接续（含「跨多多」+ 继续/接续时）

1. 先跑 `resume`：
   - 只有 1 个已标记项目 → 直接接续；
   - **有多个项目 → `resume` 列出清单并以退出码 2 结束（`needs_selection`）**；**必须把清单原样给用户，让用户选一个**，再 `resume --project <选中的>`；
   - 一个项目都没有 → 退回「全机最近活跃会话」接续。
2. 拿到输出后 **只呈现，然后停住**：
   - ① 账本（断点 + 结论 + 待确认 + 待决 + 产出物）
   - ② 老号**最后一条回复原文**（不压缩、不改写、不续写）
   - ③ 当时还没定
   - 贴完就停，**等用户在新会话里发话**。
3. **禁止**：联网搜索、执行待决/待确认项、替用户拍板、给「下一步 A/B/C」、自发写 `note`。
4. 用户问的细节超出这次带出的轮次 → 用 `show <会话> --rounds A-B` 或 `show <会话> --grep <关键词>` 去翻（数据都在本机，只是没自动带出）；**翻到什么说什么，没翻到就说不知道，不许编**。
5. 用户明确说「开始做/继续做」之后才动手；干完按用户要求 `note` 记一笔。

### C. 交接 / 导出交接件

1. 跑 `handoff`，把「接续提示词」整段交给用户复制到新会话。
2. 需要带走完整上下文再跑 `handoff --export <会话 ID 前缀>`，告诉用户交接件路径。

### D. 查看项目

跑 `projects`，把清单给用户。

## 输出与预算

- `resume` 默认最多 40000 字符，`show` 默认取最后 6 轮、20000 字符；超出会从最早的轮次丢弃，并**显式标注本次显示第几~几轮 + 用 `show --rounds/--grep` 怎么翻**。
- 把 `resume` / `show` 的结果贴给用户时，**保留脚本给出的「本次显示第 X~Y 轮」标注和「怎么翻更多」的提示**，不要删掉，也不要凭印象补没读到的内容。
- 账本聚合：结论 / 待确认 / 待决 / 产出物**跨记录累积去重**（老记录不被新记录盖掉）；断点取最新一条；`resume` 正文默认读「根会话」（最初那条会话），不会越接越薄。
- **多账号接力**：账本在数据目录（本机共享，跨账号通用），A→B→C→A 任意顺序、任意棒数接续都成立；`resume` ① 会列出**接力链**（第几棒｜日期｜账号｜会话 id），② 先给**上一棒收尾回复**、再给**根会话原文**。要看链上任何一棒细节：`show <该棒会话 id> --rounds A-B`。
- **工具产出**：`show <会话> --with-tool-output` 可带出工具返回原文（搜索结果、命令输出等）；只加 `--with-tools` 只看工具名。
- `resume` / `show` 默认**不脱敏**（内容只留在本机上下文）；要脱敏加 `--redact`。
- `handoff --export` 默认**脱敏**（交接件可能被带走）；要原样加 `--no-redact`。

## 故障排查

- `accounts` 输出里账号后面带 `（国内版）`／`（国际版）`，就是该账号所在的数据根；切换或新装国际版后补跑一次 `init` 即可登记新账号。
- 首次使用、或输出里账号全显示 `[归属未知]` → 先跑 `init`（只登记本机已有的账号，不改别的；切换账号**不用重装技能**，账本是本机共享的，新账号没登记过时补跑一次 `init` 即可）。
- 任何输出看起来可疑（轮数为 0 等）→ 先跑 `--selftest`。
- `--selftest` 有 FAIL：多半是会话数据格式随宿主版本变了，**先如实告诉用户，不要硬猜**；用 `ledger` 仍可列出会话元信息。
- 找不到会话：`ledger --grep <关键词>` 找会话 ID 前缀，再 `show <前缀>`。
- 账号识别不准：用 `--self <别名尾号>` 显式指定，如 `whoami --self 1234`。

## 参考资料

需要细节时再读这些文件（按需读取，不必预先加载）：

| 文件 | 什么时候读 |
| --- | --- |
| `references/commands.md` | 要查某个命令的完整参数、退出码或 `--json` 用法时 |
| `references/privacy.md` | 用户问「读了什么、写了什么、会不会上传、脱敏覆盖什么」时 |
| `references/boundaries.md` | 用户问适用平台、已知限制、接续语义或故障处理时 |
