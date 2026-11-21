#!/usr/bin/env python3
"""Check the Sofle's Greek/LaTeX pages, literal macro output and caret placement."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
KEYMAP = (ROOT / "config/sofle_choc_pro.keymap").read_text()
assert '#include "sofle_math.dtsi"' in KEYMAP
KEYMAP += (ROOT / "config/sofle_math.dtsi").read_text()
DISPLAY = (ROOT / "boards/shields/sharp_mip/widgets/keypress.c").read_text()

def node(name: str, source: str = KEYMAP) -> str:
    match = re.search(r"\b" + re.escape(name) + r"\s*\{", source)
    assert match, f"missing devicetree node {name}"
    start = match.end()
    level = 1
    for pos in range(start, len(source)):
        if source[pos] == "{":
            level += 1
        elif source[pos] == "}":
            level -= 1
            if level == 0:
                return source[start:pos]
    raise AssertionError(f"unclosed devicetree node {name}")

def key_rows(name: str) -> list[list[str]]:
    # ADJUST also names a conditional node; only physical layers have key rows.
    match = re.search(r"\bbindings\s*=\s*<(.+?)>;", node(name, node("keymap")), re.S)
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
greek_alt = key_rows("greek_alternate_layer")
latex_alt = key_rows("latex_alternate_layer")
base = key_rows("default_layer")
assert primary[2][8] == "&lx_kappa", "Greek K must keep its kappa mapping"
assert '#define GREEK 4' in KEYMAP and '#define LATEX 5' in KEYMAP
assert '#define GREEK_ALT 6' in KEYMAP and '#define LATEX_ALT 7' in KEYMAP
assert 'display-name = "GREEK";' in node("greek_layer")
assert 'display-name = "LATEX";' in node("latex_layer")
assert len(re.findall(r"\b\w+_layer\s*\{", node("keymap"))) == 8
assert "GREEK" not in node("conditional_layers")
assert "LATEX" not in node("conditional_layers"), "math modes must not depend on holding RAISE"

# ZMK generated symbols fold case in node names. Enforce unique identifiers.
labels = re.findall(r"\b(lx_[A-Za-z]+):\s+\1\s+\{", KEYMAP)
assert len(labels) >= 61, len(labels)
assert len(labels) == len(set(name.lower() for name in labels)), "case-folded ZMK macro names collide"
assert set(labels) == set(re.findall(r"&(lx_\w+)\b", node("keymap"))), "every macro must remain reachable"

# Explicit expected map: first letter, then second; collisions use a math-only
# Shift page. Untaken letter positions type ordinary letters, even with RAISE held.
greek_letters = {
    "A": "alpha", "B": "beta", "C": "chi", "D": "delta", "E": "epsilon",
    "G": "gamma", "H": "phi", "I": "iota", "K": "kappa", "L": "lambda",
    "M": "mu", "N": "nu", "O": "omega", "P": "pi", "R": "rho", "S": "sigma",
    "T": "theta", "U": "upsilon", "V": "varepsilon", "X": "xi", "Z": "zeta",
}
greek_alternates = {"D": "Delta", "E": "eta", "O": "Omega", "P": "psi", "T": "tau", "V": "varphi"}
latex_letters = {
    "A": "approx", "B": "bot", "C": "cdot", "E": "equiv", "F": "frac",
    "G": "geq", "H": "hat", "I": "int", "L": "leq", "N": "neg",
    "O": "overline", "P": "partial", "Q": "quad", "R": "rightarrow",
    "S": "sum", "T": "times", "U": "subseteq", "V": "vec",
}
latex_alternates = {
    "A": "land", "C": "cap", "F": "iff", "H": "hbar", "I": "infty", "L": "lor",
    "N": "nabla", "O": "notin", "R": "Rightarrow", "S": "sqrt", "T": "top", "U": "cup",
}
macro_names = {"Delta": "bigdelta", "Omega": "bigomega", "Rightarrow": "doublearrow", "int": "integral"}
letter_positions = {
    binding[-1]: (row, col)
    for row, bindings in enumerate(base)
    for col, binding in enumerate(bindings)
    if re.fullmatch(r"&kp [A-Z]", binding)
}
assert len(letter_positions) == 26
for page, mapping, alternate in (
    (primary, greek_letters, False), (operators, latex_letters, False),
    (greek_alt, greek_alternates, True), (latex_alt, latex_alternates, True),
):
    for letter, (row, col) in letter_positions.items():
        command = mapping.get(letter)
        expected = "&trans" if alternate else "&kp " + letter
        if command:
            expected = "&lx_" + macro_names.get(command, command)
            assert letter.lower() in command[:2].lower(), (letter, command, "not a first/second-letter mnemonic")
        assert page[row][col] == expected, (letter, command, page[row][col])
    assert page[0] == ["&trans"] * 12, "all math pages preserve the number row"

extras = {(3, 10): "langle", (3, 11): "rangle"}
for (row, col), command in extras.items():
    assert primary[row][col] == "&trans"
    assert operators[row][col] == "&lx_" + command
for page in (primary, operators):
    assert page[3][12] == "&kp BSLH"

# Exercise the actual configured bindings using ZMK's highest-layer resolution
# and OFF/toggle semantics. This checks physical thumb reachability as well as
# sticky entry, repeat-to-exit, cross-mode switching and stale alternate cleanup.
layer_names = ["default", "lower", "raise", "adjust", "greek", "latex", "greek_alternate", "latex_alternate"]
pages = [key_rows(name + "_layer") for name in layer_names]

def resolve(active: set[int], position: tuple[int, int]) -> str:
    row, col = position
    for index in sorted(active | {0}, reverse=True):
        binding = pages[index][row][col]
        if binding != "&trans":
            return binding
    raise AssertionError("unresolved binding")

def select_mode(active: set[int], selector: str) -> set[int]:
    body = node(selector)
    assert "wait-ms = <0>;" in body and "tap-ms = <0>;" in body
    bindings = re.search(r"bindings\s*=\s*<(.+?)>;", body, re.S).group(1)
    actions = re.findall(r"&(math_off|tog)\s+(GREEK_ALT|LATEX_ALT|GREEK|LATEX)\b", bindings)
    assert len(actions) == 4
    ids = {"GREEK": 4, "LATEX": 5, "GREEK_ALT": 6, "LATEX_ALT": 7}
    result = active.copy()
    for behavior, layer in actions:
        if behavior == "math_off":
            result.discard(ids[layer])
        else:
            result.symmetric_difference_update({ids[layer]})
    return result

assert 'compatible = "zmk,behavior-toggle-layer";' in node("math_off")
assert 'toggle-mode = "off";' in node("math_off")
assert base[4][3] == "&mo LOWER"
assert base[4][6] == "&mo RAISE"
for target, thumb, selector, alternate in ((4, (4, 5), "math_greek", 6), (5, (4, 4), "math_latex", 7)):
    for mask in range(16):
        # Include both modes/all alternates, even states the ordinary UI prevents.
        initial = {4 + bit for bit in range(4) if mask & (1 << bit)}
        active = initial | {1}  # hold LOWER
        assert resolve(active, thumb) == "&" + selector
        active = select_mode(active, selector)
        active.discard(1)  # release LOWER; selected mode must remain active
        assert active == (set() if target in initial else {target}), (target, initial, active)
    for shift in ((3, 0), (3, 13)):
        assert resolve({target}, shift) == "&mo " + ("GREEK_ALT" if target == 4 else "LATEX_ALT")
        active = {target, alternate}
        assert resolve(active, shift).startswith("&mo ")  # no host Shift modifier
        active.discard(alternate)  # release math Shift
        assert active == {target}
assert resolve({4, 2}, letter_positions["Q"]) == "&kp Q"
assert resolve({5, 2}, letter_positions["R"]) == "&lx_rightarrow"
assert resolve({5, 7}, letter_positions["R"]) == "&lx_doublearrow"
assert resolve({5}, letter_positions["Q"]) == "&lx_quad"

# Verify each bound command's US HID output, including existing argument templates.
commands = set().union(greek_letters.values(), greek_alternates.values(), latex_letters.values(), latex_alternates.values(), extras.values())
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
# insertion point within existing text. Both independent modes bind them explicitly.
for col, base_key, label, prefix_key, symbol in (
    (10, "SEMI", "subscript", "LS(MINUS)", "_"),
    (11, "SQT", "superscript", "CARET", "^"),
):
    assert base[2][col] == "&kp " + base_key
    assert primary[2][col] == "&lx_" + label
    assert operators[2][col] == "&lx_" + label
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
print("PASS: sticky math modes, 32 switch/exit cases, first/second-letter map, literal macros, caret placement and display")
