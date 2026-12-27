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

[fedora/xkeyboard-config/us](./fedora/xkeyboard-config/us) contains just `us(intl)` and `us(altgr-intl)`. The latter inherits the former and overrides selected keys.

The keyboard layout determines **which key starts an accent**. For example, AltGr+Apostrophe starts an acute accent. The [X11 Compose table](./fedora/libX11/Compose) determines **what happens next**: pressing `e` gives `é`, while pressing Space gives a plain apostrophe.

The [Fedora README](./fedora/README.md) lists the sources and license notices and includes [commands to recreate both excerpts](./fedora/README.md#reproduce-the-excerpts) from the original Fedora files. You only need the KLC file to install the layout.

The [knowledge base](./KNOWLEDGE.md) explains how we compared the layouts, why some Windows mappings differ and how to reproduce the findings.

## Steps for creating the Windows layout

1. Convert `us(altgr-intl)` from the [Fedora 44 excerpt](./fedora/xkeyboard-config/us) to KLC with [klfc 1.5.7](https://github.com/39aldo39/klfc/releases/tag/v1.5.7).

   ```bash
    podman run -i --rm \
    docker.io/library/buildpack-deps:bookworm sh -ec '
        export LC_ALL=C.UTF-8
        cat > us
        curl -fL https://github.com/39aldo39/klfc/releases/download/v1.5.7/klfc-linux-amd64-v1.5.7.zip > klfc.zip
        unzip -p klfc.zip klfc > klfc
        chmod +x klfc
        ./klfc --from-xkb "us(altgr-intl)" --klc -
    ' < fedora/xkeyboard-config/us > us-altgr-intl.generated.klc
   ```

2. Give the extra backslash key on ISO keyboards its own Windows key code so Windows can distinguish it from the regular backslash key.
3. Make Caps Lock work for AltGr letters. For example, with Caps Lock on, AltGr+Q should type "Ä" instead of "ä".
4. Add the Space and numeric keypad Decimal keys, US Ctrl mappings for the brackets, backslash keys and Space, key names and language settings. Use the same layout name as on Fedora.
5. Adjust the dead-key tables:
   - Correct the dot-below identifier (AltGr+Shift+Minus, `0803` → `0323`) and change the ring-above identifier (AltGr+Shift+0, `02da` → `00b0`) to match the degree sign produced by ring above followed by Space.
   - Fill in missing combinations from the Compose table (e.g. dot below followed by `a` gives `ạ`). Remove combinations whose base character isn't directly available on this layout.
   - Put Space (`0020`) last in each `DEADKEY` table, as recommended by MSKLC's **Validation Reference**. This changes only the order of the entries.
6. Rename the corrected `us-altgr-intl.generated.klc` to `us-altgr-intl.klc` and save it as UTF-16LE with a byte-order mark and Windows line endings (CRLF) for MSKLC.
7. [Run the tests](#testing) on the finished KLC.

## Testing

You only need Podman on the host. Run this in Bash from the repository root:

```bash
podman run --rm \
    -v "$PWD:/app:ro,z" \
    -w /app \
    ghcr.io/astral-sh/uv:python3.13-trixie \
    bash -ec '
        apt-get update
        apt-get install -y --no-install-recommends libarchive-tools libxkbcommon-dev
        uv run --with xkbcommon==0.8 python tests/run.py
    '
```

`--rm` removes the container after the run. `-v` mounts the checkout at `/app` read-only (`ro`); `z` relabels it for shared container access on SELinux hosts. `-w` sets the working directory. Bash runs the script (`-c`) and stops on errors (`-e`). `-y` confirms installation and `--no-install-recommends` skips optional packages. `--with` installs the pinned Python bindings in a temporary environment.

Debian's `libxkbcommon-dev` supplies the headers to build the Python bindings. The tests themselves use **Fedora 44's libxkbcommon 1.13.1** for both the keyboard and Compose comparisons.

The [test runner](./tests/run.py) downloads the [four Fedora RPMs](#reference-versions-and-checksums), verifies their SHA-256 checksums and extracts them in a temporary directory. It checks the full reference files and both repository excerpts, then [reads the KLC directly](./tests/validate.py). No desktop, physical keyboard or KLFC installation is needed.

A passing run reports:

- **196/196** matches with Caps Lock off and **193/196** with it on, for each Num Lock state. This covers 49 keys (including Space and the extra ISO key) with no modifier, Shift, AltGr and AltGr+Shift. Only the [three exact differences](#caps-lock) are accepted. Keypad Decimal is checked separately in eight states.
- **675** reachable sequences shared by both Compose tables. All **511 pairs** across 17 dead keys match. The [four longer results and 160 chains](#dead-keys) are reported separately.

The command exits with a nonzero status on failure. It checks the source and predicts Windows output. Use the [manual tests](./test.md) to check MSKLC and the installed layout.

To reuse downloaded RPMs, put all four in a `packages` directory in the checkout and append `--packages /app/packages` to `tests/run.py` in the command above. This skips the Fedora downloads. If a mirror no longer carries a build, use the same build from a Fedora archive.

## Known differences

### Caps Lock

With Caps Lock **off**, AltGr+M types `µ` and AltGr+Shift+M types `±` on both layouts.

With Caps Lock **on**, Fedora can capitalize individual characters. For example, AltGr+S changes from `ß` to `ẞ`, but AltGr+Shift+S still types `§` because `§` has no uppercase form.

The Windows layout's AltGr Caps Lock setting can only swap the two characters already on a key or leave them as they are. Swapping works for `ä` and `Ä` on Q. On S it would give you `§` instead of `ẞ`, so this layout leaves `ß` and `§` in their usual places.

These three combinations differ between Fedora 44's keyboard library (libxkbcommon 1.13.1) and the expected Windows behavior. The Windows results are based on the KLC settings and haven't been confirmed on Windows yet.

| Keys with Caps Lock on | Fedora 44 | Windows (expected) |
|---|---|---|
| AltGr+S | `ẞ` (U+1E9E) | `ß` (U+00DF) |
| AltGr+M | `Μ` (U+039C, Greek capital mu) | `µ` (U+00B5, micro sign) |
| AltGr+Shift+Comma | `Ç` (U+00C7) | `ç` (U+00E7) |

### Dead keys

- To keep the layout editable and buildable in MSKLC's graphical editor, it uses ordinary dead-key tables without chaining. For example, Fedora's X11 Compose table maps AltGr+Shift+/ followed by AltGr+6 and then `a` to `ẩ` (U+1EA9), with either order of the two dead keys. This layout doesn't support that sequence.
- Grave accents on `M`/`m` and acute accents on `J`/`j` are omitted. Each result needs a letter followed by a combining mark, but an ordinary MSKLC dead-key result can contain only one UTF-16 code unit.

## Reference versions and checksums

The initial conversion used KLFC 1.5.7. The layout and dead-key mappings were verified against the Fedora 44 packages below.

| Reference | SHA-256 |
|---|---|
| [xkeyboard-config-2.47-1.fc44.noarch.rpm](https://dl.fedoraproject.org/pub/fedora/linux/releases/44/Everything/x86_64/os/Packages/x/xkeyboard-config-2.47-1.fc44.noarch.rpm) | `9f8656378173b895203e8ea66227b23087dd494b031b274ef88090812c257a54` |
| [libX11-common-1.8.13-3.fc44.noarch.rpm](https://dl.fedoraproject.org/pub/fedora/linux/updates/44/Everything/x86_64/Packages/l/libX11-common-1.8.13-3.fc44.noarch.rpm) | `2db18bf693dfb285a17e520a4007063edb4c88b4f2ac2ed6e66ffab1e318c37d` |
| [libxkbcommon-1.13.1-2.fc44.x86_64.rpm](https://dl.fedoraproject.org/pub/fedora/linux/releases/44/Everything/x86_64/os/Packages/l/libxkbcommon-1.13.1-2.fc44.x86_64.rpm) | `9c24e901d5daffbd0b78c06af4e63a00fcfec104fea05917314d781d0d439677` |
| [libxkbcommon-utils-1.13.1-2.fc44.x86_64.rpm](https://dl.fedoraproject.org/pub/fedora/linux/releases/44/Everything/x86_64/os/Packages/l/libxkbcommon-utils-1.13.1-2.fc44.x86_64.rpm) | `3ab6efc8ac9e3ea101c38e4e4ce75fb4fe65d361204e87bd4fd7da0c58e27bc1` |
| [klfc-linux-amd64-v1.5.7.zip](https://github.com/39aldo39/klfc/releases/download/v1.5.7/klfc-linux-amd64-v1.5.7.zip) | `712851d448beb2301cd60f6c04a557f007eb59731fb481e41f7755b41da4f519` |
| `xkeyboard-config`: full `symbols/us` before extraction | `cd38b88f81c4d37505fd4908d2bf37eedb26eb8dd80897b3120d987a97079b22` |
| [fedora/xkeyboard-config/us](./fedora/xkeyboard-config/us) (excerpt used by KLFC) | `56af02255c6816d799b5623e17a43a0a49ca54aa986cacb931a25aadc192f8d4` |
| `libX11-common`: full `en_US.UTF-8/Compose` before extraction | `a3077ce7fdae43776b9a485d8a9689c0bfeb0cd17348a87b7a06818e59554ea1` |
| [fedora/libX11/Compose](./fedora/libX11/Compose) (rules starting with the layout's 17 dead keys) | `04a6dfb66db2faab3057a50eca550d7b1d88da5471eddfa4c8662184219e9c5d` |
