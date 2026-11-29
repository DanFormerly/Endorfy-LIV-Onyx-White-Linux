# 4. Lighting

## Effect command

    0d MM AA BB 00 00 00 cs

| Symbol | Meaning | Range |
|---|---|---|
| MM | effect number | 0..11 |
| I | brightness ("intensity") | `00`..`ff` |
| S | speed ("pulsation"), 0 slow, 4 fast | 0..4 |
| L | trail length, 0 short, 4 long | 0..4 |
| C | colour source | `00` fixed colour, `02` colour loop |
| W | colour source, Slide only | `00` fixed, `01` loop |

| MM | Effect (vendor name) | AA, BB | Controls | One captured `MM AA BB` |
|---|---|---|---|---|
| 0 | Off | `0`, `0` | none | `00 00 00` |
| 1 | Standard | I, C | brightness, colour | `01 ff 02` |
| 2 | Breathing | S, C | speed, colour | `02 03 02` |
| 3 | Neon | S, I | brightness, speed | `03 00 00` |
| 4 | Wave | S, I | brightness, speed | `04 03 ff` |
| 5 | Key reaction | I, C | brightness, colour | `05 ff 00` |
| 6 | Trailing | 4-L, C | length, colour | `06 00 00` |
| 7 | Drag back and forth | 4-L, C | length, colour | `07 00 00` |
| 8 | Slide | I, W | brightness, colour | `08 ff 01` |
| 9 | YO-YO | I, C \| (4-S)<<4 | brightness, speed, colour | `09 3f 30` |
| 10 | Marbles | I, 4-S | brightness, speed | `0a aa 01` |
| 11 | Flying star | I, C | brightness | `0b 00 00` |

All twelve effect numbers were captured. The rule for how AA and BB are built is **from code**
(function `FUN_00418a10`) and agrees with every capture. The list of controls for *Drag back and forth*
and *Marbles* comes from the code, not from a clean screenshot of the vendor program.

## Colours

Colours are plain `RR GG BB`. Any 24-bit value works.

**Fixed colour** (used when C = 0): `0c RR GG BB`.

**Colour loop** (used when C = 2): `10 00 18`, then one 32-byte block: eight colours (24 bytes), then
eight zero bytes. Default:

| # | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| colour | `ff0000` | `00ff00` | `0000ff` | `ffff00` | `ff00ff` | `00ffff` | `ff8000` | `ffffff` |

**DPI stage colours**: `10 01 18`, same layout. Defaults of the vendor program:
`ff0000 00ff00 0000ff ffff00 ff00ff 00ffff ff5300 ffffff` (stages 7 and 8 cannot be selected).

*Neon*, *Wave*, *Marbles* and *Flying star* offer no colour choice.

## Related

* *Light effect switch* can be put on a button (`0b 00 00 00`, [buttons](06-buttons.md)).
* The app's mouse drawing is an illustration, not a simulation of the effect.
