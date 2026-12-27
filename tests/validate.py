"""Check the project KLC against the reference prepared by tests/run.py."""

import json
import re
import sys
from collections import Counter
from itertools import product
from pathlib import Path

try:
    from xkbcommon import xkb
except ImportError as error:
    sys.exit(f"Install python3-xkbcommon: {error}")

KLC = Path(__file__).resolve().parents[1] / "us-altgr-intl.klc"
DESCRIPTION = "English (intl., with AltGr dead keys)"
HEADER = [
    f'KBD usagintl "{DESCRIPTION}"',
    'COPYRIGHT "Copyright (c) 2026 us-altgr-intl.klc contributors"',
    'COMPANY "us-altgr-intl.klc contributors"',
    'LOCALENAME "en-US"',
    'LOCALEID "00000409"',
    "VERSION 1.0",
]

# The US scan-code rows are independent of the characters assigned to them.
US_ROWS = {
    0x02: "1 2 3 4 5 6 7 8 9 0 OEM_MINUS OEM_PLUS",
    0x10: "Q W E R T Y U I O P OEM_4 OEM_6",
    0x1E: "A S D F G H J K L OEM_1 OEM_7 OEM_3",
    0x2B: "OEM_5 Z X C V B N M OEM_COMMA OEM_PERIOD OEM_2",
    0x39: "SPACE",
    0x53: "DECIMAL",
    0x56: "OEM_102",
}
CTRL = {
    "OEM_4": "\x1b",
    "OEM_6": "\x1d",
    "OEM_5": "\x1c",
    "OEM_102": "\x1c",
    "SPACE": " ",
}


def check(condition, message):
    if not condition:
        sys.exit(f"FAIL: {message}")


def unicode_value(text):
    return f"{text!r} " + " ".join(f"U+{ord(c):04X}" for c in text)


def character(token):
    check(re.fullmatch(r"[a-fA-F0-9]{4}", token), f"invalid KLC character {token!r}")
    value = int(token, 16)
    check(not 0xD800 <= value <= 0xDFFF, f"unpaired surrogate {token}")
    return chr(value)


def read_sections():
    # Read bytes so universal newline handling cannot hide a stray LF.
    raw = KLC.read_bytes()
    check(raw.startswith(b"\xff\xfe"), "expected a UTF-16LE byte-order mark")
    text = raw.decode("utf-16")
    check(
        text.endswith("\r\n") and not re.search(r"\r(?!\n)|(?<!\r)\n", text),
        "expected CRLF throughout the KLC",
    )

    sections = {"header": []}
    tables = {}
    rows = sections["header"]
    tail = [
        "KEYNAME",
        "KEYNAME_EXT",
        "KEYNAME_DEAD",
        "DESCRIPTIONS",
        "LANGUAGENAMES",
        "ENDKBD",
    ]
    for line in text.split("\r\n"):
        content, _, comment = line.partition("//")
        content = content.strip()
        if not content:
            continue
        content = " ".join(content.split())
        if content.startswith("DEADKEY "):
            accent = character(content.split(maxsplit=1)[1])
            name = "dead_" + comment.strip()
            check(next(reversed(sections)) == "LAYOUT", f"misplaced {content}")
            check(accent not in tables, f"duplicate {content}")
            check(re.fullmatch(r"dead_[a-z]+", name), f"invalid {content} comment")
            rows = []
            tables[accent] = (name, rows)
        elif content in ["SHIFTSTATE", "LAYOUT", *tail]:
            check(content not in sections, f"duplicate {content}")
            rows = sections[content] = []
        else:
            rows.append(content)

    check(
        list(sections) == ["header", "SHIFTSTATE", "LAYOUT", *tail],
        f"sections: {list(sections)}",
    )
    check(
        sections["header"] == HEADER, f"unexpected KLC metadata: {sections['header']}"
    )
    check(
        sections["SHIFTSTATE"] == ["0", "1", "2", "6", "7"],
        "expected SHIFTSTATE 0 1 2 6 7",
    )
    check(sections["DESCRIPTIONS"] == [f"0409 {DESCRIPTION}"], "invalid DESCRIPTIONS")
    check(
        sections["LANGUAGENAMES"] == ["0409 English (United States)"],
        "invalid LANGUAGENAMES",
    )
    check(not sections["ENDKBD"], "content after ENDKBD")
    for section, count in [("KEYNAME", 51), ("KEYNAME_EXT", 22)]:
        codes = set()
        for row in sections[section]:
            check(
                re.fullmatch(r'[0-9a-fA-F]{2} ("[^"]+"|[^" ]+)', row),
                f"{section}: {row}",
            )
            code = int(row[:2], 16)
            check(code not in codes, f"{section}: duplicate {row[:2]}")
            codes.add(code)
        check(
            len(codes) == count, f"{section}: expected {count} names, got {len(codes)}"
        )
    check("38 AltGr" in sections["KEYNAME_EXT"], "missing extended AltGr name")
    return sections, tables


