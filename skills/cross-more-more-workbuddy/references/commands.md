# 命令手册（wbctx.py）

所有命令都是**只读**的，只有 `note` / `handoff --export` / `init` 会在数据目录里写入文件。

## 调用方式

```
python "$HOME/.workbuddy/skills/cross-more-more-workbuddy/scripts/wbctx.py" <子命令> [参数]          # 国内版
python "$HOME/.workbuddy-ai/skills/cross-more-more-workbuddy/scripts/wbctx.py" <子命令> [参数]     # 国际版（WorkBuddy AI）
```

- Windows 下 `$HOME` 展开为 `%USERPROFILE%`，或直接用完整路径。
- 数据根自动识别：国内版 `~/.workbuddy`、国际版（WorkBuddy AI）`~/.workbuddy-ai`；两个都装时两边都读，输出里账号后标注 `（国内版）`／`（国际版）`。可用 `CMM_WORKBUDDY_HOME`（逗号分隔路径）强制指定。
- 仅依赖 Python 标准库，不需要安装任何第三方包。
- 每个子命令都支持 `--json`，输出结构化结果，便于脚本或 WorkBuddy 继续处理。
- 每个子命令都可以加 `--help` 查看完整参数与默认值。

## 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 成功 |
| 2 | 参数错误；或 `resume` 遇到多个项目需要用户选择（JSON 里 `needs_selection: true`） |
| 3 | 未找到（会话、项目、文件） |
| 4 | 数据不可解析（宿主版本变化导致格式不符） |
| 5 | 路径越界（写入目标不在数据目录内） |
| 6 | 写入失败 |

## 数据目录

| 内容 | 默认位置 |
| --- | --- |
| 数据根目录 | `~/.workbuddy/cross-more-more/`（国内版存在时优先；只有国际版时为 `~/.workbuddy-ai/cross-more-more/`；可用环境变量 `CMM_HOME` 改写） |
| 账号别名表 | `<数据目录>/accounts.json` |
| 项目账本 | `<数据目录>/state/projects/<项目名>.md` |
| 交接件 | `<数据目录>/handoff/` |

## 子命令

### init — 首次初始化

扫描本机会话，登记账号别名（形如 `WorkBuddy1234`，仅由前缀 + 4 位尾号组成）。只补缺，不改已登记。

```
wbctx.py init            # 已登记过的账号不动
wbctx.py init --json
```

### whoami — 识别当前账号

```
wbctx.py whoami
wbctx.py whoami --self 1234        # 用别名尾号 / uuid / uuid 前缀覆盖识别
```

### accounts — 本机可见账号与统计

列出版本机可见的账号别名、会话数、正文总量。不返回正文。

```
wbctx.py accounts
```

### ledger — 会话台账

只看会话元信息（标题、时间、轮数、大小），不返回正文。

| 参数 | 说明 |
| --- | --- |
| `--account` | 只看某账号（别名 / uuid / uuid 前缀） |
| `--since` / `--until` | 时间范围 `YYYY-MM-DD` |
| `--grep` | 匹配标题与首条提问 |
| `--limit` | 条数，默认 20 |
| `--fast` | 不读正文，不计轮数 |
| `--include-empty` | 含没有正文文件的会话 |
| `--include-deleted` | 含已删除会话 |

```
wbctx.py ledger --limit 10
wbctx.py ledger --grep 教程 --account WorkBuddy1234
```

### show — 读某条会话的原文片段

参数 `session` 可以是会话 ID 前缀（≥6 位）或会话标题。

| 参数 | 说明 |
| --- | --- |
| `--last N` | 取最后 N 轮（默认 6） |
| `--rounds A-B` | 取第 A~B 轮（从 1 起） |
| `--grep 关键词` | 在正文里搜关键词 |
| `--ctx N` | grep 命中行的上下文长度，默认 200 |
| `--role user\|assistant\|both` | 只看用户 / 助手 / 两者，默认 both |
| `--with-tools` | 附带工具调用名称 |
| `--with-tool-output` | 附带工具返回原文（搜索/命令输出），单条超长会截断 |
| `--with-summary` | 附带历史压缩摘要 |
| `--max-chars N` | 字符上限，默认 20000 |
| `--redact` | 输出前替换令牌样式串（默认不脱敏，内容只留在本机上下文） |

```
wbctx.py show a1b2c3d4 --last 2
wbctx.py show a1b2c3d4 --rounds 1-50
wbctx.py show a1b2c3d4 --grep 安装
wbctx.py show a1b2c3d4 --last 1 --with-tool-output
```

