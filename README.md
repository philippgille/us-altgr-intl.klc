# us-altgr-intl.klc

Fedora's `us(altgr-intl)` keyboard layout for Windows

![Fedora 44 KDE US AltGr Intl layout screenshot](fedora-us-altgr-intl.png)

*Keyboard preview from the KDE keyboard settings on Fedora 44, shown for a US ANSI keyboard. The layout also defines the extra key next to Left Shift on ISO keyboards.*

## Motivation

Fedora (and other Linux distributions using XKB keyboard configs) have a nice keyboard layout, which mostly matches the default US ANSI one, but allows writing umlauts and other special characters with the "Alt Gr" key. For example AltGr+Q writes "ä".

There are various similar repositories on GitHub, but none matches the Fedora layout:

- https://github.com/thomasfaingnaert/win-us-intl-altgr: For example AltGr+R types "®" instead of "ë".
- https://github.com/riesinger/us-intl-altgr-dead-keys: For example AltGr+R types "®" instead of "ë".
- https://github.com/Derriick/win-us-altgr-intl: For example AltGr+Shift+V is unassigned. On Fedora it types "™".
- https://github.com/lhoangan/Win-USIntl-AltGrDeadkeys: For example neither layout assigns "®" to AltGr+V. In the French layout, AltGr+P also types "œ" instead of "ö".

## Installation on Windows

1. Download [us-altgr-intl.klc](./us-altgr-intl.klc) and open it in [Microsoft Keyboard Layout Creator (MSKLC) 1.4](https://www.microsoft.com/en-us/download/details.aspx?id=102134).
2. Select **Project → Validate Keyboard** and review the results. Use **Project → Test Keyboard Layout** to try it out.
3. Select **Project → Build DLL and Setup Package**.
4. Run `setup.exe` from the generated folder, keeping the other files alongside it.
5. Press **Win+Space** and select **English (intl., with AltGr dead keys)**. If it's missing, check the keyboard options for English (United States) in Windows language settings.

Use **Right Alt** for AltGr. On Fedora, this layout uses Right Alt to select the third level; Ctrl+Alt isn't equivalent by default. On Windows, Ctrl+Alt can also produce AltGr characters, but applications may intercept it as a shortcut.

## Fedora's `us(altgr-intl)` layout

On Fedora 44 there's the layout "English (intl., with AltGr dead keys)", a.k.a. `us(altgr-intl)` in short. It's part of the `us` layout, which is located at `/usr/share/xkeyboard-config-2/symbols/us`.

I copied that full layout into this repo for future reference: [fedora-us](./fedora-us)

## Steps for the Windows layout

1. Convert `us(altgr-intl)` from [Fedora 44's layout file](./fedora-us) to KLC with [klfc 1.5.7](https://github.com/39aldo39/klfc/releases/tag/v1.5.7).

   ```bash
    podman run -i --rm \
    docker.io/library/buildpack-deps:bookworm sh -ec '
        export LC_ALL=C.UTF-8
        cat > us
        curl -fL https://github.com/39aldo39/klfc/releases/download/v1.5.7/klfc-linux-amd64-v1.5.7.zip > klfc.zip
        unzip -p klfc.zip klfc > klfc
        chmod +x klfc
        ./klfc --from-xkb "us(altgr-intl)" --klc -
    ' < fedora-us > us-altgr-intl.klc
   ```

2. Give the extra backslash key on ISO keyboards its own Windows key code so Windows can distinguish it from the regular backslash key.
3. Make Caps Lock work for AltGr letters. For example, with Caps Lock on, AltGr+Q should type "Ä" instead of "ä".
4. Add the standard US Ctrl mappings, key names and language settings. Use the same layout name as on Fedora.
5. Correct the dot-below dead key (AltGr+Shift+Minus) and fill in missing combinations using the X11 `en_US.UTF-8` Compose table. This table defines what a dead key and the next key produce together, e.g. dot below followed by "a" gives "ạ".
6. Read the corrected KLC file back with `klfc` and run two checks:
   - Compare each key with the layout Fedora uses after applying the `us(altgr-intl)` overrides to `us(intl)`. All 196 mappings matched: 49 keys each with no modifier, Shift, AltGr and AltGr+Shift.
   - Compare the dead-key combinations with the Compose table. All 511 combinations in the KLC file matched across 17 dead keys.
7. Save the file as UTF-16LE with Windows line endings (CRLF) for Microsoft Keyboard Layout Creator.

**Known differences:** With Caps Lock on, AltGr+S, AltGr+M and AltGr+Shift+Comma differ from the Linux reference. The layout also omits grave accents on M/m and acute accents on J/j because each result requires two Unicode characters. This is a limitation of the KLC format.
