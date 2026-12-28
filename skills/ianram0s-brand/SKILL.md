---
name: ianram0s-brand
description: The visual identity of ianram0s, Ian Ramos's personal brand (ianram0s.dev), and the single source of truth for it. Holds the logo in every version (name, i0 symbol, "Ian Ramos" lockups, one-color, favicon, app icon, avatar, social images), the color, type and shape tokens for dark and light, the fonts, the tone of voice and the proposal templates in English and Portuguese. Use whenever you make anything that carries the ianram0s or Ian Ramos brand (a site or page, a proposal, quote, contract, invoice or other PDF, slides, a social post, an email signature, a product screen) or need its logo, color, font or icon, even if the user only says "my brand", "minha marca", "meu site", "my portfolio" or "faz uma proposta". Also use it to check whether something follows the brand. Not for Doctoriza work, which has its own brand.
---

# ianram0s brand

Dark, precise, one warm signal. The mark is a **10** that also reads **i0**: a square dot turns the 1 into the i of Ian, and a 58° cut slashes the zero. The name, **ianram0s**, starts with the same dotted 1.

These two are the standard everywhere, starting with ianram0s.dev: the name in headers, and the 10 as the icon.

Paths below are relative to this folder. Open `guide.html` in a browser to see everything applied.

```
guide.html          the visual manual
tokens/             tokens.json (source), tokens.css, tailwind.css (Tailwind 4)
templates/          proposal.en.html, proposal.pt-BR.html, document.css, sample PDFs
assets/logo/        ianram0s with the dotted 1, the main logo
assets/symbol/      the 10 (files named i0)
assets/lockup/      symbol with "Ian Ramos", horizontal and stacked
assets/icons/       favicon, app icons, avatars
assets/social/      link preview (1200x630), LinkedIn banner (1584x396)
assets/cut/         the cut page as a background: 16x9, A4, square
assets/motion/      the symbol assembling once (animated SVG)
assets/png/         transparent PNGs, for tools that don't take SVG
assets/fonts/       Host Grotesk and DM Mono (woff2) with their licenses
scripts/            rebuild logos and tokens, render PDF and PNG
```

## Pick the logo

| Where | File |
| --- | --- |
| Site or document header, covers | `assets/logo/ianram0s-*.svg` |
| Avatar, stamp, or the name is already on screen | `assets/symbol/i0-*.svg` |
| The person matters more than the handle: contract, signature, talk | `assets/lockup/ian-ramos-horizontal-*.svg` |
| The same, in a square or narrow space | `assets/lockup/ian-ramos-stacked-*.svg` |
| Browser tab: the 10 without a background | `assets/icons/favicon.svg`, `favicon.ico` |
| Phone and app icon: the 10 on the cut page | `assets/icons/apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `app-icon.svg` |
| Profile photo slot | `assets/icons/avatar.png`, or `avatar-ember.png` |

Each logo comes in four endings: `-on-dark`, `-on-light`, `-white`, `-black`. On Ember use `-black`.

## Logo rules

- Never type, redraw, tilt, stretch, recolor or outline the logo. Use the files.
- `.dev` is never part of the logo. Write the address in text: ianram0s.dev.
- The symbol pairs with "Ian Ramos", never with the name "ianram0s": that would say it twice.
- Free space: two dots on every side, using the dot of the logo being placed.
- Smallest sizes: name 88 px or 22 mm wide, symbol 16 px.
- Backgrounds: Void, Slate, paper, white or Ember. No photos, gradients or mid-tones.

## Color

Load `tokens/tokens.css` and use the `--i0-*` variables. Dark is the default. `data-theme="light"` on `<html>`, or on one section, switches to light.

| Token | Dark | Light | Use |
| --- | --- | --- | --- |
| `--i0-bg` | `#0B0C0E` Void | `#F5F6F6` paper | page |
| `--i0-surface` | `#15171A` Slate | `#FFFFFF` | cards, fields |
| `--i0-text` | `#F3F4F4` Frost | `#0B0C0E` | text |
| `--i0-text-muted` | `#9A9EA3` Ash | `#5B6066` | secondary text |
| `--i0-line` | `#2A2D31` | `#D5D8DA` | dividers |
| `--i0-field-line` | `#6E737A` | `#7B8187` | field and outline button borders |
| `--i0-accent` | `#FF5C2E` Ember | `#C2370B` | accent as text, links, icons |
| `--i0-accent-fill` with `--i0-on-accent` | `#FF5C2E` | `#FF5C2E` | main button, always with Void text |

