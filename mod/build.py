#!/usr/bin/env python3
"""Build the ianram0s spinner for Claude Code from mod.json.

    python3 mod/build.py

Uses the generator of the brand-mod skill (github.com/cofoundy/brand-skills), and changes what goes against this brand:
the logo never moves. Needs that skill in ~/.claude/skills, ffmpeg and the claude command.
"""

import base64
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
GENERATOR = Path.home() / ".claude/skills/brand-mod/scripts/brand-mod.py"
SYMBOL_PNG = REPO / "skills/ianram0s-brand/assets/png/i0-on-dark-1024.png"
DEST = HERE / "ianram0s-spinner"

spec = importlib.util.spec_from_file_location("brand_mod", GENERATOR)
gen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gen)
with_sweep = gen.sweep_svg


def still_svg(svg: str, light: str | None = None) -> str:
    """The light and dark logos in one SVG, without the light that crosses them."""
    out, count = re.subn(r'<defs><linearGradient id="bm-sweep".*</svg>$', "</svg>", with_sweep(svg, light), flags=re.S)
    if count != 1 or "animate" in out:
        sys.exit("The generator changed: the logo would move.")
    return out


def symbol_png(_: Path) -> str:
    """The small logo for Ghostty and kitty, from the brand's own PNG."""
    command = ["ffmpeg", "-v", "error", "-i", str(SYMBOL_PNG), "-vf", "scale=64:-1:flags=lanczos", "-pix_fmt", "rgba",
               "-bitexact", "-f", "image2pipe", "-c:v", "png", "-"]
    return base64.b64encode(subprocess.run(command, capture_output=True, check=True).stdout).decode()


def replace(path: Path, pairs: list[tuple[str, str]]) -> None:
    text = path.read_text()
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit(f"The generator changed: {path.name} no longer has «{old}» once.")
        text = text.replace(old, new)
    path.write_text(text)


gen.sweep_svg = still_svg
gen.png_b64 = symbol_png
sys.argv = ["brand-mod.py", str(HERE / "mod.json"), "--out", str(HERE)]
try:
    gen.main()
except SystemExit as stop:
    if stop.code:
        raise

replace(DEST / "preview.html", [
    ("The logo with a soft sweep every 3.2 s. The word", "The logo stays still. The word"),
    ("map(cell).join('') + ' ' +", "map(cell).join('') + '<span>&nbsp;</span>' +"),
])
replace(DEST / "hooks/register.tsx", [
    ("In the desktop app,\n// the SVG logo with a soft sweep.", "In the desktop app,\n// the SVG logo, still."),
])
replace(DEST / "hooks/brand.ts", [("(SVG with an SMIL sweep)", "(SVG, still)")])
replace(DEST / "README.md", [
    ("Your logo with a soft sweep every few seconds, and the word", "Your logo, still, and the word"),
    ("This folder is its own marketplace. Push it to a repo, then in Claude Code:", "In Claude Code:"),
    ("<owner>/<repo>", "ianram0s/ianram0s-brand"),
    ("> Open `preview.html` to see it moving (the README images come from `--media`).\n\n\n\n", ""),
    ("Everything comes from `mod.json` in your brand package. Edit it and regenerate with the\n"
     "[`brand-mod`](https://github.com/cofoundy/brand-skills/tree/main/skills/brand-mod) skill:",
     "Everything comes from `mod/mod.json`. Edit it and rebuild, with the\n"
     "[`brand-mod`](https://github.com/cofoundy/brand-skills/tree/main/skills/brand-mod) skill installed:"),
    ("python3 brand-mod.py path/to/mod.json --media --check", "python3 mod/build.py"),
])

# The marketplace is the whole repository, so that it installs from GitHub.
market = DEST / ".claude-plugin/marketplace.json"
data = json.loads(market.read_text())
data["description"] = "The ianram0s brand in Claude Code"
data["plugins"][0]["source"] = "./mod/ianram0s-spinner"
root = REPO / ".claude-plugin"
root.mkdir(exist_ok=True)
(root / "marketplace.json").write_text(json.dumps(data, indent=2) + "\n")
market.unlink()

if not gen.check(DEST):
    sys.exit(1)
