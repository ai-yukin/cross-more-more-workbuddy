<p align="center">
  <img src="assets/banner-kuaduoduo.png" alt="跨多多 · 为 WorkBuddy 量身定制的跨账号会话接续 Skill" width="100%">
</p>

# Cross-More-More · Account-Bridging Session Handoff Skill for WorkBuddy

[简体中文](./README.md) · [English](./README.en.md)

> **Cross-More-More（跨多多）** — an account-bridging session handoff Skill built specifically for **WorkBuddy**.

**In one sentence**: On the same computer running WorkBuddy, start a task in account A, switch to account B, open a new window, and carry on with the work account A left unfinished.

**Who it's for**: People who own more than one WorkBuddy account and use WorkBuddy on the same computer. **Works with both WorkBuddy desktop (China) and WorkBuddy AI (international), in Chinese or English conversations.**

**One Skill covers every WorkBuddy combination** — all five setups below work:

| Setup | Old account (A) → new account (B) | Handoff |
| --- | --- | --- |
| ① WorkBuddy desktop · Chinese | desktop A → desktop B, all in Chinese | ✅ |
| ② WorkBuddy desktop · English | desktop A → desktop B, all in English | ✅ |
| ③ WorkBuddy AI · English | WorkBuddy AI A → WorkBuddy AI B, all in English | ✅ |
| ④ WorkBuddy AI · Chinese | WorkBuddy AI A → WorkBuddy AI B, all in Chinese | ✅ |
| ⑤ Desktop ↔ WorkBuddy AI | desktop A ↔ WorkBuddy AI B, either direction, Chinese or English | ✅ |

Mixing is fine too: account A in Chinese and account B in English, or account A on the desktop edition and account B on WorkBuddy AI — it hands over all the same. Edition and interface language only decide whether you phrase the trigger in Chinese or English; they do not change whether a handoff works. If you use both editions, install the same Skill once in each (see "4. How to use").

---

## 1. When you'll need it

**Case ① Account A is running out of credits, account B still has plenty**

You've taken a task halfway in account A and its credits are nearly gone. On the same computer, switch to account B (which still has credits), open a new window and say “continue the last project with Cross-More-More” — account A's progress comes over as it was, and you finish the job.

**Case ② Several people, several accounts, one shared project**

A few people sharing one computer, each with their own WorkBuddy account. This time person A's account moves things forward, next time person B's account takes over, then person C's — each spending their own credits, no conflict. Before each handover, say “remember this project with Cross-More-More” in the old account, and whoever picks it up can reconnect.

**Case ③ Work account and personal account, split of labour**

Chat a proposal halfway through on your work account during the day, pick it up on your personal account in the evening; or do the research on one account and the build on another. No retelling the background, no copying and pasting chat logs.

---

## 2. What it is

Cross-More-More does one thing, and only in WorkBuddy: it reads what you worked on in **another account** and hands it to the **current account's** conversation as it was — so the current session knows where things stopped, what is still undecided, and what the last reply said — then it stops and waits for you.

| Feature | Meaning |
| --- | --- |
| **Picks up where you left off** | Switch accounts, say one sentence, and the new account gets “where it stopped, what's still undecided, what the last reply said” |
| **Read-only** | Never modifies or writes back any account's session records; it only reads your own content out and hands it to the current conversation |
| **Nothing sent out** | No network requests, no uploads; only an export you explicitly ask for can leave the current session, and it is redacted by default |

---

## 3. What you get

### 1) Four actions, one phrase each

As long as the sentence contains “Cross-More-More” plus an intent, the wording is up to you:

| You say | What it does |
| --- | --- |
| “remember this project with Cross-More-More” | **Wrap up on the old account**: scan every round of this conversation for items “still waiting for your confirmation” → write a stage summary → record it in the project ledger → tell you “done, go continue in the new account” |
| “continue the last project with Cross-More-More” | **Pick up on the new account**: if several projects were marked, ask you to pick one → show the three parts only → **stop** and wait for you |
| “what projects does Cross-More-More have” | List marked projects: last updated, number of records, undecided items, latest stopping point |
| “hand off with Cross-More-More” | A resumable list + resume prompts + a portable handoff file (redacted by default) |

> If you only say “continue where we left off” without mentioning “Cross-More-More”, it will not act on its own; it only asks “Would you like to resume with Cross-More-More?” — so ordinary small talk never triggers it by accident.

### 2) The three parts you see when resuming

