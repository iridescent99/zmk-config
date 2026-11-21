# Greek and LaTeX layers | Sofle Choc Pro BT

This is a **ZMK firmware keymap**, not an app plugin. Key combinations type literal LaTeX source in any focused application on Linux or macOS; LaTeX rendering still depends on the host app. The **left keyboard display** shows the live highest active layer **immediately above its large most-recent-key readout**, including while no HID key is emitted by a layer toggle.

## Usage

- **Toggle GREEK on/off:** hold the left thumb **LOWER**, tap the right thumb **SPACE**, release. Repeat the chord to return to normal typing.
- **LATEX templates/operators:** while GREEK is on, **hold RAISE** (right thumb); release it to return to GREEK. The display changes between `GREEK` and `LATEX`.
- **Backslash:** on either math page press the ordinary physical **/** key for a literal ``\`` (the key at the far right of the bottom letter row). Outside these pages, the original **LOWER + /** also produces backslash.
- GREEK keeps the ordinary digit row. LATEX uses **1–6** for extra operators/constants; **7–0** remain digits. Whitespace, modifiers and encoder controls retain their original bindings. Toggle GREEK off for ordinary RAISE navigation and Latin-letter variables.

The two existing math layers are repurposed, keeping **six layers total**: base, LOWER, RAISE, ADJUST, GREEK and LATEX. This preserves the familiar toggle/hold gestures while grouping Greek commands separately from templates and operators. Both pages type **LaTeX source**, not Unicode Greek characters. Existing saved Studio mappings can override the compiled keymap; these changes do not erase saved settings.

## GREEK page

| Key | LaTeX | Key | LaTeX |
| --- | --- | --- | --- |
| A | `\alpha` | N | `\nu` |
| B | `\beta` | O | `\Omega` |
| C | `\chi` | P | `\pi` |
| D | `\delta` | Q | `\theta` |
| E | `\epsilon` | R | `\rho` |
| F | `\phi` | S | `\sigma` |
| G | `\gamma` | T | `\tau` |
| H | `\eta` | U | `\upsilon` |
| I | `\iota` | V | `\varphi` |
| J | `\varepsilon` | W | `\omega` |
| K | `\kappa` | X | `\xi` |
| L | `\lambda` | Y | `\psi` |
| M | `\mu` | Z | `\zeta` |
| ; | `_{}` | ' | `^{}` |

O retains uppercase `\Omega`; W produces lowercase `\omega`. J and V provide variant epsilon and phi.

## LATEX page (hold RAISE while GREEK is on)

| Key | LaTeX | Key | LaTeX |
| --- | --- | --- | --- |
| A | `\approx` | N | `\nabla` |
| B | `\bot` | O | `\Omega` |
| C | `\cdot` | P | `\partial` |
| D | `\Delta` | Q | `\quad` |
| E | `\equiv` | R | `\sqrt{}` |
| F | `\frac{}{}` | S | `\sum_{}^{}` |
| G | `\geq` | T | `\top` |
| H | `\hat{}` | U | `\infty` |
| I | `\int_{}^{}` | V | `\vec{}` |
| J | `\land` | W | `\overline{}` |
| K | `\lor` | X | `\times` |
| L | `\leq` | Y | `\iff` |
| M | `\neg` | Z | `\notin` |
| 1 | `\rightarrow` | 2 | `\Rightarrow` |
| 3 | `\subseteq` | 4 | `\cup` |
| 5 | `\cap` | 6 | `\hbar` |
| , | `\langle` | . | `\rangle` |
| ; | `_{}` | ' | `^{}` |
| / | `\` | | |

Every letter has an explicit LATEX binding so it cannot accidentally fall through to a Greek command. Unlisted non-letter positions pass through to GREEK and then the underlying layers. Common templates keep mnemonic positions: **F**raction, square **R**oot, **S**um, **I**ntegral and **V**ector. All previously available commands remain accessible.

Templates place the caret inside the argument: `_{|}`, `^{|}`, `\hat{|}`, `\overline{|}`, `\frac{|}{}`, `\sqrt{|}`, `\int_{|}^{}`, `\sum_{|}^{}` and `\vec{|}`. The vertical bar in these examples represents the insertion point, not a typed character. Semicolon and quote retain normal punctuation outside the math pages; LATEX inherits both templates from GREEK.

**Mathematical syntax note:** LaTeX control words such as `\sigma` must be separated from following letters by a space or braces. Neither the keyboard nor the display interprets formulas or inserts automatic delimiters. `\Rightarrow` (double arrow), `\rightarrow` (single arrow), `\equiv` and `\iff` are distinct.

## Display behavior

The Sofle left Sharp MIP display has three upright segments. The middle segment contains the **active ZMK layer name once, at the top** and the **latest resolved key underneath**. The status segment does not repeat the layer name. Layer changes trigger a redraw even if they don't send a keycode. Unnamed layers show their layer number, and custom Studio names are truncated to eight bytes. Other existing features remain: battery and connectivity, modifier indicators, live keypress display, physical blue/lilac gradient and right-half starfield. The display shows HID keystrokes, so a multi-key LaTeX macro may briefly show individual characters rather than its whole command.

## Build and flash

1. Push the consolidated commit to `feat/latex-layer-display-20261120`. Its single **Build ZMK firmware** workflow runs validation, the firmware matrix and artifact verification together. Open that push-triggered run in GitHub Actions; do not dispatch another run or the separate manual test workflow for the same update.
2. Check that validation, builds and packaging succeed for the final commit.
3. Download `sofle-blue-lilac-starfield-matched`. This is the *customised* matched pair:
   - `sofle_choc_pro_left_blue_lilac.uf2`
   - `sofle_choc_pro_right_blue_lilac_starfield.uf2`
4. Keep a copy of your existing working firmware. Connect **only the left half** by a data USB cable, double-click its recessed reset switch, verify the bootloader drive, and copy **the left UF2** onto it.
5. Repeat on the **right half** with **the right UF2**. Never swap halves or flash any `settings_reset` image.
6. Test normal typing and both halves' connectivity, then LOWER+SPACE, backslash, GREEK K for `\kappa`, semicolon for `_{|}`, quote for `^{|}`, RAISE for LATEX templates/operators, and the single layer label over the key readout. Releasing RAISE must return to GREEK; repeating LOWER+SPACE must restore ordinary typing. Test both Linux and macOS HID keyboard layouts for punctuation.

The existing settings/flash storage and Bluetooth pairings are not intentionally modified by ordinary application UF2 flashing. The source build cannot prove which firmware is currently installed or that a physical flash succeeds. See `docs/sofle-full-gradient-starfield.md` for the existing display/lighting release and `docs/sofle-split-recovery.md` for split recovery.

## Constraints

- These are US HID keycodes. A host keyboard layout that translates punctuation differently can change literal `\`, `{`, `}`, `^`, and `_` output.
- Macros use 35 ms wait/tap timings to reduce out-of-order Bluetooth output.
- No changes to the physical key-switch positions, pairing, rotary encoders or right-display art.
