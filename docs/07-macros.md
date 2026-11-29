# 7. Macros

## Linking a button

The button's slot is `09 00 NN 00`, where NN counts the macro buttons: 1, 2, 3 in button order. At most
three (from code). Only NN = 1 was captured.

## Upload

    13 NN 80   + 4 blocks = 128 bytes

sent after the button table, once per macro button.

## Data

    loops (u16, BIG endian)  event  event  ...  zero padding

`loops` is 1..255 in the apps. The **delay stored in an event is the pause after it**.

### Key event, delay below 1271 ms (2 bytes)

    T  KEY

| | |
|---|---|
| `KEY` | HID keyboard usage |
| `T` for a press | `(delay // 10) \| 0x01` |
| `T` for a release | `(delay // 10) \| 0x81` |

Bit 7 marks a release. The low bit is always set by the program, so short delays are in effect rounded
to odd multiples of 10 ms. Minimum 10 ms.

### Key event, delay of 1271 ms or more (6 bytes)

    t  KEY  00 01  HI LO

`HI LO` = `delay // 20` (big endian), `t` = `((delay % 20) + 5) // 10`, plus `0x80` for a release.

### Mouse movement (6 bytes)

    T  fb  XL XH  YL YH

`T` = `delay // 10`; X and Y are signed 16-bit **little** endian; positive is right / down.
Only delays below 1271 ms are supported here.

Limit: 128 bytes including the loop count. Recording of mouse clicks inside macros was not examined.
Modifier keys can be recorded in the app as usages `e0`..`e7`; that was not tested on hardware.

## Captured examples

Type A, B, C three times:

    00 03 01 04 81 04 01 05 81 05 01 06 81 06

The same followed by *A, pause about 2.2 s, B*, then a movement of X 100, Y 50:

    00 03 01 04 81 04 01 05 81 05 01 06 81 06
    0f 04  81 04 00 01 00 6f  0f 05  81 05  01 fb 64 00 32 00

Reading it: `0f 04` press A, wait about 150 ms; `81 04 00 01 00 6f` release A, wait 0x6f x 20 ms + 10 ms;
`01 fb 64 00 32 00` move (+100, +50).