def read_dead_keys(tables, labels):
    names = {}
    pairs = {}
    for accent, (name, rows) in tables.items():
        check(name not in names.values(), f"duplicate {name}")
        names[accent] = name
        for row in rows:
            fields = row.split()
            check(len(fields) == 2, f"{name}: invalid pair {row}")
            base, result = map(character, fields)
            check(
                (accent, base) not in pairs,
                f"{name}: duplicate base {unicode_value(base)}",
            )
            pairs[accent, base] = result
        check(
            rows and rows[-1].split()[0] == "0020", f"{name}: Space (0020) must be last"
        )

    seen = set()
    display = {
        "doubleacute": "DOUBLE ACUTE",
        "abovering": "RING ABOVE",
        "belowdot": "DOT BELOW",
        "abovedot": "DOT ABOVE",
        "hook": "HOOK ABOVE",
    }
    for row in labels:
        code, _, label = row.partition(" ")
        accent = character(code)
        check(
            accent in names and accent not in seen,
            f"unknown or duplicate KEYNAME_DEAD {code}",
        )
        seen.add(accent)
        suffix = names[accent].removeprefix("dead_")
        check(
            label == f'"{display.get(suffix, suffix.upper())}"',
            f"invalid KEYNAME_DEAD {row}",
        )
    check(seen == names.keys() and len(seen) == 17, "expected 17 named DEADKEY tables")
    return names, pairs


def read_layout(rows, names):
    positions = {
        scan: vk
        for start, keys in US_ROWS.items()
        for scan, vk in enumerate(keys.split(), start)
    }
    layout = {}
    referenced = set()
    for row in rows:
        fields = row.split()
        check(len(fields) == 8, f"expected 8 LAYOUT columns: {row}")
        sc, vk, cap, *outputs = fields
        check(re.fullmatch(r"[0-9a-fA-F]{2}", sc), f"invalid scan code: {sc}")
        scan = int(sc, 16)
        check(
            positions.get(scan) == vk and scan not in layout,
            f"invalid or duplicate key: {sc} {vk}",
        )
        check(cap in {"0", "1", "4", "5"}, f"{vk}: unsupported Cap {cap}")

        # Keep dead keys as symbolic names: e.g. live slash and dead_stroke
        # share a character value but are different inputs to Compose.
        values = []
        for token in outputs:
            if token == "-1":
                values.append(None)
            elif len(token) == 1:
                values.append(token)
            elif token.endswith("@"):
                accent = character(token[:-1])
                check(accent in names, f"{vk}: undefined dead key {token}")
                referenced.add(accent)
                values.append(names[accent])
            else:
                values.append(character(token))
        check(
            values[2] == CTRL.get(vk),
            f"{vk}: expected Ctrl {CTRL.get(vk)!r}, got {values[2]!r}",
        )
        if vk == "DECIMAL":
            check(
                cap == "0" and values == [".", ".", None, None, None],
                "invalid DECIMAL row",
            )
        if vk == "SPACE":
            check(cap == "0" and values == [" "] * 5, "invalid SPACE row")
        layout[scan] = (vk, int(cap), values)
    check(
        layout.keys() == positions.keys(),
        f"missing scan codes: {positions.keys() - layout.keys()}",
    )
    check(referenced == names.keys(), "LAYOUT does not reference all 17 dead keys")
    return layout