- Ember marks one thing per view: the main action, the active state, or the cut.
- Never set text in `#FF5C2E` on a light background (2.8:1). Never put white text on Ember.
- Status colors (`--i0-success`, `-warning`, `-danger`, `-info`) are for states only.

## Type

- **Host Grotesk** for everything people read. Titles in 600, tracking -0.035em, line height 1 to 1.05. Body in 400, 17 px, line height 1.5.
- **DM Mono** for code, dates, file names and small technical labels. Not for paragraphs.
- Sentence case everywhere. No all-caps labels.

## Shape and the cut

- Radius: 6 px on buttons and fields, 10 px on cards. Flat surfaces with a 1 px line, no shadows, no gradients, no glow.
- **The cut** is the brand's signature: the whole page is sliced at 58° through a giant zero, Void on the left, Ember on the right. Use the files in `assets/cut/`. Covers and the app icon only, once per piece, with text on the Void side and nothing on top of the cut.
- Any other diagonal is also 58°, rising to the right.
- `assets/motion/` plays once, on a first load. Never loop it.

## Voice

First person, short and concrete. "I", not "we". Say what the system does and what changes for the client. No hype and nothing that can't be checked.

- English: "AI agents that hold up in production". "I design, build and run AI agents and the software around them."
- Portuguese: "Agentes de IA que aguentam o dia a dia". Write it as Portuguese, not as a translation.
- Contact: `contact@ianram0s.dev`.

Never invent clients, numbers or testimonials. Ask Ian for the real ones.

## Make a proposal or another document

1. Copy the template for the client's language (`templates/proposal.en.html` or `proposal.pt-BR.html`) to the folder where the document will live. Client documents never go inside this folder: it is public.
2. In the copy, point the `../tokens/`, `../assets/` and `document.css` paths to this folder with absolute paths. The background image in `document.css` resolves by itself.
3. Replace every `<mark>` tag, tag included. Ask Ian for whatever is missing (price, dates, CNPJ, terms) and never make it up. A clause that doesn't apply is removed, not left blank.
4. Check that none is left: `grep -c "<mark>" file.html` must print 0.
5. Render: `python3 scripts/render.py pdf file.html file.pdf`. Then open the PDF and look at every page. Each `.page` is one A4 sheet and hides what doesn't fit, so move long content to a new `.page`.

For a contract, invoice or report, keep `document.css` and the same page structure, and change the content.

## Use it in a website

Copy `tokens/` and `assets/fonts/` next to each other (`tokens.css` loads `../assets/fonts/`). With Tailwind 4:

```css
@import "tailwindcss";
@import "./tokens/tokens.css";
@import "./tokens/tailwind.css";
```

Then use `bg-bg`, `bg-surface`, `text-ink`, `text-muted`, `text-accent`, `bg-ember text-on-ember`, `border-line`, `font-mono`, `rounded-md`.

## Change the brand

Edit the source, never the generated files:

- Colors, sizes, radius: `tokens/tokens.json`, then `python3 scripts/build_tokens.py`. It refuses to build if a text pair falls below 4.5:1.
- Logos, icons, social images: `scripts/build_logos.py` (needs `pip install -r scripts/requirements.txt` and Chrome).
- After either one, open `guide.html` and update the values written in it and in this file.
