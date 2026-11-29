# Endorfy LIV Studio

Linux settings app and protocol documentation for the wired **Endorfy LIV Onyx White** gaming mouse
(USB `3738:00b4`). The vendor software is Windows only; this project does the same job natively.

![Lighting tab](docs/screenshot.png)

* All 12 lighting effects, brightness, speed, trail length, fixed colour and the 8-colour loop
* Up to 6 DPI stages (100 to 12000), stage colours, polling rate, click response (debounce)
* Remapping of all 6 buttons: mouse, DPI, media, editing shortcuts, any key combination
* Macros with delays and mouse movement
* Profiles, kept on your computer

> **This tool does not read your settings back from the mouse.** It shows its own saved profile, and
> *Apply* replaces everything on the mouse with it. The first Apply therefore overwrites whatever you had
> set up before. If you used the Windows software, your old values are in its `Data/profile.bin`
> (see [docs/08](docs/08-app-and-profiles.md)).

## Compatibility

| Device | USB id | Status |
|---|---|---|
| Endorfy LIV Onyx White, wired (EY6A021) | `3738:00b4` | tested |
| Endorfy LIV black, wired (EY6A020) | `3738:00b3` according to its vendor software | **not supported, not tested** |
| LIV Wireless, LIV Plus Wireless | other | not supported |

Tested on one mouse (firmware `bcdDevice 3.01`) on CachyOS Linux with KDE Plasma.

## Install and run

Needs Linux, Python 3 and PyQt6 (only for the window). No other Python packages.

    sudo cp 70-endorfy-liv.rules /etc/udev/rules.d/          # USB access without root, once
    sudo udevadm control --reload && sudo udevadm trigger
    ./studio.py                                              # the app
    ./liv.py apply my-profile.json                           # or send a profile from the terminal

## Files

| File | What it is |
|---|---|
| `liv.py` | the whole protocol: scrambling, commands, encoding, USB access, command line |
| `studio.py` | the PyQt6 window |
| `70-endorfy-liv.rules` | udev rule |
| `tools/decode.py` | turns a USB capture into readable commands |
| `docs/` | the protocol, byte by byte |

## Documentation

1. [Hardware and USB transport](docs/01-hardware-and-transport.md)
2. [Command scrambling](docs/02-scrambling.md)
3. [Commands and the upload sequence](docs/03-commands.md)
4. [Lighting](docs/04-lighting.md)
5. [Sensitivity, polling and debounce](docs/05-sensitivity.md)
6. [Buttons](docs/06-buttons.md)
7. [Macros](docs/07-macros.md)
8. [App, profile format and the vendor's profile file](docs/08-app-and-profiles.md)
9. [How it was reverse engineered](docs/09-reverse-engineering.md)
10. [A complete upload, every byte](docs/10-full-upload-example.md)

Each claim is marked where it matters: **captured** (seen on the wire), **from code** (read in the
decompiled vendor program but not seen on the wire), or **unknown**.

## Safety

The tool only sends the messages the vendor program sends for *Apply*, plus two reads. It does not
touch firmware. Still, this is unofficial reverse engineering: use it at your own risk.

## Legal

Unofficial project, not affiliated with or endorsed by Endorfy. *Endorfy*, *LIV* and the logo drawn in
the app are trademarks of their owner and are used only to say which hardware this is for. No vendor
files are included. Code and documentation: [MIT](LICENSE), (c) 2026 DanFormerly.