def keyboard_state(keymap, caps, num, alt, shift):
    # Tap each lock, then hold Right Alt and Left Shift. A fresh state
    # prevents one combination's locks from leaking into the next.
    state = keymap.state_new()
    for enabled, code in [(caps, 66), (num, 77), (alt, 108), (shift, 50)]:
        if enabled:
            state.update_key(code, xkb.XKB_KEY_DOWN)
            if code in (66, 77):
                state.update_key(code, xkb.XKB_KEY_UP)
    return state


def check_keypad(state, num, shift, modifiers):
    # Physical Decimal versus Delete is distinct from the Windows DECIMAL
    # character row. Check both the keysym and the absence of text on Delete.
    code = 0x53 + 8
    symbol = xkb.keysym_get_name(state.key_get_one_sym(code))
    live = state.key_get_string(code)
    expected = ("KP_Decimal", ".") if num and not shift else ("KP_Delete", "")
    check(
        (symbol, live) == expected,
        f"keypad {modifiers}: {symbol} {live!r}, expected {expected}",
    )


def check_keyboard(layout):
    # Never inherit the host's XKB tree, user overrides or keyboard options.
    ctx = xkb.Context(no_default_includes=True, no_environment_names=True)
    ctx.include_path_append("usr/share/xkeyboard-config-2")
    keymap = ctx.keymap_new_from_names("evdev", "pc105", "us", "altgr-intl", "")
    # Expected (Fedora, Windows) results with both Caps Lock and Right Alt.
    differences = {
        ("S", 0): ("ẞ", "ß"),
        ("M", 0): ("Μ", "µ"),
        ("OEM_COMMA", 1): ("Ç", "ç"),
    }

    available = {}
    errors = []
    main_keys = {scan: row for scan, row in layout.items() if row[0] != "DECIMAL"}
    for caps, num in product((0, 1), repeat=2):
        matches = 0
        for alt, shift in product((0, 1), repeat=2):
            state = keyboard_state(keymap, caps, num, alt, shift)
            modifiers = f"Caps={caps} Num={num} AltGr={alt} Shift={shift}"
            if not caps:
                check_keypad(state, num, shift, modifiers)
            for scan, (vk, cap, values) in main_keys.items():
                # This offset applies only to these non-extended positions.
                code = scan + 8
                symbol = xkb.keysym_get_name(state.key_get_one_sym(code))
                live = state.key_get_string(code)
                if not caps:
                    available[symbol] = live
                linux = symbol if symbol.startswith("dead_") else live
                # Cap bit 0 swaps the ordinary pair; bit 2 swaps the AltGr
                # pair. The Ctrl column lies between the two pairs.
                swap = caps and bool(cap & (4 if alt else 1))
                windows = values[(3 if alt else 0) + (shift ^ swap)]
                known = differences.get((vk, shift)) if caps and alt else None
                matches += linux == windows
                detail = f"{vk} {modifiers}: Linux {linux!r}, KLC {windows!r}"
                if known and (linux, windows) != known:
                    errors.append(f"{detail}; expected {known}")
                elif known:
                    print(f"  Expected difference: {detail}")
                elif linux != windows:
                    errors.append(detail)
        print(f"Caps={caps} Num={num}: {matches}/196 matches")
        expected = 196 - len(differences) if caps else 196
        if matches != expected:
            errors.append(
                f"Caps={caps} Num={num}: expected {expected} matches, got {matches}"
            )
    check(not errors, "\n".join(errors))
    check(len(available) == 181, f"expected 181 distinct keysyms, got {len(available)}")
    print("Keypad: 8/8 states match (KP_Decimal only with Num Lock on and Shift off)")
    return available


