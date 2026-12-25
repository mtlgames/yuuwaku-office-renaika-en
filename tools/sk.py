"""sk.py SCRIPT.py ARGS...: run a script of the skill from any shell ("$(python tools/skill.py)" fails in cmd.exe)."""
import subprocess
import sys

from skill import SKILL

sys.exit(subprocess.run([sys.executable, "-X", "utf8", f"{SKILL}/scripts/{sys.argv[1]}", *sys.argv[2:]]).returncode)
