#!/usr/bin/env python3
"""Check the Sofle's Greek/LaTeX pages, literal macro output and caret placement."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
KEYMAP = (ROOT / "config/sofle_choc_pro.keymap").read_text()
DISPLAY = (ROOT / "boards/shields/sharp_mip/widgets/keypress.c").read_text()

def node(name: str) -> str:
    match = re.search(r"\b" + re.escape(name) + r"\s*\{", KEYMAP)
    assert match, f"missing devicetree node {name}"
    start = match.end()
    level = 1
    for pos in range(start, len(KEYMAP)):
        if KEYMAP[pos] == "{":
            level += 1
        elif KEYMAP[pos] == "}":
            level -= 1
            if level == 0:
                return KEYMAP[start:pos]
    raise AssertionError(f"unclosed devicetree node {name}")

def key_rows(name: str) -> list[list[str]]:
    match = re.search(r"\bbindings\s*=\s*<(.+?)>;", node(name), re.S)
    assert match, f"{name} has no bindings"
    rows = []
    for line in match.group(1).strip().splitlines():
        rows.append(re.findall(r"&[a-zA-Z_]\w*(?:\s+(?:LS\([A-Z]\)|[A-Z][A-Z0-9_]*))?", line))
    assert list(map(len, rows)) == [12, 12, 12, 14, 10], (name, rows)
    return rows

def macro_keys(name: str) -> list[str]:
    """Read tap keycodes, including modifier expressions, with Bluetooth-safe timing."""
    body = node(name)
    match = re.search(r"\bbindings\s*=\s*<(.+?)>;", body, re.S)
    assert match, name
    assert "wait-ms = <35>;" in body and "tap-ms = <35>;" in body
    return re.findall(r"&kp\s+([A-Z][A-Z0-9_]*(?:\([A-Z][A-Z0-9_]*\))?)", match.group(1))

primary = key_rows("greek_layer")
operators = key_rows("latex_layer")
base = key_rows("default_layer")
assert primary[2][8] == "&lx_kappa", "primary K must keep its kappa mapping"
assert primary[3][12] == "&kp BSLH", "LaTeX slash position must type a literal backslash"
assert "if-layers = <GREEK RAISE>;" in node("latex_conditional")
assert "then-layer = <LATEX>;" in node("latex_conditional")
assert '#define GREEK 4' in KEYMAP and '#define LATEX 5' in KEYMAP
assert 'display-name = "GREEK";' in node("greek_layer")
assert 'display-name = "LATEX";' in node("latex_layer")
assert len(re.findall(r"\b\w+_layer\s*\{", node("keymap"))) == 6
assert "&tog GREEK" in node("lower_layer")
assert primary[4][5:7] == operators[4][5:7] == ["&trans", "&trans"]
assert base[4][6] == "&mo RAISE", "hold/release must enter/leave the conditional LaTeX page"

# ZMK generated symbols fold case in node names. Enforce unique identifiers.
labels = re.findall(r"\b(lx_[A-Za-z]+):\s+\1\s+\{", KEYMAP)
assert len(labels) >= 49, len(labels)
assert len(labels) == len(set(name.lower() for name in labels)), "case-folded ZMK macro names collide"
assert set(labels) == set(re.findall(r"&(lx_\w+)\b", node("keymap"))), "every macro must remain reachable"

# Map every letter explicitly on both pages, independently of the source rows.
# In particular, an unfilled LaTeX letter must not inherit a Greek macro.
greek_letters = {
    "A": "alpha", "B": "beta", "C": "chi", "D": "delta", "E": "epsilon",
    "F": "phi", "G": "gamma", "H": "eta", "I": "iota", "J": "varepsilon",
    "K": "kappa", "L": "lambda", "M": "mu", "N": "nu", "O": "Omega",
    "P": "pi", "Q": "theta", "R": "rho", "S": "sigma", "T": "tau",
    "U": "upsilon", "V": "varphi", "W": "omega", "X": "xi", "Y": "psi", "Z": "zeta",
}
latex_letters = {
    "A": "approx", "B": "bot", "C": "cdot", "D": "Delta", "E": "equiv",
    "F": "frac", "G": "geq", "H": "hat", "I": "int", "J": "land",
    "K": "lor", "L": "leq", "M": "neg", "N": "nabla", "O": "Omega",
    "P": "partial", "Q": "quad", "R": "sqrt", "S": "sum", "T": "top",
    "U": "infty", "V": "vec", "W": "overline", "X": "times", "Y": "iff", "Z": "notin",
}
macro_names = {"Delta": "bigdelta", "Omega": "bigomega", "Rightarrow": "doublearrow", "int": "integral"}
letter_positions = {
    binding[-1]: (row, col)
    for row, bindings in enumerate(base)
    for col, binding in enumerate(bindings)
    if re.fullmatch(r"&kp [A-Z]", binding)
}
assert len(letter_positions) == len(greek_letters) == len(latex_letters) == 26
for page, mapping in ((primary, greek_letters), (operators, latex_letters)):
    for letter, command in mapping.items():
        row, col = letter_positions[letter]
        assert page[row][col] == "&lx_" + macro_names.get(command, command), (letter, command)

extras = {
    (0, 1): "rightarrow", (0, 2): "Rightarrow", (0, 3): "subseteq",
    (0, 4): "cup", (0, 5): "cap", (0, 6): "hbar",
    (3, 10): "langle", (3, 11): "rangle",
}
for (row, col), command in extras.items():
    assert primary[row][col] == "&trans"
    assert operators[row][col] == "&lx_" + macro_names.get(command, command)
assert primary[0] == ["&trans"] * 12, "Greek mode keeps the ordinary number row"

# Verify each bound command's US HID output, including existing argument templates.
commands = set(greek_letters.values()) | set(latex_letters.values()) | set(extras.values())
template_keys = {
    "hat": ["LBRC", "RBRC", "LEFT"],
    "overline": ["LBRC", "RBRC", "LEFT"],
    "sqrt": ["LBRC", "RBRC", "LEFT"],
    "vec": ["LBRC", "RBRC", "LEFT"],
    "frac": ["LBRC", "RBRC", "LBRC", "RBRC"] + ["LEFT"] * 3,
    "int": ["LS(MINUS)", "LBRC", "RBRC", "CARET", "LBRC", "RBRC"] + ["LEFT"] * 4,
    "sum": ["LS(MINUS)", "LBRC", "RBRC", "CARET", "LBRC", "RBRC"] + ["LEFT"] * 4,
}
for command in commands:
    label = macro_names.get(command, command)
    actual = macro_keys("lx_" + label)
    expected = ["BSLH"] + [c.upper() if c.islower() else f"LS({c})" for c in command]
    expected += template_keys.get(command, [])
    assert actual == expected, (command, actual, expected)

# Test physical punctuation bindings and their editor result, including the
# insertion point within existing text. RAISE+Greek inherits these templates.
for col, base_key, label, prefix_key, symbol in (
    (10, "SEMI", "subscript", "LS(MINUS)", "_"),
    (11, "SQT", "superscript", "CARET", "^"),
):
    assert base[2][col] == "&kp " + base_key
    assert primary[2][col] == "&lx_" + label
    assert operators[2][col] == "&trans"
    keys = macro_keys("lx_" + label)
    assert keys == [prefix_key, "LBRC", "RBRC", "LEFT"], (label, keys)
    text, caret = "x+y", 1
    characters = {"LS(MINUS)": "_", "CARET": "^", "LBRC": "{", "RBRC": "}"}
    for key in keys:
        if key == "LEFT":
            caret -= 1
        else:
            text = text[:caret] + characters[key] + text[caret:]
            caret += 1
    assert text[:caret] + "|" + text[caret:] == "x" + symbol + "{|}+y"

# The layer title must be rendered in the same canvas *above* the key glyph.
assert 'text(canvas, 1, &lv_font_unscii_8, layer);' in DISPLAY
assert 'text(canvas, key_top + (key_height - font->line_height) / 2, font, label);' in DISPLAY
assert 'draw_key(shown_label);' in DISPLAY.split("static void status_update(", 1)[1]
assert 'if (!strcmp(name, "latex")) { return "LATEX"; }' in DISPLAY
print("Greek/LaTeX mappings, macro output, caret placement and layer-over-key checks passed.")