```
## ① Where we stopped
- Stopped at: settle the export format first, then batch export
- Relay chain: Leg 1 12-18 WorkBuddy1234 a1b2c3d4 (root) → Leg 2 12-19 WorkBuddy5678 b2c3d4e5 (current)
- Conclusion: the weekly-report template fixes 3 fields (done this week / plan for next week / risks)
- Conclusion: export as Markdown first, Word in the next phase
- Awaiting your confirmation: round 12 | "should we also export to Word while we're at it?"
- Undecided: whether the risk field needs red/amber/green colouring

## ② The previous session (full content)
### The last relay stopped here (the old account's final reply, verbatim — not compressed, not rewritten)
...
### Root session, verbatim
## Round 1 | User | 2026-12-18 10:02:11
...

## ③ Still undecided back then
- Round 12: the assistant stopped at "should we also export to Word while we're at it?" — that was never settled.
```

### 3) A relay race across accounts

The ledger doesn't belong to any one account; it is **shared on this computer**. So A → B → C → back to A works in any order, any number of legs; every resume starts by listing the whole **relay chain**: which leg, which day, which account, which session.

**One handover (A → B)**

```
Account A (old)                                  Account B (new)
"remember this project with Cross-More-More"    "continue the last project with Cross-More-More"
        │                                                │
        ├ scans every round for items awaiting you      ├ lists marked projects (several → you pick one)
        ├ writes wrap-up / stopping point / outputs     └ shows the three parts only → stops, waits for you
        └ appends a leg ──▶ shared local ledger ──▶ read out and handed to B
```

**Relay chain (A → B → C → back to A — any order, any number of legs)**

```
    Leg 1              Leg 2              Leg 3              Leg 4
   Account A          Account B          Account C          Account A
   remember  ──────▶ continue+remember ─▶ continue+remember ─▶ continue+remember
     │                  │                  │                  │
     └──────────────────┴──────────────────┴──────────────────┘
              Every leg only "appends a section" to the same ledger; nothing overwrites earlier legs
              So leg 4 (account A) still sees leg 1 (itself)
              Any order works: A→C→B→A, A→B→A, A→B→C→D… all connect
```

### 4) The data is all on this computer — you can dig deeper

One resume has a budget (tens of thousands of characters by default). Very long sessions bring the most recent rounds first, and **tell you explicitly which rounds are shown**. Earlier rounds never disappear — you can ask it to:

- Go by round: `show <session> --rounds 1-50`
- Go by keyword: `show <session> --grep <keyword>`
- Include tool outputs verbatim: `show <session> --with-tool-output`

### 5) Full command list (advanced)

All commands are called by WorkBuddy for you; you can also run them in a terminal, all support `--json`:

| Command | What it does |
| --- | --- |
| `init` | First-time setup: register the accounts on this computer |
| `whoami` | Identify the current account |
| `accounts` | Accounts visible on this computer and their stats |
| `ledger` | Session ledger (metadata only, no message content) |
| `show` | Read a slice of a session's original text (`--rounds` / `--grep` / `--with-tool-output`) |
| `projects` | List marked projects |
| `pending` | Scan every round of a session for items “still waiting for your confirmation” |
| `handoff` | Resumable list + resume prompts + export a handoff file |
| `resume` | The three-part resume |
| `note` | Append conclusions / confirmations / undecided items / outputs to the project ledger |
| `--selftest` | Read-only self-test |

---

## 4. Usage

