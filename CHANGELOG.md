# 更新日志

## 1.1.3 — 2027-01-01

- 说明国内版与 WorkBuddy AI（国际版）各自的安装方式：国际版技能市场不检索 SkillHub，需在对话里让 WorkBuddy 去 SkillHub 搜索并装到 `~/.workbuddy-ai/skills/`，或手动放目录 / Upload Skill。
- 提示 SkillHub 搜索只认名字前缀（只写「跨多多」或 `cross-more-more`，不加别的词），并提醒国际版只读取 `~/.workbuddy-ai/skills/`。
- 新增 FAQ Q10（国际版搜不到怎么办）。

## 1.1.2 — 2027-01-01

- 概述与 SKILL.md 明确列出「一个 Skill 覆盖所有 WorkBuddy 组合」：① 国内版·中文对话 ② 国内版·英文对话 ③ 国际版·英文对话 ④ 国际版·中文对话 ⑤ 国内版 ↔ 国际版互相接力，并说明混合场景同样成立。
- 描述补充「国内版、国际版中英文对话都能用，两版之间也能互相接续」。

## 1.1.1 — 2027-01-01

- 修正 `accounts` 输出里一条指向不存在文档的提示（改为 `references/privacy.md`）。

## 1.1.0 — 2027-01-01

- 一个 Skill 同时适配国内版 WorkBuddy 与 WorkBuddy AI（国际版）：自动识别 `~/.workbuddy` 与 `~/.workbuddy-ai` 两个数据根，两个版本都装时同时读取，输出里账号标注「国内版 / 国际版」。
- 两个版本共用一本账本，国内版账号与国际版账号之间也能接力；账本默认落在 `~/.workbuddy/cross-more-more`，只有国际版时落在 `~/.workbuddy-ai/cross-more-more`。
- 英文触发与双语回复：句子里含 Cross-More-More 加 remember / continue / projects / hand off 同样触发；没带关键词只说 "continue where we left off" 时只问一句要不要用 Cross-More-More。回复跟随用户语言，引用老会话原文照录不翻译。
- 中英双语概述与描述，新增英文标签与 `summary_en` / `description_en`。

## 1.0.3 — 2027-01-01

- 「描述」统一为一句话定位（与 SkillHub 页面一致）。
- 概述（README）新增两张示意图：一次交接（A → B）与接力链（A → B → C → 再回 A），并调整第四节标题为「使用流程」。

## 1.0.2 — 2027-01-01

- SKILL.md 顶部补充定位与适用场景：一句话 / 适合谁 / 什么时候需要它 / 它是什么。
- 补全行为约定：不搬运会话列表、不跨设备；兜底问法扩展；接续结果保留轮次标注；切账号免重装。
- 新增标签「换号续做」「积分告急」。

## 1.0.1 — 2027-01-01

- 补充 README 中的行为约定到 SKILL.md（市场检索以 SKILL.md 为准）。

## 1.0.0 — 2026-12-31

- 首次发布。
- 10 个子命令：`whoami` / `accounts` / `ledger` / `show` / `projects` / `pending` / `handoff` / `resume` / `note` / `init`。
- 项目账本、根会话机制、接力链、待确认扫描；只读本机、不外发。
