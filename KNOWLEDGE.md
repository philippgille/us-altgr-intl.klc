# Knowledge base: Fedora `us(altgr-intl)` and Windows keyboard layouts

[us-altgr-intl.klc](./us-altgr-intl.klc) adapts Fedora 44's `us(altgr-intl)`
layout for the graphical editor in Microsoft Keyboard Layout Creator
(MSKLC) 1.4. Use **Right Alt** for AltGr. Without AltGr, apostrophe, quotation
mark, grave, tilde and circumflex type immediately. AltGr turns the first
four into dead keys. For circumflex, use AltGr+6; AltGr+Shift+6 types `¼`.

| What the comparison covers | Finding |
|---|---|
| Caps Lock off | All **196 assignments** match Fedora: 49 keys × Base, Shift, AltGr and Shift+AltGr. Keypad Decimal is separate. |
| Caps Lock on | **193 of 196** match. The Windows settings predict different results for AltGr+S, AltGr+M and AltGr+Shift+Comma. Physical tests on Fedora 44 KDE confirm the Fedora results for S, M and Comma, with and without Shift. |
| Dead keys | All **511 pairs** across 17 dead keys match Fedora's reachable two-key, single-code-point rules. Four pairs with longer results and 160 chained sequences fall outside the chosen MSKLC workflow. |

