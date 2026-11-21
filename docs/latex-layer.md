# Sticky Greek and LaTeX layers | Sofle Choc Pro BT

These ZMK layers type literal LaTeX source in the focused application. Greek commands such as `\alpha` remain text until the application renders them.

## Select a mode, then release your thumbs

| Shortcut | Result |
| --- | --- |
| **LOWER + SPACE** | Toggle **GREEK**, switching LATEX off |
| **LOWER + ENTER** | Toggle **LATEX**, switching GREEK off |
| Repeat the active mode's shortcut | Return to **QWERTY** |
| **Shift + key** within either math mode | Use that mode's alternate command below |

Hold LOWER, tap the other thumb key, then release both. The selected math mode stays active until you change it. Either shortcut works directly from QWERTY or the other math mode. **RAISE is not required to select or keep LATEX active.** It retains its original navigation behavior outside math modes.

The display shows `GREEK` or `LATEX` once, above the latest key. While a math Shift key is held, it shows `GREEK +` or `LATEX +`; releasing Shift returns to the same selected mode.

## Mnemonic map

Each letter-based command uses the **first letter of its name**, or the **second letter when the first is occupied**. Collisions that need another slot use Shift with one of those same two letters. For example, R is `\rightarrow`, Shift+R is `\Rightarrow`, H is p**h**i on GREEK, and U is s**u**bseteq on LATEX. Q is `\quad` on LATEX; it is an ordinary q on GREEK.

In this table, **— means the same output as without Shift**. A plain letter means ordinary typing. Shift selects alternate math commands in these modes; it does not capitalize ordinary letters or type shifted digit punctuation. Outside math modes, Shift works normally.

| Key | GREEK | Shift + key | LATEX | Shift + key |
| --- | --- | --- | --- | --- |
| A | `\alpha` | — | `\approx` | `\land` |
| B | `\beta` | — | `\bot` | — |
| C | `\chi` | — | `\cdot` | `\cap` |
| D | `\delta` | `\Delta` | `d` | — |
| E | `\epsilon` | `\eta` | `\equiv` | — |
| F | `f` | — | `\frac{}{}` | `\iff` |
| G | `\gamma` | — | `\geq` | — |
| H | `\phi` | — | `\hat{}` | `\hbar` |
| I | `\iota` | — | `\int_{}^{}` | `\infty` |
| J | `j` | — | `j` | — |
| K | `\kappa` | — | `k` | — |
| L | `\lambda` | — | `\leq` | `\lor` |
| M | `\mu` | — | `m` | — |
| N | `\nu` | — | `\neg` | `\nabla` |
| O | `\omega` | `\Omega` | `\overline{}` | `\notin` |
| P | `\pi` | `\psi` | `\partial` | — |
| Q | `q` | — | `\quad` | — |
| R | `\rho` | — | `\rightarrow` | `\Rightarrow` |
| S | `\sigma` | — | `\sum_{}^{}` | `\sqrt{}` |
| T | `\theta` | `\tau` | `\times` | `\top` |
| U | `\upsilon` | — | `\subseteq` | `\cup` |
| V | `\varepsilon` | `\varphi` | `\vec{}` | — |
| W | `w` | — | `w` | — |
| X | `\xi` | — | `x` | — |
| Y | `y` | — | `y` | — |
| Z | `\zeta` | — | `z` | — |

## Punctuation and templates

| Key | GREEK | LATEX |
| --- | --- | --- |
| `;` | `_{|}` | `_{|}` |
| `'` | `^{|}` | `^{|}` |
| `/` | `\` | `\` |
| `,` | `,` | `\langle` |
| `.` | `.` | `\rangle` |
| `0–9` | Ordinary digits | Ordinary digits |

The vertical bar is the caret, not a typed character. Other templates place it inside the first argument: `\frac{|}{}`, `\sqrt{|}`, `\sum_{|}^{}`, `\int_{|}^{}`, `\hat{|}`, `\vec{|}` and `\overline{|}`. These still work when Shift is released before the macro finishes typing.

Whitespace, backspace, modifier/encoder controls and the base typing map remain available. LOWER+ENTER and LOWER+SPACE are mode controls while LOWER is held. Return to QWERTY for normal capitalization and keyboard shortcuts. LaTeX control words followed by letters still need a separating space or braces; the firmware does not parse formulas.

## Design and compatibility

There are **eight layers total**: the original base, LOWER, RAISE and ADJUST layers, two independent math modes, and two temporary Shift-alternative pages. The mode selectors explicitly disable the other mode and both alternatives before toggling their target, preventing stacked or stranded math modes. No conditional layer ties LATEX to RAISE.

The extra pages use the existing ZMK momentary-layer behavior instead of sending a host Shift modifier. This avoids uppercasing asynchronous text-macro output after a key is released. All commands from the previous math map remain reachable. Physical layout and mode bindings live in `config/sofle_choc_pro.keymap`; text macros and mode-selection behaviors live in `config/sofle_math.dtsi`.

Saved Studio keymaps can override compiled mappings. This firmware update does not erase saved settings or establish which firmware is installed on the keyboard. If behavior differs from this map after flashing, check the displayed mode and saved Studio bindings before resetting anything.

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
6. Check both halves, then LOWER+SPACE → GREEK, release all thumbs, and test K for `\kappa`. Use LOWER+ENTER → LATEX, release all thumbs, and test R for `\rightarrow`, Shift+R for `\Rightarrow`, and Q for `\quad`. Repeat LOWER+ENTER to return to QWERTY. Check `_{|}`, `^{|}`, the Shift alternatives, and the single layer title. Test punctuation on both Linux and macOS host layouts.

The existing settings/flash storage and Bluetooth pairings are not intentionally modified by ordinary application UF2 flashing. The source build cannot prove which firmware is currently installed or that a physical flash succeeds. See `docs/sofle-full-gradient-starfield.md` for the existing display/lighting release and `docs/sofle-split-recovery.md` for split recovery.

## Constraints

- These are US HID keycodes. A host keyboard layout that translates punctuation differently can change literal `\`, `{`, `}`, `^`, and `_` output.
- Macros use 35 ms wait/tap timings to reduce out-of-order Bluetooth output.
- No changes to the physical key-switch positions, pairing, rotary encoders or right-display art.
