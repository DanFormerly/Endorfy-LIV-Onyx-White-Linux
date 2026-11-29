# 1. Hardware and USB transport

## Device

| Field | Value |
|---|---|
| Vendor id / product id | `0x3738` / `0x00b4` |
| Manufacturer / product strings | `E-Signal` / `LIV` |
| `bcdUSB` / `bcdDevice` | 2.00 / 3.01 |
| Speed | full speed (12 Mbit/s) |
| Power | bus powered, 100 mA, remote wakeup |
| Serial number | none |
| Sensor (vendor `Data.ini`) | PixArt PAW3311 |

## Interfaces

| Interface | HID class | Endpoint | Max packet / interval | Role |
|---|---|---|---|---|
| 0 | boot mouse | `0x81` IN | 16 / 1 | movement and buttons |
| 1 | HID | `0x82` IN | 32 / 2 | keyboard, system, consumer, vendor reports |
| 2 | HID | `0x03` OUT | 64 / 4 | **configuration** |

Linux binds `usbhid` to interfaces 0 and 1. Interface 2 has no IN endpoint, so no driver takes it and
there is no `hidraw` node for it. That is why this project talks to it through usbfs
(`/dev/bus/usb/BBB/DDD`): claim interface 2, do transfers, release. The mouse keeps working meanwhile.

## Report descriptor of interface 2 (28 bytes)

    06 00 ff  0a 00 ff  a1 01  15 00  26 ff 00  75 08
    95 20  09 21  91 02          output report, 32 bytes
    95 08  09 22  b1 02  c0      feature report, 8 bytes

No report ids. These are the only two things the configuration protocol uses.

## The two transfers

**Command: feature report, 8 bytes** (control transfer)

| | send (`SET_REPORT`) | receive (`GET_REPORT`) |
|---|---|---|
| `bmRequestType` | `0x21` | `0xA1` |
| `bRequest` | `0x09` | `0x01` |
| `wValue` | `0x0300` | `0x0300` |
| `wIndex` | `2` | `2` |
| `wLength` | `8` | `8` |

**Data block: output report, 32 bytes**, written to interrupt endpoint `0x03`.

The vendor program waits about 20 ms after each command and 10 ms after data; `liv.py` does the same.

## Input reports (for completeness)

Interface 0, 7 bytes: `buttons(1)  X(int16 LE)  Y(int16 LE)  wheel(int8)  horizontal wheel(int8)`.

Report descriptors of interfaces 0 and 1:

    interface 0
    05 01 09 02 a1 01 09 01 a1 00 05 09 15 00 25 01 19 01 29 05 75 01 95 05 81 02 95 03 81 01 05 01
    16 01 80 26 ff 7f 09 30 09 31 75 10 95 02 81 06 15 81 25 7f 09 38 75 08 95 01 81 06 05 0c 0a 38
    02 95 01 81 06 c0 c0

    interface 1   (report ids 1 keyboard, 2 system, 3 consumer, 6 vendor page 0xff01)
    05 01 09 06 a1 01 85 01 05 07 19 e0 29 e7 15 00 25 01 75 01 95 08 81 02 19 00 2a ff 00 15 00 26
    ff 00 75 08 95 0e 81 00 c0 05 01 09 80 a1 01 85 02 19 81 29 83 15 00 25 01 75 01 95 03 81 02 95
    05 81 01 c0 05 0c 09 01 a1 01 85 03 19 00 2a ff 02 15 00 26 ff 02 75 10 95 01 81 00 c0 06 01 ff
    0a 01 ff a1 01 85 06 15 00 26 ff 00 09 2f 75 08 95 03 81 00 c0

Button actions such as keyboard shortcuts and media keys arrive on interface 1 as ordinary reports,
so they work on Linux with no driver once stored in the mouse.
