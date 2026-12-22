# us-altgr-intl.klc

Fedora's `us(altgr-intl)` keyboard layout for Windows

## Motivation

Fedora (and other Linux distributions using XKB keyboard configs) have a nice keyboard layout, which mostly matches the default US ANSI one, but allows writing umlauts and other special characters with the "Alt Gr" key. For example AltGr+Q writes "ä".

There are various similar repositories on GitHub, but none matches the Fedora layout:

- https://github.com/thomasfaingnaert/win-us-intl-altgr: For example AltGr+R types "®" instead of "ë".
- https://github.com/riesinger/us-intl-altgr-dead-keys: For example AltGr+R types "®" instead of "ë".
- https://github.com/Derriick/win-us-altgr-intl: For example AltGr+Shift+V is unassigned. On Fedora it types "™".
- https://github.com/lhoangan/Win-USIntl-AltGrDeadkeys: For example neither layout assigns "®" to AltGr+V. In the French layout, AltGr+P also types "œ" instead of "ö".

## Fedora's `us(altgr-intl)` layout

On Fedora 44 there's the layout "English (intl., with AltGr dead keys)", a.k.a. `us(altgr-intl)` in short. I's part of the `us` layout, which is located at `/usr/share/xkeyboard-config-2/symbols/us`.

I copied that full layout into this repo for future reference: [fedora-us](./fedora-us)
