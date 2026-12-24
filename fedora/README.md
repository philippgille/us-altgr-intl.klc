# Fedora 44 keyboard reference

These are the two inputs used to create and check the Windows layout.
Both excerpts are ready to use. You only need the commands below to
recreate them from the [original Fedora packages](../README.md#reference-versions-and-checksums).

- [`xkeyboard-config/us`](./xkeyboard-config/us) defines what each key does.
  It keeps `us(intl)` and the `us(altgr-intl)` overrides, including the
  comments crediting [Adriaan van Nijendaal](https://lists.x.org/pipermail/xorg/2015-January/057078.html).
  KLFC 1.5.7 produces identical output from this excerpt and the full file.
- [`libX11/Compose`](./libX11/Compose) defines what a dead key followed by
  other keys produces. It keeps all 1,418 rules that **start** with one of
  the layout's 17 dead keys. This includes rules for keys the layout doesn't
  have, so the filter needs no knowledge of the rest of the keyboard.

Of those 1,418 rules, 675 can be typed using the 49 main keys in the four
tested modifier states. The KLC implements 511. The other 164 are four
two-key sequences that produce multiple characters and 160 chained sequences.
These counts describe the same file; there's no second extraction step.

## Reproduce the excerpts

Run this in Bash from the repository root. Set `share` to Fedora's installed
`/usr/share` or the corresponding directory extracted from the packages.
The first checks verify both full inputs before either excerpt is overwritten.

```bash
(
    set -e
    share=/usr/share
    us="$share/xkeyboard-config-2/symbols/us"
    compose="$share/X11/locale/en_US.UTF-8/Compose"
    sha256sum -c <<< "cd38b88f81c4d37505fd4908d2bf37eedb26eb8dd80897b3120d987a97079b22  $us"
    sha256sum -c <<< "a3077ce7fdae43776b9a485d8a9689c0bfeb0cd17348a87b7a06818e59554ea1  $compose"

    # Keep both layout sections and the comments introducing altgr-intl.
    sed -n '87,146p;989,1037p' "$us" > fedora/xkeyboard-config/us
    # Match the first symbol only. Preserve each entire rule in its original order.
    grep -E '^<dead_(abovedot|abovering|acute|belowdot|breve|caron|cedilla|circumflex|diaeresis|doubleacute|grave|hook|horn|macron|ogonek|stroke|tilde)>' \
        "$compose" > fedora/libX11/Compose

    sha256sum -c <<< "56af02255c6816d799b5623e17a43a0a49ca54aa986cacb931a25aadc192f8d4  fedora/xkeyboard-config/us"
    sha256sum -c <<< "04a6dfb66db2faab3057a50eca550d7b1d88da5471eddfa4c8662184219e9c5d  fedora/libX11/Compose"
)
```

`set -e` stops the subshell on failure. `sha256sum -c` checks the given digest
and filename. `sed -n` suppresses automatic output; `p` prints only the two
specified line ranges. `grep -E` enables the pattern's list of alternatives.
On macOS, use `shasum -a 256 -c` in place of
`sha256sum -c` (`-a 256` selects SHA-256).

## Attribution and licensing

The excerpts preserve the selected lines verbatim. Each `COPYING` file is
an unchanged copy of the corresponding package's upstream notices:

| Source | Fedora package | Notices |
|---|---|---|
| [XKB `symbols/us`](https://cgit.freedesktop.org/xkeyboard-config/plain/symbols/us?h=xkeyboard-config-2.47) | `xkeyboard-config-2.47-1.fc44` | [xkeyboard-config/COPYING](./xkeyboard-config/COPYING) from `/usr/share/doc/xkeyboard-config/COPYING` |
| [X11 `en_US.UTF-8/Compose`](https://cgit.freedesktop.org/xorg/lib/libX11/plain/nls/en_US.UTF-8/Compose.pre?h=libX11-1.8.13), originally authored by David Monniaux | `libX11-common-1.8.13-3.fc44` | [libX11/COPYING](./libX11/COPYING) from `/usr/share/doc/libX11-common/COPYING` |

The project's own work is covered by the [top-level Mozilla Public License 2.0](../LICENSE).
