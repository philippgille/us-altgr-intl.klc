# TODO

- Add a Python script to validate `us-altgr-intl.klc` against the Fedora 44 reference.
  - Verify the reference versions and checksums before comparing the data.
  - Read the committed KLC directly. Check UTF-16LE encoding, byte-order mark, CRLF line endings, metadata, shift states, column counts and unique scan codes and virtual keys.
  - Check all 50 layout rows, including the Windows-specific Ctrl mappings, ISO key, Space and keypad Decimal.
  - Compile the Fedora `us(altgr-intl)` keymap with libxkbcommon using the default `evdev` rules, `pc105` model and no extra options.
  - Simulate physical Right Alt and Shift. Compare all 196 assignments on the 49 main keys across the four modifier states, including dead-key positions.
  - Model the ordinary and AltGr Caps Lock flags separately from the numeric KLC `Cap` values. Compare with the [Fedora library test](README.md#caps-lock), allowing only the three differences for AltGr+S, AltGr+M and AltGr+Shift+Comma.
  - Check the keypad Decimal reference separately with Num Lock on and off, with and without Shift and Right Alt. Leave installed Windows behavior to the [manual tests](test.md).
  - Verify that each dead key has a unique table and name, no duplicate base inputs, a repeated-key mapping and Space as its last entry.
  - Load the [Compose excerpt](fedora/libX11/Compose) and enumerate sequences reachable from the 49 main keys. Compare key symbols by value so aliases like `Oslash` and `Ooblique` both match `Ø`.
  - Compare all 511 pairs across 17 dead keys in both directions. Report missing, extra and incorrect mappings with their Unicode values.
  - Report multi-code-point results and chained compositions separately, including both dead-key orders for `ẩ`.
