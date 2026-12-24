# Testing the keyboard layout on Windows

Use the committed [us-altgr-intl.klc](./us-altgr-intl.klc) as-is. The tables below
give **expected** results for the installed Windows layout. Record what you
observe in the [test report](#test-report).

## 1. Validate, build and install

- [ ] Install [Microsoft Keyboard Layout Creator (MSKLC) 1.4](https://www.microsoft.com/en-us/download/details.aspx?id=102134).
- [ ] Open `us-altgr-intl.klc` in MSKLC without converting or regenerating it.
- [ ] Under **Project → Properties**, verify the following values:
  - Name: `usagintl`
  - Description: `English (intl., with AltGr dead keys)`
  - Language: `English (United States)`
  - Company: `us-altgr-intl.klc contributors`
  - **Right Alt treated as Ctrl+Alt** is already checked.
- [ ] Select **Project → Validate Keyboard**. Save any warnings or errors.
      If validation fails, record the error and stop.
- [ ] Use **Project → Test Keyboard Layout** to try a few ordinary keys and dead keys.
- [ ] Select **Project → Build DLL and Setup Package**. Record any build warnings or errors.
- [ ] Run `setup.exe` from the generated output folder, keeping the other files alongside it.
- [ ] Use **Win+Space** to select **English (intl., with AltGr dead keys)**.
      If it isn't listed, check the keyboard options for English (United States)
      in Windows language settings.
- [ ] Sign out and back in or restart Windows. Confirm you can still select the
      layout and type `ä` with Right Alt+Q.

## 2. Basic typing

Run the remaining tests in **Notepad with the installed layout**. Start with
Caps Lock off. Use the physical **Right Alt** key for AltGr. Key names refer to
US keyboard positions. `+` means hold the keys together; `→` means release
them before pressing the next key or combination.

| Keys | Expected output |
|---|---|
| Q | `q` |
| Shift+Q | `Q` |
| AltGr+Q | `ä` |
| AltGr+Shift+Q | `Ä` |
| AltGr+R | `ë` |
| AltGr+V | `®` |
| AltGr+Shift+V | `™` |
| AltGr+P | `ö` |
| AltGr+K | `œ` |
| AltGr+X | `œ` |
| AltGr+S | `ß` |
| AltGr+M | `µ` |
| AltGr+Comma | `ç` |
| AltGr+Shift+Comma | `Ç` |

Check that each of these characters appears **immediately**, without pressing
Space or another key:

| Keys | Expected output |
|---|---|
| Apostrophe | `'` |
| Shift+Apostrophe | `"` |
| Grave (left of 1) | `` ` `` |
| Shift+Grave | `~` |
| Shift+6 | `^` |

## 3. Caps Lock and AltGr

Turn **Caps Lock on**. The reference column shows results from Fedora 44's
keyboard library (libxkbcommon 1.13.1). Use the Windows column to judge the test.

| Keys | Expected on Windows | Fedora library test |
|---|---|---|
| Q | `Q` | `Q` |
| Shift+Q | `q` | `q` |
| AltGr+Q | `Ä` | `Ä` |
| AltGr+Shift+Q | `ä` | `ä` |
| AltGr+S | `ß` | `ẞ` |
| AltGr+Shift+S | `§` | `§` |
| AltGr+M | `µ` (U+00B5, micro sign) | `Μ` (U+039C, Greek capital Mu) |
| AltGr+Shift+M | `±` | `±` |
| AltGr+Comma | `Ç` | `Ç` |
| AltGr+Shift+Comma | `ç` | `Ç` |

- [ ] Repeat the AltGr combinations above using **Left Ctrl+Left Alt** instead
      of Right Alt. Record any differences, including intercepted shortcuts.
- [ ] Turn **Caps Lock off** and repeat the comparison for AltGr+Q (`ä`) and
      AltGr+Shift+Q (`Ä`).

## 4. Dead keys

Keep Caps Lock off. The first combination should wait for the next input.
Check that the complete sequence produces only the indicated character.

| Sequence | Expected output |
|---|---|
| AltGr+Apostrophe → E | `é` |
| AltGr+Shift+Apostrophe → A | `ä` |
| AltGr+6 → A | `â` |
| AltGr+Shift+Minus → A | `ạ` |
| AltGr+7 → O | `ơ` |
| AltGr+Shift+/ → A | `ả` |
| AltGr+Shift+0 → A | `å` |
| AltGr+Shift+0 → Space | `°` (U+00B0) |
| AltGr+Apostrophe → Space | `'` (U+0027) |
| AltGr+Apostrophe → AltGr+Apostrophe | `´` (U+00B4) |
| AltGr+Apostrophe → Shift+V | `Ǘ` (U+01D7) |
| AltGr+6 → AltGr+A | `ấ` (U+1EA5) |

### Unsupported sequences

Record what Windows actually types for each sequence. These are observations,
not pass/fail checks. The layout doesn't implement chained dead keys or
multi-character dead-key results.

| Sequence | Fedora 44 X11 Compose reference | Observed on Windows |
|---|---|---|
| AltGr+Shift+/ → AltGr+6 → A | `ẩ` (U+1EA9) | |
| AltGr+6 → AltGr+Shift+/ → A | `ẩ` (U+1EA9) | |
| AltGr+Grave → AltGr+6 → Shift+A | `Ầ` (U+1EA6) | |
| AltGr+Grave → M | `m` + U+0300 (combining grave) | |
| AltGr+Apostrophe → J | `j` + U+0301 (combining acute) | |
| AltGr+Apostrophe → Q | No explicit mapping; fallback depends on the application | |

## 5. Numeric keypad Decimal

Use the **Decimal/Delete key on the numeric keypad**, not the period next to
Comma. Mark this section as skipped if you don't have a keypad. Use the
installed layout in Notepad; MSKLC's preview may handle keypad keys differently.

Before each test, type `abc` and place the cursor between `a` and `b` with
nothing selected. A period gives `a.bc`; Delete gives `ac`. Reset the text
and cursor between tests.

Check that Decimal alone inserts `.` with Num Lock on and deletes `b` with
Num Lock off. For the modified combinations, record what Windows does and
compare it with Fedora. The Fedora column is a reference, not a Windows
pass/fail requirement.

| Num Lock | Keys | Fedora 44 | Observed on Windows |
|---|---|---|---|
| On | Decimal | `.` | |
| On | Shift+Decimal | Delete | |
| On | AltGr+Decimal | `.` | |
| On | AltGr+Shift+Decimal | Delete | |
| Off | Decimal | Delete | |
| Off | Shift+Decimal | Delete | |
| Off | AltGr+Decimal | Delete | |
| Off | AltGr+Shift+Decimal | Delete | |

## 6. Other hardware and application compatibility

- [ ] **ISO keyboard:** Test the extra key between Left Shift and Z. It should
      produce `\` and, with Shift, `|`. Repeat with AltGr held: the results
      should stay the same. The regular backslash key should instead produce
      `¬` with AltGr and `¦` with AltGr+Shift.
- [ ] **Control characters:** In a terminal or input viewer that displays
      control characters, check Ctrl+[ (U+001B), Ctrl+Backslash (U+001C)
      and Ctrl+] (U+001D). Record shortcuts intercepted by the application.
- [ ] **Legacy combinations:** If testing Ctrl+Shift+2, Ctrl+Shift+6 and
      Ctrl+Shift+Minus, record whether they produce U+0000, U+001E and
      U+001F respectively. The current layout doesn't explicitly assign them.
- [ ] **Other applications:** Repeat AltGr+Q, AltGr+Shift+V, ordinary
      Apostrophe and AltGr+Apostrophe → E in a browser text field and a
      terminal. Compare with Notepad and note any application-specific behavior.

## Test report

Copy this section for each test run. Mark unavailable hardware or untested
cases as **skipped**. For a mismatch, include the application, exact keys,
Caps Lock and Num Lock states, expected output and actual output.

- Date and Git commit:
- Windows edition, version and build:
- MSKLC version:
- Keyboard model, ANSI or ISO, numeric keypad:
- Validation and build results, including warnings:
- Installation, layout switching and restart:
- Basic typing and punctuation:
- Caps Lock and Right Alt versus Ctrl+Alt:
- Dead keys and unsupported sequences:
- Numeric keypad Decimal with Num Lock on and off:
- ISO key and control characters:
- Applications tested and differences:
- Skipped checks:
- Overall result:
