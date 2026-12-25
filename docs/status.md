# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check (not started). Last build: full English script, pictures, labels, movie cards (2026-12-26, sha1 `76ecbace7463aa44df6896e699f754b5be827581`), cold-boot smoke passes.
- **Done:** Step 0; phase 1 recon (`docs/re/`); phase 2 debug tool (`docs/re/debug.md`); phase 3 identity build; phase 4 extract; phase 5 VWF engine and measured boxes. Phase 6: 9,439 text boxes in `script/pages/` (all but Nao Agano's route, D10), script review and 16-chapter story pass with every Critical/Important finding fixed or ruled (D10, D11, D14, D15), every survey row in `docs/re/graphics.md` redrawn or ruled Japanese, English name entry, build imports everything.
- **Next:** phase 7. `docs/polish.md`: ~380 Minor findings to apply or turn down (`tools/batches.py fix FILE --since none`; ASCII only, so no `—`). `romdiff`-style check that the build writes nothing outside the intended files and ranges. Set the phase 7 check in `docs/status.json`.
- **After any text change:** `tools/batches.py chapters`, then `tools/sk.py qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob "*.txt"`. A changed chapter needs a new verdict in `work/qa/story/verdicts/` (new file, new note); `tools/check.py --story` checks it. `work/` is not in git, so a fresh clone has no verdicts.
- **For phase 8:** see in game: SCHOOL with a class picked and KYUUYO with real sums (`[local_a]`, `[local_b]` stay blank when warped to), PROFILE and WORKS pictures, credits, New Year cards, save and load with a used memory card, English name with 8 letters in tight boxes.
- **Open bugs:** none. `YM_B1D1` and `INPNAME2` hang when warped to directly (excluded from the scene list; `YM_B1D1` not checked in normal play).
- **Debug tool gaps:** scenes run on new-game variables (one branch); no save editor, so no `--sav-cases`; `view.py` covers the message box only and needs the original `HO_OP_1` on the disc.
- **Not verified:** keyboard input in the PCSX-Redux window (unattended run; scripted input works). Dump hash not compared with Redump. Real hardware. Heap headroom measured in 3 scenes only.
- **Waiting on the user:** nothing blocking. For information: Nao Agano's route stays in Japanese (D10), and the title logo stays Japanese (D12).