def reachable(path, count, available, dead):
    # The pinned compiler emits canonical keysym names, resolving aliases
    # such as Ooblique / Oslash without conflating KP_1 with 1.
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    check(len(lines) == count, f"{path}: expected {count} rules, got {len(lines)}")
    rules = {}
    decoder = json.JSONDecoder()
    for line in lines:
        left, right = line.split(":", 1)
        seq = tuple(re.findall(r"<([^>]+)>", left))
        if seq[0] in dead and all(key in available for key in seq):
            # Decode the entire quoted result, ignoring the optional keysym.
            rules[seq] = decoder.raw_decode(right.lstrip())[0]
    return rules


def check_compose(available, names, pairs):
    dead = {name: accent for accent, name in names.items()}
    rules = reachable("full.compose", 5145, available, dead)
    excerpt = reachable("excerpt.compose", 1418, available, dead)
    check(rules == excerpt, "full and excerpted Compose rules disagree")
    counts = Counter((len(seq), len(out)) for seq, out in rules.items())
    check(
        counts == {(2, 1): 511, (2, 2): 4, (3, 1): 144, (3, 3): 16},
        f"Compose counts: {counts}",
    )
    print(f"Compose: {len(rules)} reachable sequences agree")

    expected = {}
    repeats = 0
    for seq, result in rules.items():
        if len(seq) != 2:
            continue
        first, second = seq
        if len(result.encode("utf-16-le")) != 2:
            print(
                f"  Multi-code-point pair: {first} + {second} → {unicode_value(result)}"
            )
            continue
        # Only now translate symbols to KLC characters, including self-pairs.
        if second in dead:
            check(
                first == second and result == dead[first], f"invalid repetition: {seq}"
            )
            repeats += 1
        base = dead.get(second, available[second])
        expected[dead[first], base] = result
    check(
        len(expected) == 511 and repeats == 17, "expected 494 live bases and 17 repeats"
    )
    print(
        f"Chained: {counts[3, 1]} single-code-point and {counts[3, 3]} multi-code-point results"
    )
    for order in [("dead_hook", "dead_circumflex"), ("dead_circumflex", "dead_hook")]:
        seq = (*order, "a")
        check(rules.get(seq) == "ẩ", f"expected {seq} → ẩ")
        print(f"  {' + '.join(seq)} → ẩ")

    errors = []
    for key in sorted(expected.keys() | pairs.keys()):
        accent, base = key
        label = f"{names[accent]} ({unicode_value(accent)}) + {unicode_value(base)}"
        if key not in pairs:
            errors.append(f"missing {label} → {unicode_value(expected[key])}")
        elif key not in expected:
            errors.append(f"extra {label} → {unicode_value(pairs[key])}")
        elif pairs[key] != expected[key]:
            errors.append(
                f"{label}: expected {unicode_value(expected[key])}, got {unicode_value(pairs[key])}"
            )
    check(not errors, "\n".join(errors))
    print(f"PASS: {len(pairs)} matching pairs across {len(names)} dead keys")


def main():
    print("libxkbcommon 1.13.1, Fedora 44 keyboard data")
    sections, tables = read_sections()
    names, pairs = read_dead_keys(tables, sections["KEYNAME_DEAD"])
    layout = read_layout(sections["LAYOUT"], names)
    available = check_keyboard(layout)
    check_compose(available, names, pairs)


if __name__ == "__main__":
    if not Path("full.compose").is_file():
        sys.exit("Run python3 tests/run.py to prepare the reference first.")
    try:
        main()
    except (OSError, ValueError, xkb.XKBError, xkb.XKBPathError) as error:
        sys.exit(f"FAIL: {error}")
