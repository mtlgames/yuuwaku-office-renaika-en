# Yuuwaku Office Renaika English translation

Unofficial English fan translation of **Yuuwaku Office Renaika** (PlayStation, Takara, 1998): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story | Translated and reviewed (9,401 text boxes); checked in PCSX-Redux (scenes past the first month by warp, not real hardware). Nao Agano's route stays in Japanese: she is a high school student in a romance with an adult |
| Menus, system messages, name entry | Translated |
| Graphics with text | Redrawn in English; the title logo stays Japanese (no official English title) |
| Opening movie, credits | Name cards and credits in English |

Known issues: see [Issues](../../issues).

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/yuuwaku-office-renaika-en
cd yuuwaku-office-renaika-en
# copy your dump to: rom/Yuuwaku Office Renaika (Japan).bin
#   (SLPS-01460, 610743840 bytes, CRC32 2c424e39, SHA-1 ccdfef61683e3d2cb395d1d6a32f046b49a18a1e; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/yuuwaku-office-renaika_en.cue + .bin
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Takara's and is included only so
the translation can be checked against it. Yuuwaku Office Renaika is (c) Takara; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
