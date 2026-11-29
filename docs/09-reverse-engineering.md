# 9. How it was reverse engineered

## Material (not included here)

* Vendor package *LIV Onyx White* software, EY6A021, 2025-03-19, from
  [endorfy.com](https://endorfy.com/en/pages/software-2)
  * zip SHA-256 `b5b2b93539f1a69949ef5064410482dfa8b6bcb3133d93ae3186603fc037d23e`
  * installer SHA-256 `de23fbe171bd03140319f03363a806ef15890d9095c38ef8210c0962621e71a9`
* Inno Setup installer, unpacked with `innoextract`: `MouseDriver.exe` (32-bit), `MSDriver.dll`,
  `Data.ini`, XML layouts

Get the right package: the *black* LIV software expects `3738:00b3` and reports
"Mouse Not Connected" for the white mouse.

## Setup

1. Windows (Tiny11) in VirtualBox, the mouse passed through over USB.
2. Capture on the Linux host with `usbmon`, filtered to the mouse only.
3. Change **one thing**, press *Apply*, compare with the screen.

Practical traps with a passed-through mouse:

* The guest pointer may look frozen although the guest receives movement. Turning on *pointer trails*
  in Windows forces it to draw the pointer itself.
* The host loses the mouse, including anything bound to its buttons.
* The capture file is written in buffered chunks: move the mouse to flush the last messages.
* **The vendor program does not read the mouse.** It shows its own file. Back up your settings before
  the first Apply: they cannot be recovered from the mouse by this method.

## Static analysis

`MSDriver.dll` only forwards: `SetFeature` / `GetFeature` (report id 0 + 8 bytes) and `WriteUSB`
(32 bytes). The work is in `MouseDriver.exe`, decompiled with Ghidra:

| Function | Role |
|---|---|
| `FUN_004146c0` | scramble |
| `FUN_004147c0` | unscramble |
| `FUN_004195e0` | status handshake (`83`, `03`) |
| `FUN_00418a10` | polling, stage, colour, effect, trailing commands |
| `FUN_00419790` | colour tables, DPI codes (sensor id `0xcef` = 3311 branch) |
| `FUN_0041aa80` | button table and macros |

## Decoding a capture

    ./tools/decode.py capture.pcapng

## How the implementation was checked

`liv.py` was compared with recordings of the vendor program:

* its default profile produces the same messages as a recorded default *Apply* (with stage 2)
* the captured macro bytes are reproduced exactly
* on hardware, a profile converted from an existing `profile.bin` was sent from Linux and its owner
  confirmed the settings were back

The app's newer choices (other effects, remapped buttons, macros sent from Linux) are checked against
the recordings only, not all tried on the mouse.

The recordings contain personal use of a PC and are not published.

## Open questions

* meaning of `02 0f f2` in the status, of `02 01`, `10 03 0c`, `08 aa cc ee`, `07 00 c0`
* the sniper action's parameter
* lift-off distance
* whether `8b` still reports correctly after the stage is changed with the DPI button
* the black variant and the wireless models
