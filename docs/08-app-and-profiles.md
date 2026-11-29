# 8. App and profile format

## App

`studio.py` has three tabs: Lighting, Performance, Buttons. The footer holds the profile controls and
*Apply to mouse*. Two dots show whether the profile is saved and whether it is what you last sent.
*Save* writes the file; *Apply* sends it and does not save it.

Profiles are JSON files in `~/.config/endorfy-liv-studio/profiles/` (or under `$XDG_CONFIG_HOME`).
A profile named `My settings` is opened first if present.

## Profile format

```json
{
  "light": {
    "effect": 4,
    "brightness": 255,
    "speed": 3,
    "length": 2,
    "loop": true,
    "color": "#ff0000",
    "palette": [
      "#ff0000",
      "#00ff00",
      "#0000ff",
      "#ffff00",
      "#ff00ff",
      "#00ffff",
      "#ff8000",
      "#ffffff"
    ]
  },
  "dpi": {
    "count": 6,
    "stages": [
      400,
      800,
      1000,
      1500,
      2000,
      3000
    ],
    "colors": [
      "#ff0000",
      "#00ff00",
      "#0000ff",
      "#ffff00",
      "#ff00ff",
      "#00ffff"
    ]
  },
  "polling": 1000,
  "response": 4,
  "buttons": [
    {
      "code": "0100f000"
    },
    {
      "code": "0100f100"
    },
    {
      "code": "0100f200"
    },
    {
      "code": "0100f400"
    },
    {
      "code": "0100f300"
    },
    {
      "code": "07000300"
    }
  ]
}
```

| Key | Values |
|---|---|
| `light.effect` | 0..11 ([lighting](04-lighting.md)) |
| `light.brightness` | 0..255 |
| `light.speed`, `light.length` | 0..4 |
| `light.loop` | `true` colour loop, `false` fixed colour |
| `light.color`, `light.palette` | `#rrggbb`; palette has 8 |
| `dpi.count` | 1..6 |
| `dpi.stages` | 6 values, 100..12000 in steps of 100 |
| `dpi.colors` | 6 colours |
| `polling` | 125, 250, 500, 1000 |
| `response` | 1..20 |
| `buttons` | 6 entries in slot order: `{"code": "8 hex digits"}` or `{"macro": {...}}` |

A macro:

```json
{"macro": {"loops": 1, "events": [
  {"type": "press", "key": 4, "delay": 10},
  {"type": "release", "key": 4, "delay": 10},
  {"type": "move", "x": 100, "y": 0, "delay": 10}
]}}
```

## The vendor program's `profile.bin`

`C:\Program Files (x86)\ENDORFY\LIV Onyx White\Data\profile.bin` (59088 bytes) holds what you last
set in the Windows program. This project has no importer, but you can read your values from it.
Integers are 32-bit little endian.

| Offset | Content | Confidence |
|---|---|---|
| `0x80` | polling: 0..3 = 125, 250, 500, 1000 Hz | from code |
| `0x84` | active DPI stage, 0-based | matches `0b` / `8b` |
| `0x88` | 8 x DPI / 100 | confirmed |
| `0xd0` | 8 x stage colour (R G B 0) | confirmed |
| `0xf0` | effect number | confirmed |
| `0xf4` | brightness | from code |
| `0xf8` | speed | from code |
| `0xfc` | 0 fixed colour, 1 loop | from code |
| `0x100` | trail length | from code |
| `0x104` | fixed colour R G B | confirmed |
| `0x110` | 8 x loop colour (R G B 0) | from code |
| `0x138` | click response (byte) | inferred |
| `0x139` | number of DPI stages (byte) | from code |
| `0x219 + n * 0x72c` | action of button n (vendor's own numbering) | partly understood |

`Data/Default.pbin` beside it has the factory profile of the program, in the same layout.