1. **Install WorkBuddy desktop** (either the China edition or WorkBuddy AI international — this Skill is built for WorkBuddy).
2. **Install this Skill** (pick your edition; install once in each if you use both):
   - **WorkBuddy desktop (China)**: send in the chat window:
     ```
     从 SkillHub 下载安装「跨多多-跨账号会话接续-WorkBuddy电脑版专用©Yukin」
     ```
     (Or click “Download Zip” on this page, or copy the install prompt.)
   - **WorkBuddy AI (international)**: the Skills page has no SkillHub tab, and its marketplace search does not search SkillHub — install it either way below:
     - In a chat, send `用 SkillHub 搜「跨多多」，装到 ~/.workbuddy-ai/skills/` — or in English: `Search SkillHub for "cross-more-more" and install it into ~/.workbuddy-ai/skills/`
     - Or install manually: put the skill folder at `~/.workbuddy-ai/skills/cross-more-more-workbuddy/`, or upload the zip via “Upload Skill” on the Skills page.
   - Notes: search only “跨多多” (or `cross-more-more`) with **no extra words** — SkillHub matches by name prefix, and extra words return nothing. WorkBuddy AI only reads `~/.workbuddy-ai/skills/`, so when asking WorkBuddy to install it, keep “~/.workbuddy-ai/skills/” in your request; a copy placed in `~/.workbuddy/skills/` (the desktop edition's folder) will not be seen.
3. **Install once, use with every WorkBuddy account on this computer**: one install of Cross-More-More covers any number of WorkBuddy accounts on the same computer, however you switch between them. If the other edition is also installed on the same computer, install the same Skill there too (step 2) — both editions share one ledger, so a China-edition account and an international account can hand work over to each other.
4. **Old account**: in the conversation you're about to hand over, say **“用跨多多记住这个项目”** (“remember this project with Cross-More-More”). WorkBuddy scans for anything still waiting for your confirmation, writes a stage summary, records it in the project ledger, and tells you it's ready.
5. **Switch account**: on the same computer, switch to another account, open a new chat, and say **“用跨多多继续上次的项目”** (“continue the last project with Cross-More-More”).
6. **Pick a project**: if more than one project was marked, it lists them for you to choose; with a single project it resumes directly.
7. **Watch it connect, then speak**: after resuming, WorkBuddy lays out “① Where we stopped, ② The previous session, ③ Still undecided” in order, then stops and waits. Read it, then tell it what to do next (e.g. “carry on with the export”). When you're done, go back to step 4 and say “remember this project with Cross-More-More” again, so the next handover still works.

---

## 5. FAQ

**Q1: I said “Cross-More-More” in the chat and nothing happened?**
Make sure the sentence has “Cross-More-More” plus an intent word (remember / continue / list projects / hand off), or use a more direct phrasing, e.g. “用跨多多继续上次的项目” (“continue the last project with Cross-More-More”).

**Q2: I only said “continue where we left off” — why does it ask first?**
On purpose: everyday phrases like that are too common, and triggering automatically would cause false positives. It only asks “Would you like to resume with Cross-More-More?” and runs after you say yes.

**Q3: After switching accounts, will the old account's conversations show up in the sidebar?**
No. This Skill does not move UI entries and will not push old sessions into the new account's list. It only reads what should be carried over from the old account and hands it to the current conversation.

**Q4: Will it send my conversations anywhere?**
No. The whole process makes no network requests and uploads nothing; the only thing that can leave the current session is a handoff file you actively export (redacted by default).

**Q5: Several projects were marked — how do I know which one to resume?**
`resume` lists them first: project name, last updated, number of records, undecided items, latest stopping point. You pick one, and it resumes with `--project`.

**Q6: Why does a resume start in the middle? Where did the early rounds go?**
One resume carries a character budget (40,000 characters by default). Very long sessions bring the most recent rounds first and label “showing rounds X–Y”. Earlier rounds are all still on this computer — just say “show rounds 1 to 50” or “search for a keyword”.

**Q7: Can I resume on a different computer, or under a different OS user?**
No. Cross-More-More is a same-computer, same-OS-user capability: it does not cross devices or OS users.

**Q8: I worked on another account for a few days, then switched back — can I still resume?**
Yes. The relay chain records each leg's account and date per project; the original account reconnects just the same, and every resume begins with the full relay chain.

**Q9: Does it work with WorkBuddy AI (international) or in English?**
Yes. One Skill covers both WorkBuddy desktop (China) and WorkBuddy AI (international). In English, say `remember this project with Cross-More-More`, `continue the last project with Cross-More-More`, or `what projects do I have with Cross-More-More`; if you only say `continue where we left off` without the keyword, it first asks whether to use Cross-More-More. The two editions also hand over to each other: a project remembered on a desktop-edition account resumes on a WorkBuddy AI account, and vice versa, in Chinese or English. For how to install on WorkBuddy AI, see Q10.

**Q10: I can't find Cross-More-More in WorkBuddy AI's marketplace search?**
WorkBuddy AI's marketplace does not search SkillHub, so it won't show up there — that doesn't mean it isn't published. Install it the WorkBuddy AI way in “4. Usage”: send `Search SkillHub for "cross-more-more" and install it into ~/.workbuddy-ai/skills/` in a chat, or put the skill folder at `~/.workbuddy-ai/skills/cross-more-more-workbuddy/`. On SkillHub, search only “跨多多” or `cross-more-more` — extra words return nothing. Once installed it works just like on the desktop edition, and the two editions hand over to each other.

---

Questions or feedback: yukin12@agent.qq.com
