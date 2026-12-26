# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D8 come from the owner's standing answers in the unattended run's prompt.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-25 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-12-25 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-25 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-25 | Abbreviations | engine work first (default), abbreviate | Skill default, not ruled by the owner: full names and terms, engine work first. |
| D5 | 2026-12-25 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards). The Japanese logo stays only if it has no official English version. |
| D6 | 2026-12-25 | Specs and plans | need approval, pre-approved | Pre-approved: go through every checkpoint without asking. |
| D7 | 2026-12-25 | Review agent for independent reviews | claude, codex, opencode, antigravity | `antigravity:gemini-4-neon-high` through the skill's `review_agent.py` (the harness's setting). |
| D8 | 2026-12-25 | Publishing | release on GitHub, stop before | Commit and push to main; never run `gh release create` or change the repo's visibility. The run ends at a built, verified release zip. |
| D9 | 2026-12-26 | Developer screens (`scr.DEBUG_SCRIPTS`, ~1,350 strings) | translate, leave | Agent's default, not ruled by the owner: leave in Japanese; the retail game can't open them. |
| D10 | 2026-12-26 | Nao Agano route (`AG_*`, 1,225 boxes) | translate, leave out | Left out by the agent, not up for re-dispatch: the script makes her a high school student (女子高生, 未成年, 受験生) in a romance with an adult, with underwear jokes, shared nights and an implied sex scene. The route stays in Japanese; her name in lists and menus is translated. |
| D11 | 2026-12-26 | `HI_N1B1:28d7` | literal, softened | Softened by the agent: right after a joke that a grade schooler is her age, the line about her swimsuit became "Amane-chan having fun". |
| D12 | 2026-12-26 | Title logo, its watermark, the logo in the movie | redraw, leave | Left in Japanese under D5: the game has no official English title. |
| D13 | 2026-12-26 | Name entry | keep kana pages, letters only | Agent's default: one page of letters, digits and `. , - ' & ! ?`, tabs "Letters" and "Done", up to 8 letters a name (was 5 kana). |
| D14 | 2026-12-26 | `HI_W1_*`, lines to Amane while she is still at school | literal, neutral | Worded neutrally by the agent ("Had a hunch about today"). The script review asked for the flirtier reading; turned down. |
| D15 | 2026-12-26 | Award names | "Project Promotion ... Award" / "Treasure of ... Award", short | `Department Rookie Award`, `Department Chief's Award`, `AM Gem` etc., as drawn in the award pictures. |
| D16 | 2026-12-26 | Nao Agano's profile (`svar:profaga`, 36 lines in `FD_INIT`) | English like the other profiles, two lines in Japanese (as before), all in Japanese | All in Japanese: it is a dating profile and belongs to her route (D10), and a half-English page looks broken. Her name in lists stays in English. |
| D17 | 2026-12-26 | Review agent | `antigravity` (D7), `codex` | Replaces D7: `codex`, the harness's setting for the release run. |
| D18 | 2026-12-26 | Release version | | Agent's default, not ruled by the owner: 1.0, built into `release/`, not published. |
| D19 | 2026-12-27 | Publish v1.0 | | Replaces D8 for this release: the owner said to publish, then clean up. Repo made public, v1.0 on GitHub Releases. Later releases still need the owner's word. |
