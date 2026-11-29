# 6. Buttons

## Table

32 slots of 4 bytes = 128 bytes, sent as two halves:

    12 01 40   + 2 blocks (slots 0..15)
    12 02 40   + 2 blocks (slots 16..31)

| Slot | Physical button | Default |
|---|---|---|
| 0 | left | `01 00 f0 00` |
| 1 | right | `01 00 f1 00` |
| 2 | wheel click | `01 00 f2 00` |
| 3 | front side | `01 00 f4 00` (Forward) |
| 4 | rear side | `01 00 f3 00` (Back) |
| 5 | top, behind the wheel | `07 00 03 00` (DPI cycle) |

Slots 6..31 are not buttons you can change in the vendor program. Send them as they are:

| slots | | | | | | | | |
|---|---|---|---|---|---|---|---|---|
| 0..7 | `0100f000` | `0100f100` | `0100f200` | `0100f400` | `0100f300` | `07000300` | `00001f00` | `00002000` |
| 8..15 | `0100f400` | `00002200` | `00002300` | `0100f300` | `00002400` | `00002500` | `04000100` | `04000200` |
| 16..23 | `000b0000` | `00000000` | `00000000` | `00000000` | `00000000` | `00000000` | `00000000` | `00000000` |
| 24..31 | `00000000` | `00000000` | `00000000` | `00000000` | `00000000` | `00000000` | `04000100` | `04000200` |

(Slots 0..5 above show the defaults.)

## Action encoding

| Byte 0 | Type | Bytes 1..3 |
|---|---|---|
| `00` | keyboard key (all zero = disabled) | modifiers, HID usage, `00` |
| `01` | mouse button | `00`, button `f0` left `f1` right `f2` middle `f3` back `f4` forward, `00` |
| `03` | consumer (media) key | `00`, usage, `00` |
| `04` | scroll | `00`, `01` up or `02` down, `00` |
| `05` | polling rate | `00`, `03` cycle, `00` |
| `07` | DPI | `00`, `01` up, `02` down, `03` cycle, `00`; sniper is `00 04 02` |
| `09` | macro | `00`, macro number, `00` |
| `0a` | repeated click | button `f0`, interval `32`, count (2 or 3) |
| `0b` | light effect switch | zeros |

Modifier bits of type `00`: `01` Ctrl, `02` Shift, `04` Alt, `08` Win/Super (left-hand keys).
Key = USB HID keyboard usage, e.g. `04` = A. Example: Ctrl+Shift+A = `00 03 04 00`.

Sniper's last byte (`02`) was seen with that one value only; its meaning is not known.

## Actions offered by the app

| Group | Action | Bytes | Status |
|---|---|---|---|
| Mouse | Left click | `01 00 f0 00` | captured |
| Mouse | Right click | `01 00 f1 00` | captured |
| Mouse | Middle click | `01 00 f2 00` | captured |
| Mouse | Back | `01 00 f3 00` | captured |
| Mouse | Forward | `01 00 f4 00` | captured |
| Mouse | Double click | `0a f0 32 02` | captured |
| Mouse | Triple click | `0a f0 32 03` | captured |
| Mouse | Scroll up | `04 00 01 00` | captured |
| Mouse | Scroll down | `04 00 02 00` | captured |
| DPI and rate | DPI cycle | `07 00 03 00` | captured |
| DPI and rate | DPI + | `07 00 01 00` | captured |
| DPI and rate | DPI - | `07 00 02 00` | **derived, not captured** |
| DPI and rate | Sniper | `07 00 04 02` | captured |
| DPI and rate | Polling rate cycle | `05 00 03 00` | captured |
| Media | Play / pause | `03 00 cd 00` | captured |
| Media | Next track | `03 00 b5 00` | captured |
| Media | Previous track | `03 00 b6 00` | **derived, not captured** |
| Media | Stop | `03 00 b7 00` | **derived, not captured** |
| Media | Volume + | `03 00 e9 00` | captured |
| Media | Volume - | `03 00 ea 00` | captured |
| Media | Mute | `03 00 e2 00` | **derived, not captured** |
| Shortcuts | Copy | `00 01 06 00` | captured |
| Shortcuts | Cut | `00 01 1b 00` | **derived, not captured** |
| Shortcuts | Paste | `00 01 19 00` | captured |
| Shortcuts | Select all | `00 01 04 00` | captured |
| Shortcuts | Find | `00 01 09 00` | captured |
| Shortcuts | Save | `00 01 16 00` | **derived, not captured** |
| Shortcuts | Close window | `00 04 3d 00` | captured |
| Shortcuts | Show desktop | `00 08 07 00` | captured |
| Shortcuts | Run command | `00 08 15 00` | captured |
| Other | Light effect switch | `0b 00 00 00` | captured |
| Other | Disabled | `00 00 00 00` | captured |

The vendor program has more entries that were not mapped (browser and office keys, *Send Gun* /
fire functions, mode switch).

## Rules enforced by `liv.py`

* at least one button must be *Left click*
* at most three buttons can have macros

## Linux tip: use a button as a key of its own

A side button reports as an ordinary mouse button. `hwdb` can turn it into a key without touching the
mouse, for example for push-to-talk (`/etc/udev/hwdb.d/70-side-button.hwdb`):

    evdev:input:b0003v3738p00B4*
     KEYBOARD_KEY_90005=scrolllock
