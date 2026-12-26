"""check.py: the repo's one-command check: tests, text lint, line widths, graphics tools. The pre-commit hook runs this."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ["-m pytest -q tests", "tools/batches.py lint", "tools/widths.py", "tools/gfx.py --selftest", "tools/tim.py --selftest",
          "tools/icons.py draw"]
if "--story" in sys.argv:  # phase 6: every chapter has a story-pass verdict (work/ only, so not in the pre-commit run)
    CHECKS.append("tools/sk.py qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts")
if "--disc" in sys.argv:  # phase 7: build, nothing written outside the patch's own ranges, polish list ticked
    subprocess.run([sys.executable, "-X", "utf8", "tools/build.py"], cwd=ROOT, check=True, stdin=subprocess.DEVNULL)
    CHECKS.append("tools/romcheck.py")
    polish = (ROOT / "docs/polish.md").read_text(encoding="utf-8")
    if open_findings := sum(line.startswith("- [ ]") for line in polish.splitlines()):
        sys.exit(f"docs/polish.md: {open_findings} findings not ticked")
if "--qa" in sys.argv:  # phase 8: the build boots, every tour sheet has a verdict, every string was on screen
    CHECKS += ["tools/sk.py emu.py build/yuuwaku-office-renaika_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke"
               " --script tools/debug/uploads.lua --debugger",
               "tools/sk.py qa_gate.py check work/qa/manifest.tsv work/qa/verdicts --polish docs/polish.md",
               "tools/sk.py textcover.py work/qa/cover build/strings.tsv --waive docs/text_unshown.tsv"]
# stdin=DEVNULL: the harness runs this with no valid stdin handle, which Popen cannot inherit (WinError 6)
running = [(c, subprocess.Popen([sys.executable, "-X", "utf8", *c.split()], cwd=ROOT, text=True, encoding="utf-8",
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)) for c in CHECKS]
bad = 0
for command, process in running:
    out = process.communicate()[0].strip()
    bad += process.returncode != 0
    print(f"{'ok  ' if process.returncode == 0 else 'FAIL'} {command}: {out if process.returncode else out[-200:]}")
sys.exit(bad != 0)