**Windows status:** These comparisons use the KLC source. Validation, building,
installation and typing with this layout on Windows are still unverified.
See the [Windows test plan](./test.md) for expected results and the
[tests](./README.md#testing) for the source comparison.

## Contents

- [Reference files and software](#reference-files-and-software)
  - [Extract the Fedora packages](#extract-the-fedora-packages)
- [KLFC conversion and limitations](#klfc-conversion-and-limitations)
  - [Compare the generated and customized files](#compare-the-generated-and-customized-files)
- [Keymap comparison](#keymap-comparison)
  - [Check the Fedora keyboard and Compose tables](#check-the-fedora-keyboard-and-compose-tables)
- [Caps Lock and the version-dependent sharp S](#caps-lock-and-the-version-dependent-sharp-s)
- [Compose tables and dead keys](#compose-tables-and-dead-keys)
- [Windows keyboard tables](#windows-keyboard-tables)
- [Microsoft Keyboard Layout Creator](#microsoft-keyboard-layout-creator)
  - [Extract the MSKLC help without installing](#extract-the-msklc-help-without-installing)
  - [Testing Windows in virt-manager on Fedora 44](#testing-windows-in-virt-manager-on-fedora-44)
- [Evidence from compiled layouts](#evidence-from-compiled-layouts)
- [Provenance and license sources](#provenance-and-license-sources)

## Reference files and software

Three independently versioned components contribute to the Linux results:

1. **`xkeyboard-config`** supplies the X Keyboard Extension (XKB) definitions.
   These describe physical key positions, groups, levels, modifiers and key
   types. A *keysym* is a symbolic key result, such as `a`, `adiaeresis`,
   `dead_acute` or `KP_Delete`. It need not be a printable character.
2. **`libxkbcommon`** compiles those definitions and processes keyboard state.
   Its case-conversion rules can change the resulting keysym even when the
   layout file is identical. It also has a separate Compose implementation.
3. **`libX11-common`** supplies the installed X11 Compose data used for this
   comparison. A Compose table maps sequences of keysyms to output strings
   and/or keysyms. Other input methods can use their own tables and algorithms.

### Fedora 44 reference

| Component | Version | What to look up |
|---|---|---|
| `xkeyboard-config` | 2.47-1.fc44 | [Keyboard definitions](./fedora/xkeyboard-config/us) from `/usr/share/xkeyboard-config-2/symbols/us`: `us(intl)` and its `us(altgr-intl)` overrides. |
| `libxkbcommon` | 1.13.1-2.fc44 | The engine that resolves the complete keymap, applies keyboard state and interprets Compose rules. |
| `libX11-common` | 1.8.13-3.fc44 | [Compose rules](./fedora/libX11/Compose) from `/usr/share/X11/locale/en_US.UTF-8/Compose` starting with the layout's 17 dead keys. |

For example, the keyboard definitions assign `dead_acute` to AltGr+Apostrophe.
The Compose table supplies `é` for the following `e` and a plain apostrophe
for Space. The [Fedora reference](./fedora/README.md) describes the scope
and attribution of both excerpts. Only the KLC file is needed for
[installation on Windows](./README.md#installation-on-windows).

### Extract the Fedora packages

The command examples use Bash on x86-64 Linux. Start in the repository
root. Keep the same shell so `repo` points to the checkout and all generated
files stay in a fresh working directory.

```bash
repo=$PWD
work=$(mktemp -d)
echo "$work"
```

`mktemp -d` creates a temporary directory. Download the three Fedora RPM
packages named in the loop below and the Linux KLFC ZIP from the [download links and SHA-256 checksums](./README.md#reference-versions-and-checksums)
into that directory, keeping the listed filenames. Run `cd "$work"` and
`sha256sum *.rpm klfc-linux-amd64-v1.5.7.zip`. Compare all four digests
before proceeding. If an updates mirror has rotated a package out, use the
same build from a Fedora archive and check its digest.

```bash
mkdir root
for rpm in xkeyboard-config-2.47-1.fc44.noarch.rpm \
           libX11-common-1.8.13-3.fc44.noarch.rpm \
           libxkbcommon-1.13.1-2.fc44.x86_64.rpm; do
    bsdtar -xf "$rpm" -C root || break
done
cmp root/usr/share/doc/xkeyboard-config/COPYING "$repo/fedora/xkeyboard-config/COPYING"
cmp root/usr/share/doc/libX11-common/COPYING "$repo/fedora/libX11/COPYING"
```

In `bsdtar`, `-x` extracts, `-f` specifies the archive and `-C` selects
the destination. Each `cmp` is silent on a byte-for-byte match. Stop if
extraction or comparison fails. To check the excerpts without overwriting
the checkout, create `fedora/xkeyboard-config` and `fedora/libX11` under
`$work`, then run the [excerpt commands](./fedora/README.md#reproduce-the-excerpts)
there with `share="$work/root/usr/share"`. Compare the two outputs with
their counterparts under `$repo/fedora` using `cmp`. The input checksums
matter because the XKB line ranges and the 17 Compose prefixes are specific
to these files.

### Upstream source map

| Question | Upstream files |
|---|---|
| Where is the US layout defined? | [xkeyboard-config repository](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config), [`symbols/us` at 2.47](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/symbols/us), [cgit copy at the same tag](https://cgit.freedesktop.org/xkeyboard-config/plain/symbols/us?h=xkeyboard-config-2.47) |
| How are physical keys and Right Alt defined? | [`keycodes/evdev`](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/keycodes/evdev), [`symbols/pc`](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/symbols/pc), [`symbols/level3`](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/symbols/level3) |
| How do modifiers select a level? | [`types/extra`](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/types/extra), [libxkbcommon key-type inference](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/src/xkbcomp/symbols.c), [state processing](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/src/state.c) |
| Where do case mappings come from? | [Keysym data](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/data/keysyms.yaml), [upstream keysym tests](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/test/keysym.c), [release notes](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/NEWS.md) |
| Where is keypad behavior defined? | [`symbols/keypad`](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/symbols/keypad), [`types/numpad`](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/types/numpad), [`symbols/kpdl` overrides](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/symbols/kpdl) |
| Where are compositions defined? | [libX11 1.8.13 `Compose.pre`](https://cgit.freedesktop.org/xorg/lib/libX11/plain/nls/en_US.UTF-8/Compose.pre?h=libX11-1.8.13), [locale directory](https://cgit.freedesktop.org/xorg/lib/libX11/tree/nls/en_US.UTF-8?h=libX11-1.8.13), [X.Org browsable table](https://www.x.org/releases/current/doc/libX11/i18n/compose/en_US.UTF-8.html), [Compose file syntax and lookup](https://www.x.org/releases/current/doc/man/man5/Compose.5.xhtml) |

`Compose.pre` is the upstream preprocessor input. The reference rules come
from the installed `Compose` file. Links to individual rules below point to
the local excerpt.

## KLFC conversion and limitations

[Keyboard Layout Files Creator (KLFC) 1.5.7](https://github.com/39aldo39/klfc/releases/tag/v1.5.7)
produces identical output from the `us` excerpt and the full Fedora file.
The warning `singleton keys are not supported in KLC` does not stop conversion.
The [conversion workflow](./README.md#steps-for-creating-the-windows-layout)
uses `us-altgr-intl.generated.klc` for this output to protect the customized
`us-altgr-intl.klc`.

| Feature | KLFC output | Project KLC |
|---|---|---|
| Key rows | 48 | 50, including Space and keypad Decimal |
| Modifier states | `0 1 6 7` | `0 1 2 6 7`, including Ctrl |
| Extra ISO backslash key | Same virtual key as regular Backslash | Separate `OEM_102` |
| Dead keys | 17 tables, 372 pairs | 17 tables, 511 pairs |
| Encoding | UTF-8 | Little-endian UTF-16 (UTF-16LE) with a byte-order mark (BOM) |

**Use KLFC for inspection, not for saving the customized layout.** Under a
UTF-8 Linux locale, reading the UTF-16LE file directly fails with
`hGetContents: invalid argument (invalid byte sequence)`. Reading a UTF-8
copy preserves the character columns, dead-key markers and all 511 pairs
in the parsed data, but already loses part of the numeric `Cap` field.

Re-export loses the AltGr Caps Lock setting on **22 keys** and omits
`LOCALENAME`, `KEYNAME`, `KEYNAME_EXT`, `KEYNAME_DEAD`, `DESCRIPTIONS` and
`LANGUAGENAMES`. It also drops trailing `-1` fields on Decimal, which does
not introduce a new assignment.

### Compare the generated and customized files

In `$work`, KLFC resolves `us(altgr-intl)` by looking for a file named
`us` in the current directory. Compare both inputs, then inspect a temporary
copy of the finished layout. The last export is deliberately lossy.

```bash
export LC_ALL=C.UTF-8
unzip -p klfc-linux-amd64-v1.5.7.zip klfc > klfc
chmod +x klfc
cp root/usr/share/xkeyboard-config-2/symbols/us us
./klfc --from-xkb 'us(altgr-intl)' --klc - > full.klc
cp "$repo/fedora/xkeyboard-config/us" us
./klfc --from-xkb 'us(altgr-intl)' --klc - > excerpt.klc
cmp full.klc excerpt.klc
sha256sum excerpt.klc

iconv -f UTF-16 -t UTF-8 "$repo/us-altgr-intl.klc" > checked.klc
./klfc --from-klc checked.klc > checked.json
./klfc --from-klc checked.klc --klc - > roundtrip.klc
```

`unzip -p` writes one member to standard output; `chmod +x` makes it
executable. `--from-xkb` selects an XKB variant, `--from-klc` reads a KLC
and `--klc -` writes KLC to standard output instead of the default JSON.
For `iconv`, `-f` selects the input encoding (use the BOM to determine byte
order) and `-t` the output encoding.

Both generated files should hash to
`fa90ed956c7bb1b31a83b04944ba5a1383fad3773870a6711e95cea7ff032afa`.
In `checked.json`, count 50 `keys` and 511 `stringMap` pairs across 17
`customDeadKeys`. Compare the third field of the `Q` and `OEM_COMMA` rows
in `checked.klc` and `roundtrip.klc` to see both forms of flag loss below.

### Why the round-trip loses information

The [1.5.7 parser](https://github.com/39aldo39/klfc/blob/v1.5.7/src/KlcParse.hs#L79-L152)
uses `testBit 0` for Caps Lock. The [exporter](https://github.com/39aldo39/klfc/blob/v1.5.7/src/Klc.hs#L63-L78)
stores a Boolean and prints its numeric value. Thus only bit `0x01`
survives. The parser also consumes some sections without preserving their
contents; see [dead pairs, key names and descriptions](https://github.com/39aldo39/klfc/blob/v1.5.7/src/KlcParse.hs#L178-L211)
and [the sections the exporter writes](https://github.com/39aldo39/klfc/blob/v1.5.7/src/Klc.hs#L128-L152).

| Cap before | Cap after | Keys |
|---:|---:|---|
| 5 | 1 | Q W E R T Y U I O P A D F G H J K L Z X N (21) |
| 4 | 0 | Comma (1) |
| 1 | 1 | S C V B M (5) |
| 0 | 0 | Remaining 23 rows |

The 196-assignment check with Caps Lock off cannot detect any of these bit
losses. Nor can successful parsing establish that MSKLC accepts the metadata.

### Why the dead-key tables differ from KLFC output

Two identifiers differ in both the layout references and the corresponding
tables:

| Dead key | Generated | Customized | Relevant distinction |
|---|---|---|---|
| Dot below | `0803@` | `0323@` | U+0323 is COMBINING DOT BELOW. U+0803 is a different character. |
| Ring above | `02da@` | `00b0@` | U+02DA RING ABOVE and U+00B0 DEGREE SIGN are distinct. [Space and repetition](#space-repetition-and-live-characters) return the degree sign. |

Matching the tables by *dead-key identity* rather than numeric identifier
shows that the KLC keeps 354 of KLFC's 372 pairs and adds 157 from Compose,
for **511 pairs**. The other 18 generated pairs require these unreachable inputs:

| Table | Inputs not directly assigned in the four tested levels |
|---|---|
| Stroke | `≥ ≤ ɩ ȷ` |
| Caron | `Ʒ ʒ` |
| Hook above | `Ă ă Â â Ê ê Ô ô Ơ ơ Ư ư` |

For example, `â` is obtainable as the **result** of circumflex followed by
`a`, but there is no single key level that supplies `â` as the **input** to
a pending hook. A pair `â → ẩ` in the hook table does not give the engine
an intermediate state for hook followed by circumflex.

## Keymap comparison

### Inheritance and physical keys

In the [keyboard definitions](./fedora/xkeyboard-config/us), `us(intl)`
defines the base international layout. `us(altgr-intl)` includes it,
overrides selected positions and includes `level3(ralt_switch)`.
Right Alt (AltGr, Alt Graphic) acts as `ISO_Level3_Shift` here. Ordinary
Ctrl+Alt is not the definition of that XKB modifier.

The four levels are Base, Shift, AltGr and Shift+AltGr. For example:

| Position | Base / Shift | AltGr / Shift+AltGr | Origin |
|---|---|---|---|
| `AD01` | q / Q | ä / Ä | Inherited |
| `AD04` | r / R | ë / Ë | Replaces ® / ™ |
| `AB04` | v / V | ® / ™ | Replaces v / V |
| `AC04` | f / F | f / F | Replaces ë / Ë |
| `AC08` and `AB02` | k / K and x / X | œ / Œ on both | K inherited, X overridden |
| `AC11` | apostrophe / quotation mark | dead acute / dead diaeresis | Places live punctuation on the first two levels |
| `AE06` | 6 / ^ | dead circumflex / ¼ | Live and dead circumflex are different keysyms |

The duplicate F, G, H and K/X assignments are present in the resolved XKB
layout. The ordinary grave, tilde, apostrophe, quotation mark and circumflex
are live characters, distinct from their AltGr dead keys.

### Coverage and results

The Fedora reference is the resolved `us(altgr-intl)` keymap with `evdev`
rules, the `pc105` model and no extra options. The `us` excerpt alone does
not define the key types, modifier behavior or common PC keys. The library
comparison covers all 16 combinations of Caps Lock, Num Lock, Right Alt and
Left Shift using simulated key events.

For these 50 non-extended positions, the evdev XKB keycode equals the KLC
scan code interpreted as hexadecimal plus eight. This correspondence does
not generalize to all Windows keys. Live keys are compared by output text,
dead keys by keysym. The `DEADKEY` header comments relate KLC identifiers
to `dead_*` names; the comments themselves have no effect on compilation.

Excluding keypad Decimal leaves 49 keys: 47 main US printable keys, the
extra ISO key and Space. All **49** match on each of the four levels with
Caps Lock off. The 196 assignments supply **181 distinct keysyms**, including
the 17 dead keys. With Caps Lock on, **193/196** match. Num Lock has no
effect on these 49 keys.

The KLC has 50 distinct scan codes and 50 distinct virtual keys.
The sets of dead-key identifiers referenced in `LAYOUT`, defined by `DEADKEY`
and named in `KEYNAME_DEAD` are equal. No table contains a duplicate base
entry. These checks cover source structure, not the behavior of a compiler.

### Check the Fedora keyboard and Compose tables

For a physical check, select **English (intl., with AltGr dead keys)** in
Fedora 44 KDE. In a text editor, press Right Alt with M, Shift+M, S, Shift+S,
Comma and Shift+Comma, in that order. With Caps Lock **off**, expect
`µ ± ß § ç Ç`; with it **on**, expect `Μ ± ẞ § Ç Ç`. Shift still selects
`±` and `§` because neither symbol has an uppercase form.

To compile both Compose tables, use the [extracted packages](#extract-the-fedora-packages)
and run in `$work` on Fedora 44 with `libxkbcommon-utils` 1.13.1 installed.
`LD_LIBRARY_PATH` selects the extracted engine for
each command. `--locale` sets the Compose locale; the explicit file paths
avoid loading user overrides. Compiling both files also resolves keysym
aliases before comparison.

```bash
(
    export LD_LIBRARY_PATH="$work/root/usr/lib64"
    xkbcli compile-compose --locale en_US.UTF-8 root/usr/share/X11/locale/en_US.UTF-8/Compose > full.compose
    xkbcli compile-compose --locale en_US.UTF-8 "$repo/fedora/libX11/Compose" > excerpt.compose
)
```

`wc -l full.compose excerpt.compose` counts the compiled rules (`-l` counts
lines). Expect 5,145 and 1,418 respectively. Both contain the same
[675 reachable sequences](#what-the-counts-mean). The [tests](./README.md#testing)
compile both tables and compare those sequences against the keymap and the KLC.

## Caps Lock and the version-dependent sharp S

### Two stages of XKB capitalization

An XKB key type selects a level and determines which modifiers it consumes.
If Lock remains active and unconsumed, libxkbcommon can capitalize the
selected symbol. Looking only at the four symbols in `symbols/us` misses
that second operation.

| Key | Type in the reference keymap | Effect with AltGr and Caps Lock |
|---|---|---|
| Q | `FOUR_LEVEL_ALPHABETIC` | Lock selects level 4 instead of 3; Shift+Lock selects 3 instead of 4. Lock is consumed. |
| S, M | `FOUR_LEVEL_SEMIALPHABETIC` | Level 3 or 4 stays selected. `preserve` leaves Lock available for case conversion. `§` and `±` have no uppercase counterpart. |
| Comma | `FOUR_LEVEL` | Base and Shift are punctuation. This type selects levels using Shift and LevelThree, leaving Lock available to capitalize both `ç` and `Ç` to `Ç`. |

See the [type definitions](https://gitlab.freedesktop.org/xkeyboard-config/xkeyboard-config/-/raw/xkeyboard-config-2.47/types/extra)
and [libxkbcommon's state implementation](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/src/state.c).

### Fedora KDE, library versions and Windows predictions

Caps Lock is **on** in every row. The library columns use the same Fedora
keymap data with simulated Right Alt. The KDE column records physical typing
on Fedora 44. All six combinations tested on KDE match libxkbcommon 1.13.1.

| Keys | libxkbcommon 1.7.0 | Fedora 1.13.1 | Fedora 44 KDE | Windows (expected) |
|---|---|---|---|---|
| AltGr+Q | Ä | Ä | — | Ä |
| AltGr+Shift+Q | ä | ä | — | ä |
| AltGr+S | ß | **ẞ** | **ẞ** | **ß** |
| AltGr+Shift+S | § | § | § | § |
| AltGr+M | Μ | **Μ** | **Μ** | **µ** |
| AltGr+Shift+M | ± | ± | ± | ± |
| AltGr+Comma | Ç | Ç | Ç | Ç |
| AltGr+Shift+Comma | Ç | **Ç** | **Ç** | **ç** |

- `ß` is U+00DF; `ẞ` is U+1E9E. The [1.8.0 release notes, 4 February 2025](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/NEWS.md#L838-L878)
  explicitly record the added `ssharp` → `U1E9E` mapping for Caps Lock. The
  notes describe it as an exception to the usual Unicode case mappings.
- `µ` is U+00B5 MICRO SIGN, not `μ` U+03BC GREEK SMALL LETTER MU.
  The capital is `Μ` U+039C GREEK CAPITAL LETTER MU, visually similar to
  `M` U+004D LATIN CAPITAL LETTER M.
- The sharp S mapping explains why libxkbcommon 1.7.0 gives two differences
  from the Windows model and 1.13.1 gives three with the same keymap.

Other Linux applications can handle case conversion differently. For example,
[GTK 4's Wayland backend](https://github.com/GNOME/gtk/blob/4.22.5/gdk/wayland/gdkseat-wayland.c)
uses libxkbcommon, while [its X11 backend](https://github.com/GNOME/gtk/blob/4.22.5/gdk/x11/gdkkeys-x11.c)
can apply [GDK's own case conversion](https://github.com/GNOME/gtk/blob/4.22.5/gdk/gdkkeys.c).
The Latin-1 ranges in that conversion do not uppercase `µ` and `ß` in the
same way. [libX11's `XConvertCase`](https://gitlab.freedesktop.org/xorg/lib/libx11/-/raw/libX11-1.8.13/src/KeyBind.c)
is another implementation.

### What the KLC Cap bits can express

Microsoft's [`kbd.h`](https://github.com/microsoft/win32metadata/blob/0a23c13af1db90043d98f5824f42802332ff113e/generation/WinSDK/RecompiledIdlHeaders/um/kbd.h#L345-L375)
defines `CAPLOK = 0x01`, `SGCAPS = 0x02` and `CAPLOKALTGR = 0x04`.
`SGCAPS` is a separate Swiss-German Caps Lock mechanism, not used here.
For the ordinary four columns, `CAPLOK` swaps Base and Shift, and
`CAPLOKALTGR` swaps AltGr and Shift+AltGr when Caps Lock is on.

| Cap | Ordinary pair swaps | AltGr pair swaps | Rows |
|---:|:---:|:---:|---:|
| 0 | No | No | 23 |
| 1 | Yes | No | 5 |
| 4 | No | Yes | 1 |
| 5 | Yes | Yes | 21 |

For the tested states, the model selected the pair according to Right Alt,
then inverted the physical Shift state if Caps Lock and the corresponding
bit were both set. It did not uppercase the resulting character separately.

| Key | Fedora target, AltGr / Shift+AltGr with Caps | KLC `Cap` and expected result | Effect of toggling `0x04` |
|---|---|---|---|
| S | ẞ / § | `1`: ß / § | `5`: § / ß |
| M | Μ / ± | `1`: µ / ± | `5`: ± / µ |
| Comma | Ç / Ç | `4`: Ç / ç | `0`: ç / Ç |

Neither `ẞ` nor `Μ` occurs in the corresponding pair. Swapping the pair
cannot produce a third character. For Comma, swapping changes which of the
two combinations differs; it cannot make both return `Ç`.

Corroboration: [KbdEdit's Caps Lock description](https://www.kbdedit.com/manual/high_level_caps_lock.html),
[keyboard terminology](https://kbdlayout.info/terminology),
[Microsoft's US-International display](https://learn.microsoft.com/en-us/globalization/keyboards/kbdusx),
[its modifier-state data](https://learn.microsoft.com/en-us/globalization/keyboards/kbdusx.html)
and [the reconstructed US-International KLC](https://kbdlayout.info/KBDUSX/download/klc).
The stock US-International layout uses the same Cap values on Q, S, M and
Comma. Its Shift+AltGr+M assignment differs from this project's.

## Compose tables and dead keys

### What the counts mean

| Rules | Scope |
|---:|---|
| 5,145 | All rules in Fedora's installed `en_US.UTF-8/Compose`. |
| 1,418 | The [repository excerpt](./fedora/libX11/Compose): the **first** input is one of the layout's 17 dead keys. |
| 675 | Reachable from the 49 main keys: **every** input belongs to the 181 directly available keysyms with Caps Lock off. |
| 511 | Implemented in the KLC: reachable pairs with a single result that fits in one UTF-16 code unit. |

Only the first keysym determines which rules go into the excerpt. Reachability
is a property of the layout, not a second extraction step. It includes Space
and repeated dead keys but excludes the separate Compose key (`Multi_key`),
keypad-specific symbols and inputs that would themselves require composition.

**Compare keysyms by value.** The layout uses [`Oslash`](./fedora/xkeyboard-config/us)
for `Ø`, while Compose uses its alias [`Ooblique`](./fedora/libX11/Compose). Matching
names literally would miss acute + `Ø` → `Ǿ`. Matching only the rendered
text would wrongly conflate `KP_1` with `1`. The
[libxkbcommon Compose interface](https://github.com/xkbcommon/libxkbcommon/blob/xkbcommon-1.13.1/include/xkbcommon/xkbcommon-compose.h)
distinguishes the input keysyms, result keysym and result string. A valid
multi-code-point result need not have a result keysym.

Of the 910 two-input rules in the excerpt, 515 are reachable. The full
breakdown of reachable rules is:

| Input sequence | Output length in Unicode code points | Sequences | KLC pairs |
|---|---:|---:|---:|
| Dead key + live input | 1 | 494 | 494 |
| Same dead key twice | 1 | 17 | 17 |
| Dead key + live input | 2 | 4 | 0 |
| Two dead keys + live input | 1 | 144 | 0 |
| Two dead keys + live input | 3 | 16 | 0 |
| **Total** | | **675** | **511** |

For the two-input, single-result subset, the check converted the second
keysym to its live character or, for repetition, the KLC dead-key identifier.
It compared `(dead key, base, result)` triples in both directions. **Zero
missing, zero extra, zero differing results.** All single-code-point results
in this subset also fit in one UTF-16 code unit. That equivalence does not
hold for Unicode in general.

These are counts of explicit rules, not distinct output characters or all
possible application behaviors. The 160 longer sequences yielded 134 distinct
strings. Of those, 92 were absent from both the ordinary outputs and the
two-input results: 76 single-code-point results and 16 longer strings.

### Table inventory

All key positions in this table include AltGr. `Shift+` means Shift is held
as well. Search the decoded [KLC file](./us-altgr-intl.klc) for `DEADKEY`
followed by the hexadecimal identifier, for example `DEADKEY 0060`.

| XKB keysym | Position with AltGr | KLC identifier | Pairs |
|---|---|---|---:|
| `dead_grave` | Backquote | `0060` | 22 |
| `dead_tilde` | Shift+Backquote | `007e` | 27 |
| `dead_doubleacute` | Shift+2 | `02dd` | 6 |
| `dead_macron` | Shift+3 | `00af` | 30 |
| `dead_cedilla` | Shift+5 | `00b8` | 24 |
| `dead_circumflex` | 6 | `005e` | 50 |
| `dead_horn` | 7 | `031b` | 10 |
| `dead_ogonek` | 8 | `02db` | 12 |
| `dead_breve` | Shift+9 | `02d8` | 16 |
| `dead_abovering` | Shift+0 | `00b0` | 10 |
| `dead_belowdot` | Shift+Minus | `0323` | 43 |
| `dead_acute` | Apostrophe | `00b4` | 50 |
| `dead_diaeresis` | Shift+Apostrophe | `00a8` | 26 |
| `dead_stroke` | Shift+B | `002f` | 42 |
| `dead_abovedot` | Period | `02d9` | 45 |
| `dead_caron` | Shift+Period | `02c7` | 54 |
| `dead_hook` | Shift+Slash | `0309` | 44 |

### Space, repetition and live characters

Every table ends with its Space rule, following [MSKLC's validation guidance](#klc-metadata-and-validation-criteria).
Repetition returns the identifier itself in all 17 tables. Space gives the same result in 15.

| Dead key | Then Space | Repeat dead key |
|---|---|---|
| Acute | `'` U+0027 APOSTROPHE | `´` U+00B4 ACUTE ACCENT |
| Diaeresis | `"` U+0022 QUOTATION MARK | `¨` U+00A8 DIAERESIS |
| Ring above | `°` U+00B0 | `°` U+00B0 |
| Horn | U+031B | U+031B |
| Dot below | U+0323 | U+0323 |
| Hook above | U+0309 | U+0309 |

The last three results are combining marks **alone**. A dotted circle
sometimes shown by a renderer is not an additional output character.

Five identifiers also occur as live characters: grave, tilde, circumflex,
degree sign and slash. XKB distinguishes a dead keysym from a live keysym
even if both correspond to the same KLC identifier. Feeding sequences to
the reference Compose engine produced:

| Sequence | Engine result |
|---|---|
| `dead_stroke` → `dead_stroke` | Composed `/` |
| `dead_stroke` → `slash` | Cancelled |
| `dead_abovering` → `dead_abovering` | Composed `°` |
| `dead_abovering` → `degree` | Cancelled |

The KLC pair comparison encodes repetition with a character value. It does
not establish what an installed Windows layout does when the second physical
key is the corresponding live character.

### Unusual explicit rules

[Acute + `V` and `v`](./fedora/libX11/Compose) produce `Ǘ`
(U+01D7) and `ǘ` (U+01D8). These are letters **U** with diaeresis and acute.
The rules come from the “French-Dvorak Bépo compositions” block of the full
Compose table. The compiled Compose engine also returns `Ǘ` for acute + `V`.

There are several paths to `Ǘ`: acute + `V`, acute + `Ü`, diaeresis + `Ú`
and acute + dead diaeresis + `U`. The first three are pairs in the KLC;
the fourth is a chain. A missing sequence therefore
does not necessarily imply a missing character.

### Multiple output code points versus multiple pending accents

These are independent dimensions. The four reachable **two-input** rules
with longer results in [Compose](./fedora/libX11/Compose) are:

| Compose rule | Result | Code points |
|---|---|---|
| Acute → J | J́ | U+004A U+0301 |
| Acute → j | j́ | U+006A U+0301 |
| Grave → m | m̀ | U+006D U+0300 |
| Grave → M | M̀ | U+004D U+0300 |

Unicode Normalization Form C (NFC) left each result as two code points.
By contrast, the following **three-input** sequences have single-code-point
results. The reference engine reported `composing`, `composing`, `composed`
for each:

| Keysyms | Physical sequence on this layout | Result |
|---|---|---|
| `dead_hook` → `dead_circumflex` → `a` | AltGr+Shift+/ → AltGr+6 → a | ẩ U+1EA9 |
| `dead_circumflex` → `dead_hook` → `a` | AltGr+6 → AltGr+Shift+/ → a | ẩ U+1EA9 |
| `dead_grave` → `dead_circumflex` → `A` | AltGr+Backquote → AltGr+6 → Shift+A | Ầ U+1EA6 |

The two orders for `ẩ` are separate explicit rules in [Compose](./fedora/libX11/Compose).
Both orders also occur in the table for `Ầ`. Order independence is not a
general rule. For example, `dead_acute` → `dead_tilde` → `a` yields
U+0061 U+0303 U+0301, one of the 16 three-code-point results.

An already accented **live** input can work without a chain. Circumflex
followed by AltGr+A supplies `dead_circumflex` then `aacute` and produces
[`ấ` (U+1EA5)](./fedora/libX11/Compose). That is different from pressing two
dead keys and then `a`.

### What cancellation means

`dead_acute` → `q` had no explicit rule and returned `XKB_COMPOSE_CANCELLED`
with no composed string. The [libxkbcommon Compose documentation](https://xkbcommon.org/doc/current/group__compose.html)
distinguishes the state-machine result from the caller's handling of the
cancelling keystroke. Cancellation alone does not predict visible text.

The following distinctions come from source inspection, not desktop tests:

- [GTK 4.22.5 composition](https://github.com/GNOME/gtk/blob/4.22.5/gtk/gtkcomposetable.c)
  and [its simple input context](https://github.com/GNOME/gtk/blob/4.22.5/gtk/gtkimcontextsimple.c)
  can append combining marks in reverse dead-key order and normalize the
  result without requiring one code point. This path can yield `q` + U+0301.
- [GTK 3.24.52 composition](https://github.com/GNOME/gtk/blob/3.24.52/gtk/gtkcomposetable.c)
  and [fallback](https://github.com/GNOME/gtk/blob/3.24.52/gtk/gtkimcontextsimple.c),
  and the [Intelligent Input Bus (IBus) 1.5.34 composition](https://github.com/ibus/ibus/blob/1.5.34/src/ibuscomposetable.c)
  and [simple engine](https://github.com/ibus/ibus/blob/1.5.34/src/ibusenginesimple.c)
  have single-character normalization paths and can fall back to `´q`.
- GTK has [built-in Compose data](https://github.com/GNOME/gtk/tree/4.22.5/gtk/compose).
  [GNOME Shell's input-source selection](https://github.com/GNOME/gnome-shell/blob/50.6/js/ui/status/keyboard.js),
  [its input-method integration](https://github.com/GNOME/gnome-shell/blob/50.6/js/misc/inputMethod.js)
  and [GTK's module selection](https://github.com/GNOME/gtk/blob/4.22.5/gtk/gtkimmodule.c)
  explain why an XKB layout name alone does not identify the active Compose
  implementation, user overrides or application fallback.

## Windows keyboard tables

### Reading the KLC file

`SHIFTSTATE` gives the numeric states in column order. In
`LAYOUT`, `SC` is a hexadecimal scan code, `VK` a Windows
virtual key and `Cap` a bit mask. A single literal such as `a` or `2`
represents that character, `0020` is hexadecimal U+0020, `-1` is unassigned,
and `0323@` marks a dead key identified by U+0323. `cdk:` occurs in comments.

| State | Modifier bits | Present in KLC |
|---:|---|:---:|
| 0 | None | Yes |
| 1 | Shift | Yes |
| 2 | Ctrl | Yes |
| 3 | Shift + Ctrl | No |
| 4 | Alt | No |
| 5 | Shift + Alt | No |
| 6 | Ctrl + Alt (AltGr) | Yes |
| 7 | Shift + Ctrl + Alt | Yes |

The numeric state is not the zero-based index of its column. For example,
state 6 is the fourth output column here. See Michael Kaplan's
[shift-state article, 10 April 2006](https://archives.miloush.net/michkap/archive/2006/04/10/570570.html)
and KLFC's [Windows modifier conversion](https://github.com/39aldo39/klfc/blob/v1.5.7/src/Lookup/Windows.hs#L37-L65).

### Right Alt, Ctrl+Alt and `ATTRIBUTES`

Three independent pieces of data have similar names:

- `KEYNAME_EXT` entry `38 AltGr` is a display name.
- `CAPLOKALTGR` is the per-key Caps Lock bit `0x04`.
- `KLLF_ALTGR` is the layout-wide flag `0x0001` in the low word of
  [`KBDTABLES.fLocaleFlags`](https://github.com/microsoft/win32metadata/blob/0a23c13af1db90043d98f5824f42802332ff113e/generation/WinSDK/RecompiledIdlHeaders/um/kbd.h#L494-L511).

The source declares states 6 and 7 but has no `ATTRIBUTES` section.
Microsoft's bundled MSKLC 1.4 help, **Properties Dialog** (`Properties.htm`),
describes “Right Alt treated as Ctrl+Alt”:

> Note that if you have any AltGr keystrokes defined, this option will be checked and disabled (because it will automatically be used).

This documents the graphical editor's behavior. It does not specify how
every standalone compiler invocation handles absent attributes. A KLC
reconstructed from a dynamic-link library (DLL) can contain `ATTRIBUTES ALTGR` because the flag
exists in the compiled data; that does not establish how the original source
spelled it. The [compiled examples below](#evidence-from-compiled-layouts)
provide independent evidence.

Microsoft's [`kbd.h` modifier discussion](https://github.com/microsoft/win32metadata/blob/0a23c13af1db90043d98f5824f42802332ff113e/generation/WinSDK/RecompiledIdlHeaders/um/kbd.h#L124-L139)
describes the Ctrl+Alt translation. [Microsoft Terminal's input processing](https://github.com/microsoft/terminal/blob/105bb39c99541ebe0e3a52ba4e8815b6d2bac2b9/src/terminal/input/terminalInput.cpp#L364-L393)
discusses the Left Ctrl + Right Alt events. [Mozilla bug 900750, comment 2](https://bugzilla.mozilla.org/show_bug.cgi?id=900750#c2)
is an implementation discussion, not a compiler specification. Raymond Chen's
[29 March 2004 article](https://devblogs.microsoft.com/oldnewthing/20040329-00/?p=40003)
explains how Ctrl+Alt shortcuts can conflict with AltGr. Equal layout-column
selection does not imply identical event handling by applications.

### Ctrl and Ctrl+Shift

The [Microsoft US driver sample](https://github.com/microsoft/Windows-driver-samples/blob/bc620750290b6bd463a8168ade5e54255ab9cac7/input/layout/kbdus/kbdus.c#L245-L268)
and the [US layout reconstructed from `kbdus.dll`](https://kbdlayout.info/KBDUS/download/klc)
agree on these assignments:

| Input | US table result | Project KLC |
|---|---|---|
| Ctrl+[ | U+001B Escape | Same (`OEM_4`) |
| Ctrl+] | U+001D Group Separator | Same (`OEM_6`) |
| Ctrl+Backslash | U+001C File Separator | Same (`OEM_5`) |
| Ctrl+ISO Backslash | U+001C File Separator | Same (`OEM_102`) |
| Ctrl+Space | U+0020 Space | Same (`SPACE`) |
| Ctrl+Shift+2 | U+0000 Null | State 3 absent |
| Ctrl+Shift+6 | U+001E Record Separator | State 3 absent |
| Ctrl+Shift+Minus | U+001F Unit Separator | State 3 absent |

`0000` is a character value, distinct from `-1`. The missing state is a
table-level difference. It does not prove a shortcut or terminal fails.
MSKLC's **Avoiding the Ctrl Shift State** (`Ctrl.htm`) describes applications
handling key-down events before character translation and Windows synthesizing
control characters for unmapped A–Z keys. It also discusses legacy terminal
assignments. Kaplan covered [automatically supplied keys, 27 October 2008](https://archives.miloush.net/michkap/archive/2008/10/27/9018025.html)
and [control-character synthesis, 4 November 2008](https://archives.miloush.net/michkap/archive/2008/11/04/9037027.html).
In particular, KbdUTool supplies ordinary Backspace, Esc, Return, Cancel and
Tab entries; counting only explicitly written KLC rows misses that distinction.

### ISO key and extended names

The US ANSI-style [preview](./fedora-us-altgr-intl.png) lacks the extra
physical position next to Left Shift found on ISO keyboards. The XKB key
`LSGT` is defined regardless of whether that hardware key is present.

| Position | Scan code | Generated VK | Customized VK | Base / Shift | AltGr / Shift+AltGr |
|---|---|---|---|---|---|
| `BKSL` | `2b` | `OEM_5` | `OEM_5` | Backslash / vertical bar | ¬ / ¦ |
| `LSGT` | `56` | `OEM_5` | `OEM_102` | Backslash / vertical bar | Backslash / vertical bar |

The generated file used the same virtual key twice. The customized file
distinguishes the two positions. A key-name string does not perform that
mapping.

In [Microsoft's US sample, `aKeyNames` and `aKeyNamesExt`](https://github.com/microsoft/Windows-driver-samples/blob/bc620750290b6bd463a8168ade5e54255ab9cac7/input/layout/kbdus/kbdus.c#L295-L382),
the ordinary names go from `0x54` to `0x57` with no `0x56`. The source
explains that printable keys are normally named by their characters. The
extended table separately has `0x56 Help`, just like `KEYNAME_EXT` in the KLC. The
reconstructed US layout also lacks a plain `56` name. Thus `KEYNAME_EXT 56`
does not name the non-extended ISO position, and neither reference contains
an explicit ordinary backslash label. The name shown by the MSKLC tester
for this project is unverified. See also
[`GetKeyNameTextW`](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getkeynametextw).

### Keypad Decimal

The keypad row is `53 DECIMAL 0 002e 002e -1 -1 -1`. The two
periods agree with Microsoft's [`VK_DECIMAL` character table](https://github.com/microsoft/Windows-driver-samples/blob/bc620750290b6bd463a8168ade5e54255ab9cac7/input/layout/kbdus/kbdus.c#L227-L244).
Whether the physical keypad position selects Decimal or Delete is a separate
step from translating `VK_DECIMAL` to text.

Fedora's default PC keymap uses `KPDL` with `KP_Delete` and `KP_Decimal`.
`KPPT` is a different key. Measured with Caps Lock off:

| Num Lock | Shift | Without AltGr | With AltGr |
|---|---|---|---|
| Off | Off | `KP_Delete` | `KP_Delete` |
| Off | On | `KP_Delete` | `KP_Delete` |
| On | Off | `KP_Decimal` → `.` | `KP_Decimal` → `.` |
| On | On | `KP_Delete` | `KP_Delete` |

`KP_Delete` returns no text in the reference keymap. `kpdl:` options can change
the keymap. Applications can also handle numeric input separately. The KLC
has no explicit AltGr result on Decimal; the installed Windows behavior for
that combination is unknown. MSKLC's **Testing Keyboard Layouts Dialog**
(`Test.htm`) specifically mentions numeric keypad limitations in the tester.
This is why the four-column comparison covers 49 positions, not 50. The
[keypad tests](./test.md#5-numeric-keypad-decimal) cover all eight combinations
on the installed layout. For modified keys, the Fedora results are comparison
data rather than Windows pass/fail criteria.

### Limits of an ordinary dead-key result

The project prioritizes editing and building with MSKLC's graphical editor.
It uses ordinary `@` references in `LAYOUT`, but no `@` **results** in
`DEADKEY`. Each of the 511 pairs ends in a character, including a repeated
dead key. None starts another pending accent.

In [Microsoft's `DEADKEY` structure](https://github.com/microsoft/win32metadata/blob/0a23c13af1db90043d98f5824f42802332ff113e/generation/WinSDK/RecompiledIdlHeaders/um/kbd.h#L428-L445),
`dwBoth` contains the base and accent, `wchComposed` is one `WCHAR` (one
UTF-16 code unit), and `uFlags` can include `DKF_DEAD`. A single ordinary
result cannot hold a base letter followed by a combining mark. Even one
Unicode code point outside the Basic Multilingual Plane needs two UTF-16
code units. A KLC `LIGATURE` is a different facility for multiple code
units from a single keystroke.

The following sources address different layers of the implementation:

- Michael Kaplan, [28 March 2006](https://archives.miloush.net/michkap/archive/2006/03/28/561725.html):
  ordinary dead-key endpoints and MSKLC validation.
- Kaplan, [16 April 2011](https://archives.miloush.net/michkap/archive/2011/04/16/10154700.html):
  a chained result such as `00b4 02ba@` inside `DEADKEY 00b4` enters a
  second `DEADKEY 02ba` table. A subsequent `u` can then produce `ű`.
  His procedure used distinct intermediate values, names for the dead
  states, manual source editing, `kbdutool.exe` builds per architecture
  and replacement of the packaged DLLs. The article describes the graphical
  editor losing unsupported data. A reader reported an ill-formed-chain
  error with KbdUTool 1.4.6002; [KLFC's author also discussed compiler failures](https://forum.colemak.com/topic/2211-chained-dead-keys-in-klc).
- Kaplan, [11 October 2013, including the comment exchange](https://archives.miloush.net/michkap/archive/2013/10/11/10455822.html):
  his correction concerns the attribution of a non-Basic-Multilingual-Plane
  limitation to MSKLC rather than Windows in general. It does not demonstrate
  that an ordinary MSKLC dead-key entry can return an arbitrary string.
- [KLFC 1.5.7 output handling](https://github.com/39aldo39/klfc/blob/v1.5.7/src/Klc.hs#L265-L283)
  accepts `OutString [x]`, rejects empty and longer strings, and treats
  `Next` as a separate case. `--klc-chained-deads` enables serialization
  of existing chained definitions with an alternative-compilation warning.
  It does not import the 160 sequences from the X11 Compose file.

## Microsoft Keyboard Layout Creator

### Extract the MSKLC help without installing

Download [MSKLC.exe from Microsoft](https://download.microsoft.com/download/6/f/5/6f5ce43a-e892-4fd1-b9a6-1a0cbb64e6e2/MSKLC.exe)
into `$work`. Check `sha256sum MSKLC.exe` against
`cd12a6b08066133dc4ad71bdcaccf1492e3d9a1de93cf84b7b2824309f0d7255`.
For this build, 7-Zip can unpack the installer, Windows Installer package
(`.msi`), cabinet and compiled HTML help (`.chm`) in turn:

```bash
7z x MSKLC.exe MSKLC/MSKLC.msi
7z x -tCompound MSKLC/MSKLC.msi -omsi '_6E*' '!_StringData'
7z x msi/_6E* -ocab '_BAA49*'
sha256sum cab/_BAA49*
7z x cab/_BAA49* -ohelp
```

`x` extracts files. `-tCompound` forces the MSI container format instead
of trying to open an embedded executable. Each `-o` names the output
directory. The opaque member names are build-specific: `msi/!_StringData`
associates `_BAA49…` with `msklc.chm`. The extracted help file hashes to
`437de5a2c3907d3a6aaa103e0e415c93d1932643f4e87e8e0fb8880f0a231d91`.
Open `help/Properties.htm` for Right Alt and `help/ValidationDetails.htm`
for the required keys and Space-last warning. To test the actual layout,
use the [Windows build and installation checklist](./test.md#1-validate-build-and-install).

### Editor behavior and built-in help

The [MSKLC 1.4 installer](https://www.microsoft.com/en-us/download/details.aspx?id=102134)
includes the following reference topics in `msklc.chm`.

| Help topic | Relevant documented behavior |
|---|---|
| `Properties.htm` | The name becomes the DLL name. Description, company and copyright are displayed properties. Empty copyright text causes a year-based string to be constructed. Language affects casing checks. Right Alt as Ctrl+Alt is automatic with AltGr assignments. |
| `ValidationDetails.htm` | Distinguishes build-blocking errors from warnings. `VK_SPACE` and `VK_DECIMAL` are required. Duplicate scan codes are errors. |
| `DeadKeys.htm`, `DeadKey.htm`, `Glossary.htm` | Base/composite pairs, single-result dead keys, ligatures and AltGr Caps Lock. A base absent from the keyboard can remain in the file and generate a warning while being unreachable. |
| `Options.htm`, `KeystrokeInfo.htm` | Automatic Caps Lock behavior is enabled by default. Editing a character can recalculate the ordinary and AltGr case settings. The physical keyboard preview option does not change the generated DLL. |
| `SGCaps.htm` | Special Caps states and ordinary Caps Lock cannot both apply to the same key in the editor. |
| `ScanCodes.htm`, `Recommendations.htm` | The additional `0x56` position may be absent on US hardware. A `kbd` name prefix is optional. |
| `Ctrl.htm` | Application shortcut handling, automatic A–Z control characters and legacy terminal assignments. |
| `Test.htm`, `Testing.htm`, `Build.htm` | The editor's test pane precedes installation. The build performs validation before creating the installer. Warnings and validation errors have different effects. |

### KLC metadata and validation criteria

The KLC uses UTF-16LE with a byte-order mark (`FF FE`) and Windows line
endings (carriage return + line feed, CRLF) throughout. Practical encoding references:
[kbdgen Windows documentation](https://github.com/divvun/kbdgen/blob/7a93e952849295a8bd4e9b21f57e6d43028289cf/docs/dev/windows.adoc#L12-L13),
[its KLC writer](https://github.com/divvun/kbdgen/blob/7a93e952849295a8bd4e9b21f57e6d43028289cf/src/build/windows/generate_klc.rs#L177)
and [Kalamine's KLC notes](https://github.com/OneDeadKey/kalamine/blob/a9724bf6e93a34c740f9349b8811b2e51cc62c41/docs/klc.md#L17).

| Field | Value |
|---|---|
| `KBD` | `usagintl`, description `English (intl., with AltGr dead keys)` |
| `COPYRIGHT` | `Copyright (c) 2026 us-altgr-intl.klc contributors` |
| `COMPANY` | `us-altgr-intl.klc contributors` |
| `LOCALENAME`, `LOCALEID` | `en-US`, `00000409` |
| `VERSION` | `1.0` |
| `KEYNAME`, `KEYNAME_EXT` | Ordinary and extended key names |
| `KEYNAME_DEAD` | Names for all 17 dead keys, including `031b`, `0323` and `0309` |
| `DESCRIPTIONS`, `LANGUAGENAMES` | Both use `0409`; `ENDKBD` terminates the file |

The filename stem `us-altgr-intl` exceeds MSKLC's eight-character limit
for the internal name. `usagintl` fits and has no spaces. The editor also
checks name and description uniqueness on the local machine. Description
and company must be nonempty; the documented maxima are 233 characters for
description and 255 for company and copyright. Local uniqueness cannot be
established from the source file alone.

One specific entry under **Warnings**, not **Errors**, in `ValidationDetails.htm`:

> Last entry in a dead key table should use a space as its base character

All **17 tables end with Space** (`0020`), satisfying this recommendation.
The position of that row does not change any mapping. The reference also
lists duplicate characters, code-page coverage, case mismatches, missing
dead-key names or bases, and control characters among possible warnings.
These are documented criteria, not an observed validation log.

### Windows compatibility and test status

The [download page](https://www.microsoft.com/en-us/download/details.aspx?id=102134)
lists Windows 10 and older systems and mentions .NET Framework 1.0/1.1.
Kaplan's [MSKLC 1.4 release article, 30 January 2007](https://archives.miloush.net/michkap/archive/2007/01/30/1557184.html)
attributes those framework versions to 1.3 and identifies .NET Framework 2.0
for the 1.4 authoring tool. [Microsoft TechNet](https://learn.microsoft.com/en-us/previous-versions/technet-magazine/hh967419%28v=msdn.10%29)
also describes 2.0. Microsoft documents [the 2.0 components included in
.NET Framework 3.5](https://learn.microsoft.com/en-us/dotnet/framework/install/dotnet-35-windows)
and [version-specific Windows 11 installation differences](https://learn.microsoft.com/en-us/dotnet/framework/install/dotnet-35-windows-11).
Authoring-tool prerequisites and generated installer prerequisites are
separate. These sources do not establish this layout's compatibility with
a particular Windows 11 build.

The MSKLC project actions **Validate Keyboard**, **Test Keyboard Layout**
and **Build DLL and Setup Package** respectively examine the project, simulate
typing in the editor and produce installation artifacts. Installation and
[selecting the layout in Windows](https://support.microsoft.com/en-us/windows/hardware/input-devices/manage-the-language-and-keyboard-input-layout-settings-in-windows)
are later stages. All of these stages remain unverified for this project.
The [manual test plan](./test.md) distinguishes expected output from cases
to observe, such as unsupported dead-key sequences, shortcut interception
and modified keypad keys.

### Testing Windows in virt-manager on Fedora 44

#### Windows 11 installation media

For an x86-64 virtual machine (VM), choose one of Microsoft's x64 ISO images:

- [Windows 11 Enterprise evaluation](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise):
  Microsoft offers a 90-day evaluation for IT professionals evaluating Windows
  for their organization. Register and [download the Enterprise ISO](https://www.microsoft.com/en-us/evalcenter/download-windows-11-enterprise).
  Microsoft requires sign-in with a Microsoft account and activation, but
  no product key. Without activation or after expiry, Windows shuts down hourly.
- [Standard Windows 11 ISO](https://www.microsoft.com/en-us/software-download/windows11):
  choose the multi-edition disk image for x64 devices if you have a license
  for the Windows edition you plan to run in the VM.

#### VM and keyboard settings

In virt-manager, select the ISO as local installation media and check the
[Windows 11 VM requirements](https://learn.microsoft.com/en-us/windows/whats-new/windows-11-requirements#virtual-machine-support):
at least two virtual processors, 4 GB of memory and 64 GB of disk space.
Select UEFI firmware with Secure Boot support and enable an emulated
Trusted Platform Module (TPM) 2.0. Use the **SPICE** display for the keyboard checks below.
Inside Windows, follow the [validation, build and installation steps](./test.md#1-validate-build-and-install).

For ordinary typing in the local SPICE console on Wayland, spice-gtk 0.42
[maps hardware keycodes to scan codes](https://gitlab.freedesktop.org/spice/spice-gtk/-/blob/v0.42/src/vncdisplaykeymap.c#L219-225)
and sends [key presses and releases](https://gitlab.freedesktop.org/spice/spice-gtk/-/blob/v0.42/src/spice-widget.c#L1774-1879).
Windows applies the guest layout. To check this in Notepad, keep Fedora on
plain US and switch only Windows between US and the installed layout.
With Caps Lock off, Right Alt+Q should produce `ä` only on the latter.

- Before the [Ctrl+Alt comparison](./test.md#3-caps-lock-and-altgr), open
  **Edit → Preferences → Console → Grab keys** in virt-manager. The
  [default in version 5.1.0](https://github.com/virt-manager/virt-manager/blob/v5.1.0/virtManager/config.py#L328-L333)
  is **Left Ctrl+Left Alt**, so the combination under test can
  [release captured input](https://gitlab.freedesktop.org/spice/spice-gtk/-/blob/v0.42/src/spice-widget.c#L1746-1766).
  Choose a shortcut outside the test plan, such as **Ctrl+Alt+G**. Hold the new
  combination while [clicking OK](https://github.com/virt-manager/virt-manager/blob/v5.1.0/virtManager/preferences.py#L336-L370).
- Check Caps Lock and Num Lock inside Windows after switching focus.
  spice-gtk enables [lock synchronization](https://gitlab.freedesktop.org/spice/spice-gtk/-/blob/v0.42/src/spice-gtk-session.c#L473-488)
  by default and [requests it on focus gain](https://gitlab.freedesktop.org/spice/spice-gtk/-/blob/v0.42/src/spice-widget.c#L1972-2001).
- If a key combination fails, repeat it with the same keyboard and Windows
  layout using **Add Hardware → USB Host Device**. This [direct assignment](https://libvirt.org/formatdomain.html#host-device-assignment)
  bypasses the viewer entirely, unlike [SPICE USB redirection](https://www.spice-space.org/usbredir.html).
  Use a spare keyboard because Fedora cannot use it while Windows has it.
  If the combination works only with direct assignment, investigate host
  shortcuts and console forwarding before changing the KLC.

These are source-based precautions. The installed layout has not yet been
tested in a Windows virtual machine.

## Evidence from compiled layouts

### DreymaR's Colemak-eD

The [source KLC](https://raw.githubusercontent.com/DreymaR/BigBagKbdTrixPKL/340db30b4c25f8f5b7bc5cadd475cf3f02fc2442/Other/MSKLC/Cmk-eD.klc)
uses UTF-8 with LF. The [packaged KLC](https://raw.githubusercontent.com/DreymaR/BigBagKbdTrixPKL/340db30b4c25f8f5b7bc5cadd475cf3f02fc2442/Other/MSKLC/Cmk-eD.zip)
uses UTF-16LE with a BOM and CRLF. Both contain the same text.

To reproduce the static check, save the two linked files as `Cmk-eD.klc`
and `Cmk-eD.zip` in `$work`. Verify the ZIP's SHA-256:
`75802219087a42be85148693350ee5e640854a9714dd7d0fe161647da085713e`.
The following offsets apply **only** to the 64-bit DLL in that archive.

```bash
unzip -p Cmk-eD.zip Cmk-eD.klc | iconv -f UTF-16 -t UTF-8 | sed 's/\r$//' > packaged.klc
cmp Cmk-eD.klc packaged.klc
unzip -p Cmk-eD.zip cmk-ed/amd64/Cmk-eD.dll > Cmk-eD.dll
od -An -tx1 -j 1104 -N 4 Cmk-eD.dll
```

`sed` removes the carriage return at each line end. `od` hides addresses
(`-An`), prints individual hexadecimal bytes (`-tx1`), skips 1,104 bytes
(`-j`) and reads four (`-N`). Expect `01 00 01 00`. The exported
`KbdLayerDescriptor` points to the table at file offset `0x400`; the flags
are at `+0x50`. For another build, locate the table again before reading it.

The source declares `0 1 2 6 7`, has no `ATTRIBUTES` section and defines 19
ordinary dead-key tables. Static inspection of `cmk-ed/amd64/Cmk-eD.dll`
found:

- [`KBDTABLES.fLocaleFlags`](https://github.com/microsoft/win32metadata/blob/0a23c13af1db90043d98f5824f42802332ff113e/generation/WinSDK/RecompiledIdlHeaders/um/kbd.h#L546-L599)
  is `0x00010001`: version 1, AltGr bit set.
- The modifier table mapped states 6 and 7 to valid columns; state 3 was
  invalid. The dead-key table contained 881 records across 19 identifiers.
- The compiled data included all three combining identifiers also used in
  this project. Examples include `0323` + `a` → `ạ`, `0309` + `a` → `ả`
  and `031b` + `o` → `ơ`. Each identifier also had a Space mapping to the
  combining mark itself.

This is evidence that these values occurred as actual dead-key identifiers
in a compiled Windows layout. The [Vietnamese layout export](https://kbdlayout.info/kbdvntc/download/klc)
instead maps U+0309 and U+0323 as **live combining characters**; it does not
demonstrate the dead-key mechanism. [KLFC issue 35](https://github.com/39aldo39/klfc/issues/35)
concerned U+05B0 and a converter parser consuming definitions after `LIGATURE`,
not a Windows prohibition on the three identifiers above.

### Other US AltGr layouts

Two other layouts provide evidence about AltGr handling:

| Project | Source | Package |
|---|---|---|
| Derriick | [1.0 KLC](https://raw.githubusercontent.com/Derriick/win-us-altgr-intl/1.0/us-altgr-intl.klc) | [1.0 release](https://github.com/Derriick/win-us-altgr-intl/releases/download/1.0/us-altgr.zip) |
| riesinger | [KLC](https://raw.githubusercontent.com/riesinger/us-intl-altgr-dead-keys/7928d561553c04c4d6d8b8f781d6aa5b236b72f1/us-intl-no-dead-keys.klc) | [ZIP](https://raw.githubusercontent.com/riesinger/us-intl-altgr-dead-keys/7928d561553c04c4d6d8b8f781d6aa5b236b72f1/us-intl.zip) |

Both sources omitted `ATTRIBUTES` and declared `0 1 2 6 7`. Both examined
64-bit DLLs had `fLocaleFlags = 0x00010001`, states 6 and 7 valid and state 3
invalid. These published binaries show that an omitted `ATTRIBUTES` section
can coexist with compiled AltGr support. They do not establish the result of
building this project. The [layout comparisons](./README.md#motivation)
give examples of how these layouts differ from Fedora.

## Provenance and license sources

### XKB and Compose

The [Fedora reference files](./fedora/README.md#attribution-and-licensing)
preserve the selected source lines verbatim. Each excerpt is accompanied by
its package's unchanged `COPYING` file.

- The [keyboard excerpt](./fedora/xkeyboard-config/us) includes
  the comments crediting “Adriaan” for `us(altgr-intl)`.
  [Adriaan van Nijendaal's X.Org mailing-list account](https://lists.x.org/pipermail/xorg/2015-January/057078.html)
  describes proposing `altgr-intl` and its acceptance. That account does not
  establish sole ownership of the inherited `us(intl)` definitions.
- The Fedora XKB package's license field is
  `HPND AND HPND-sell-variant AND X11 AND X11-distribute-modifications-variant AND MIT AND MIT-open-group AND xkeyboard-config-Zinoviev`.
  Its [`COPYING`](./fedora/xkeyboard-config/COPYING) contains
  multiple copyright, permission and retention notices.
- The Fedora `libX11-common` license field is `MIT AND X11`. Its
  [`COPYING`](./fedora/libX11/COPYING) refers to individual
  source files or directories for the applicable license.
  Upstream `Compose.pre` credits David Monniaux as original author and
  Jungshik Shin in a particular section. The installed Compose table has
  no standalone license header.
- [Fedora's license-field policy](https://docs.fedoraproject.org/en-US/legal/license-field/)
  describes package-level expressions. Neither package field assigns a
  particular license to each individual mapping. The inspection did not
  establish an exclusive license or exhaustive ownership list for either
  mapping subset.

### Project license and metadata

The repository's [Mozilla Public License 2.0 (MPL-2.0)](./LICENSE) contains
Exhibit A, “Source Code Form License Notice”. It permits a notice in an appropriate nearby
location when placement in the individual file is impractical or undesirable.
Its wording on naming a holder is “You may add additional accurate notices
of copyright ownership.” It does not require adding a name to the standard
Exhibit A text or using a file specifically named `NOTICE`.

The KLC `COPYRIGHT` field is a Windows display property naming the project's
contributors. The MPL-2.0 covers the project's own work. The upstream
notices accompany the Fedora excerpts separately.
MPL sections 3.1–3.4 cover source distribution, executable distribution
including source availability, larger works and preservation of notices.

Sources: [MPL 2.0 text](https://www.mozilla.org/en-US/MPL/2.0/),
[Mozilla FAQ, especially Q4 and Q22](https://www.mozilla.org/en-US/MPL/2.0/FAQ/)
and [Mozilla's guidance on permissively licensed code](https://www.mozilla.org/en-US/MPL/2.0/permissive-code-into-mpl/).
