# ianram0s brand

The visual identity of [Ian Ramos](https://github.com/ianram0s), software engineer: logo, colors, type, icons and document templates.

<p><img src="skills/ianram0s-brand/assets/social/og-image.png" alt="The i0 mark on a page cut at 58 degrees" width="720"></p>

The mark reads **10** and **i0**. A square dot turns the 1 into the i of Ian, and a 58° cut slashes the zero, the way code fonts do. The name starts with the same dotted 1.

## What is here

Everything lives in [`skills/ianram0s-brand`](skills/ianram0s-brand), packaged as an agent skill so that a coding agent can apply the brand by itself.

| Path | What it is |
| --- | --- |
| `SKILL.md` | The rules in writing |
| `guide.html` | The visual manual. Clone the repository and open it in a browser |
| `assets/` | Logos, symbol, icons, social images (SVG and PNG), fonts |
| `tokens/` | Colors, type and shape as JSON, CSS variables and a Tailwind 4 theme |
| `templates/` | A4 proposal in English and Portuguese |
| `scripts/` | The Python that draws the logos and builds the tokens |

## In Claude Code

[`mod/ianram0s-spinner`](mod/ianram0s-spinner) puts the brand on Claude Code's spinner. `mod/mod.json` holds its words and colors, and `python3 mod/build.py` rebuilds it.

## Rebuild

```sh
cd skills/ianram0s-brand
pip install -r scripts/requirements.txt
python3 scripts/build_tokens.py    # tokens.css and tailwind.css, with contrast checks
python3 scripts/build_logos.py     # every logo, icon and social image (needs Chrome)
python3 scripts/render.py pdf templates/proposal.en.html templates/proposal.en.pdf
```

## License

The ianram0s name, the i0 mark and the logos belong to Ian Ramos and are not licensed for reuse. Host Grotesk and DM Mono are under the SIL Open Font License; the license texts are in `assets/fonts/`.
