# 3. Commands and the upload sequence

"Data" means 32-byte blocks written to endpoint `0x03` right after the command. All bytes are hex.

| Command (bytes 0..) | Data | Meaning | Status |
|---|---|---|---|
| `83` then receive | | read status: reply `83 a b c d` | captured |
| `03 a b c 40` | | write status back with `0x40` | captured |
| `8b` then receive | | read active DPI stage: reply `8b NN` | read tested here; the vendor program was not seen sending it |
| `02 01` | | always `01`; probably the on-board profile number | captured, meaning inferred |
| `01 PP` | | polling rate | captured |
| `0b NN` | | set the active DPI stage, 1-based | captured; meaning from the vendor profile and `8b` |
| `0c RR GG BB` | | fixed lighting colour | captured |
| `0d MM AA BB` | | lighting effect | captured |
| `10 00 18` | 1 block | colour loop, 8 x RGB (24 bytes) | captured |
| `10 01 18` | 1 block | DPI stage colours, 8 x RGB | captured |
| `10 03 0c` | 1 block: `ff` then zeros | unknown, constant | captured |
| `11 NN 08` | 1 block | DPI: NN stages in use, 8 sensor codes | captured |
| `12 01 40` | 2 blocks | button table, slots 0..15 | captured |
| `12 02 40` | 2 blocks | button table, slots 16..31 | captured |
| `13 NN 80` | 4 blocks | macro number NN, 128 bytes | captured |
| `04 00 NN` | | click response (debounce) | captured |
| `08 aa cc ee` | | unknown, constant | captured |
| `07 00 c0` | | always last; probably "finished / save" | captured, meaning inferred |

## Status handshake

The mouse answers `83` with `83 02 0f f2 xx 00 00 00`. The program sends `03 02 0f f2 40` back, copying
the three bytes it read. `xx` is `00` after the mouse is plugged in and `40` once that write has happened.
In the program, bit 3 of the third parameter can additionally be set by one of its own options
(from code; never seen set). The meaning of `02 0f f2` is unknown.

## Upload order ("Apply")

The vendor program always sends **everything**, even if one value changed:

    83  receive
    03  status
    02  01
    01  polling
    0b  active DPI stage
    0c  fixed colour
    0d  effect
    10 00 18  + colour loop
    10 01 18  + stage colours
    11 NN 08  + DPI codes
    12 01 40  + 64 bytes
    12 02 40  + 64 bytes
    13 NN 80  + 128 bytes        (once for each button that has a macro)
    10 03 0c  + ff 00 ...
    04 00 NN
    08 aa cc ee
    07 00 c0

[Every byte of a real upload](10-full-upload-example.md).

**Keeping the active stage.** The vendor program sends its own idea of the active stage with `0b`.
`liv.py` first asks the mouse (`8b`) and sends that value back, limited to the number of stages, so
Apply does not jump to another sensitivity.

## Seen when the vendor program starts (not needed)

| sent on the wire | plain | reply (plain) |
|---|---|---|
| `27 27 d5 ff f4 fd 9e 76` | `83` | `83 02 0f f2 00` |
| `25 2d bd ff 00 02 0e ee` | `03 02 0f f2 40` | |
| `00 aa dd 3b 62 00 00 db` | **sent unscrambled** | `03 00 ..` |
| `26 1a ad 02 40 04 4c 5e` | `00 aa dd 3b 62` | `00 aa dd 3b 62` (echo) |
| `27 2b 8d ff f0 e5 9e 96` | `04 00 04` | |

The raw-then-scrambled pair looks like a check of which form the firmware expects (a guess). `liv.py`
skips it and works without. The program also contains a read `80` (from code, not observed).