### projects — 已标记的项目

列出数据目录下所有项目账本：最后更新时间、记录条数、未决项数、最新断点。

```
wbctx.py projects
wbctx.py projects --json
```

### pending — 扫描「还等用户确认」的候选

扫描指定会话的**全部轮次**，从助手回复里启发式找出收尾是问句、带选项列表、或含「要不要 / 是否 / 你选 / 待确认 / 如需」之类字样的位置，输出轮次 + 原句。

> 这是启发式候选，不是判定。可能有漏报和误报，需要人工过一眼。

| 参数 | 说明 |
| --- | --- |
| `--max N` | 最多返回条数，默认 50 |

```
wbctx.py pending a1b2c3d4
```

### handoff — 可接续清单 + 接续提示词 + 交接件

不带 `--export`：列出可接续的会话清单，并给出一段可复制到新会话的接续提示词。

带 `--export <会话>`：把指定会话导出为一份自包含的交接件文件，写到 `<数据目录>/handoff/`，**默认脱敏**（`--no-redact` 可关闭）。

| 参数 | 说明 |
| --- | --- |
| `--account` | 只看某账号 |
| `--limit N` | 清单条数，默认 12 |
| `--since YYYY-MM-DD` | 只看该日期之后 |
| `--export SESSION` | 导出指定会话为交接件 |
| `--project 名称` | 交接件里的项目名（默认取会话标题） |
| `--out 文件名` | 交接件文件名（不含路径） |
| `--max-chars N` | 交接件正文字符上限，默认 20000 |
| `--no-redact` | 导出件关闭脱敏 |

```
wbctx.py handoff
wbctx.py handoff --export a1b2c3d4 --project 示例项目
```

### resume — 把上次的活接到当前会话

三段输出：

1. **状态行**：账本里聚合出的断点、结论、待确认、待决、产出物、接力链；
2. **正文**：上一棒停下的最后一条回复 + 根会话原文（预算内最近轮次）；
3. **当时还没定**：上一轮收尾处的未决提问。

| 参数 | 说明 |
| --- | --- |
| `--project 名称` | 指定项目账本；同时取账本指向的根会话作为正文来源 |
| `--back N` | 没有项目账本时，回溯到更早的第 N 个会话（0 为最近） |
| `--rounds A-B` | 只取第 A~B 轮 |
| `--account` | 只在某账号的会话里选 |
| `--max-chars N` | 正文字符上限，默认 40000 |
| `--redact` | 输出前脱敏（默认不脱敏） |

**项目选择规则**（不带 `--project` 时）：

| 已标记项目数 | 行为 |
| --- | --- |
| 0 | 取全机最近活跃的会话 |
| 1 | 自动选中该项目 |
| ≥2 | 列出清单并以退出码 2 结束；由用户选定后再用 `--project` 指定 |

```
wbctx.py resume
wbctx.py resume --project 示例项目
wbctx.py resume --back 1
```

### note — 追加一条项目账本记录

只追加，不改写旧记录。每条记录由脚本自动写入时间、`会话`（本棒）与 `根会话`（首棒，跨记录保持不变）。

| 参数 | 说明 |
| --- | --- |
| `--project 名称` | 必填。决定账本文件名 |
| `--conclusion "…"` | 一条已确认结论（可重复） |
| `--pending "第48轮 ｜ 「…」"` | 一条待确认候选（可重复） |
| `--open "…"` | 一条待决事项（可重复） |
| `--artifact "…"` | 一个产出物路径（可重复） |
| `--next "…"` | 一条下一步（可重复） |
| `--breakpoint "…"` | 断点标记（本次干到哪） |
| `--session ID前缀\|标题` | 显式指定本棒会话；不传则自动取最近写入的会话 |

至少给出一条内容，否则退出码 2。

```
wbctx.py note --project 示例项目 \
  --conclusion "结论一" --conclusion "结论二" \
  --pending "第48轮 ｜ 「要不要先装一下？」" \
  --open "待定事项" --breakpoint "已做到第二步"
```

### --selftest — 自检

只读断言自检：能否读取会话表、账号别名表格式、正文可解析、脱敏规则、账本聚合、接力链去重、待确认扫描。

本机缺样本（无正文文件、未初始化账号表）时对应项显示 SKIP，不算失败。

```
wbctx.py --selftest
```
