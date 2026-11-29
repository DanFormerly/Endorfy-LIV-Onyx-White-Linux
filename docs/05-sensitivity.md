# 5. Sensitivity, polling and debounce

## DPI stages

    11 NN 08            NN = number of stages the DPI button cycles through (1..6 in the apps)
    block:  c1 c2 c3 c4 c5 c6 c7 c8  + 24 zero bytes

Eight codes are always sent. The vendor profile keeps 12800 and 24000 in places 7 and 8; they are above
the sensor's range and are sent halved: `4c 8f`.

The code is **not linear**. It comes from a table of 121 entries inside the vendor program (at address
`0x426cb4`, 4 bytes per entry, first byte used), indexed by `DPI / 100`. For values of 121 or more the
program halves the index first. Index 0 holds `50` and is not a usable setting.

Row = DPI of the first column, columns add 0, 100, ... 900.

| DPI | +0 | +100 | +200 | +300 | +400 | +500 | +600 | +700 | +800 | +900 |
|---|---|---|---|---|---|---|---|---|---|---|
|     0 | `50` | `00` | `02` | `03` | `04` | `05` | `06` | `07` | `09` | `0a` |
|  1000 | `0b` | `0c` | `0d` | `0e` | `10` | `11` | `12` | `13` | `14` | `16` |
|  2000 | `17` | `18` | `19` | `1a` | `1b` | `1d` | `1e` | `1f` | `20` | `21` |
|  3000 | `23` | `25` | `26` | `27` | `28` | `29` | `2a` | `2c` | `2d` | `2e` |
|  4000 | `2f` | `30` | `32` | `33` | `34` | `35` | `36` | `38` | `39` | `3a` |
|  5000 | `3b` | `3c` | `3e` | `3f` | `40` | `41` | `42` | `44` | `45` | `46` |
|  6000 | `47` | `48` | `4a` | `4b` | `4c` | `4d` | `4e` | `50` | `51` | `52` |
|  7000 | `53` | `54` | `56` | `57` | `58` | `59` | `5a` | `5c` | `5d` | `5e` |
|  8000 | `5f` | `60` | `62` | `63` | `64` | `65` | `66` | `68` | `69` | `6a` |
|  9000 | `6b` | `6c` | `6e` | `6f` | `70` | `71` | `72` | `74` | `75` | `76` |
| 10000 | `77` | `78` | `7a` | `7b` | `7c` | `7d` | `7e` | `80` | `81` | `82` |
| 11000 | `83` | `84` | `86` | `87` | `88` | `89` | `8a` | `8c` | `8d` | `8e` |
| 12000 | `8f` |  |  |  |  |  |  |  |  |  |

Checked on the wire: 100, 400, 800, 1000, 1500, 2000, 3000, 12000.

Default stages: 400, 800, 1000, 1500, 2000, 3000. Stage colours: see [lighting](04-lighting.md).

## Active stage

* set: `0b NN` (1-based), part of every upload
* read: send `8b`, receive `8b NN`

The vendor program sends `0b 02` with its default profile and highlights stage 2 (captured). Sending
`0b 06` from Linux, taken from a stored profile value of 5 (0-based), left the mouse answering `8b 06`.
Keeping a stage other than the highest across an upload has not been confirmed by hand yet.

## Polling rate

| Rate | command |
|---|---|
| 125 Hz | `01 08` |
| 250 Hz | `01 04` |
| 500 Hz | `01 02` |
| 1000 Hz | `01 01` |

All four captured.

## Click response (debounce)

    04 00 NN        NN = 01 (slider minimum) .. 14 hex = 20 (maximum)

Default `04`. The vendor program calls it *Key Response* and gives no unit.

## Settings that never reach the mouse

*Mouse move speed*, *Enhance pointer precision*, *Mouse scroll speed*, *Scroll one page* and
*Double click speed* in the vendor program are Windows settings. Changing them sent nothing different.

Lift-off distance appears in vendor files but has no control in this program version and was not found
in the traffic.
