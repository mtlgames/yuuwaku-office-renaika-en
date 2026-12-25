"""Run the review agent over translation batches or story chapters, a few at a time.

    python -X utf8 tools/review.py pairs bNNN+bNNN ..   -> work/review/<first>-<last>.md   (docs/reviewer-brief.md)
    python -X utf8 tools/review.py story NN ..          -> work/qa/story/reviews/<chapter>.md (docs/story-reviewer-brief.md)

Finished reports are skipped, so a repeat run only fills the gaps. SPEC and JOBS from the environment (REVIEW_AGENT, JOBS).
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from check_rom import ROOT
from skill import SKILL

SPEC = os.environ.get("REVIEW_AGENT", "antigravity:gemini-4-neon-high")
JOBS = int(os.environ.get("JOBS", "5"))
CHAPTERS = ROOT / "work/qa/story/chapters"
DOCS = ("docs/style-reference.md", "docs/synopsis.md", "glossary.md")
SCOPE = """Notes for this project: variables such as [name], [nickname] and [mochi] are filled in by the game; [n] is a line
break; ` / ` in the Japanese marks the original's line ends. The hero has no speaker name. Lines of one scene can be
alternatives after a choice, so neighbours need not answer each other. Nao Agano's route and her profile (svar:profaga)
are left in Japanese on purpose, and lines about Amane at school or in her swimsuit (HI_N1B1:28d7) are neutral on purpose.
Report real problems only; a line you merely would have put differently is not an issue. Answer with the report itself;
everything you need stands in this file."""


def review(job):
    out, brief, text = job
    if out.exists() and "Assessment" in out.read_text(encoding="utf-8"):
        return f"{out.name}: kept"
    out.parent.mkdir(parents=True, exist_ok=True)
    parts = [(ROOT / brief).read_text(encoding="utf-8"), SCOPE]
    parts += [f"\n\n===== {name} =====\n" + (ROOT / name).read_text(encoding="utf-8") for name in DOCS]
    prompt = "\n".join(parts) + "\n\n===== THE LINES TO REVIEW =====\n" + text
    run = subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/review_agent.py", SPEC, "--out", str(out)],
                         input=prompt.encode("utf-8"), capture_output=True)
    return f"{out.name}: exit {run.returncode} {run.stderr.decode('utf-8', 'replace')[-300:].strip()}"


def pairs(group):
    names = group.split("+")
    path = ROOT / f"work/review/{names[0]}-{names[-1]}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "pairs", *names, "--out", str(path)],
                   check=True, capture_output=True)
    return path.with_suffix(".md"), "docs/reviewer-brief.md", path.read_text(encoding="utf-8")


def story(number):
    path = next(CHAPTERS.glob(f"{number}_*.txt"))
    return ROOT / f"work/qa/story/reviews/{path.stem}.md", "docs/story-reviewer-brief.md", path.read_text(encoding="utf-8")


if __name__ == "__main__":
    make = {"pairs": pairs, "story": story}[sys.argv[1]]
    with ThreadPoolExecutor(JOBS) as pool:
        for line in pool.map(review, [make(a) for a in sys.argv[2:]]):
            print(line, flush=True)
