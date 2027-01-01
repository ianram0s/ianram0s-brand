<h1 align="center">ianram0s spinner for Claude Code</h1>

<p align="center">While Claude works, your terminal and the desktop app wear your brand.</p>

---

## What you see

**In the terminal.** A 2×2 square of three cubes and a turning gap. One glint in ianram0s's colors crosses the square and carries on through the word for what Claude is doing: «Thinking», «Weighing options», «Connecting dots», «Planning», «Building», «Digging in», «Checking», «Working». In Ghostty or kitty run directly, your logo sits at the right edge of that row.

**In the desktop app** (Code tab). Your logo, still, and the word in the brand color, readable on light and dark themes.

**At the end of each turn.** Instead of «Baked for 12s», a word of yours: «Worked», «Built», «Ran», «Focused».

## Install

In Claude Code:

```
/plugin marketplace add ianram0s/ianram0s-brand
/plugin install ianram0s-spinner@ianram0s
```

Try it without installing, from the folder that contains it:

```
claude --plugin-dir ./ianram0s-spinner
```

Open `preview.html` in a browser to see it moving before you install.

## Use it

| Command | What it does |
|---|---|
| `/ianram0s-spinner off` | Back to Claude Code's own spinner. Remembered across sessions. |
| `/ianram0s-spinner on` | Turns it back on. |

Inside herdr, tmux or zellij the terminal logo doesn't show (they don't pass images through); the square and the word do.

## Change colors, words or logo

Everything comes from `mod/mod.json`. Edit it and rebuild, with the
[`brand-mod`](https://github.com/cofoundy/brand-skills/tree/main/skills/brand-mod) skill installed:

```
python3 mod/build.py
```

`hooks/brand.ts` is generated from it; don't edit it by hand.

## Requirements

Claude Code with mods (function hooks). The mods API is early access: if a Claude Code update
changes it, the spinner falls back to Claude Code's own and nothing else breaks.

---

<p align="center"><sub>Made with <a href="https://github.com/cofoundy/brand-skills">Brand Skills</a> by <a href="https://cofoundy.dev">Cofoundy</a>.</sub></p>
