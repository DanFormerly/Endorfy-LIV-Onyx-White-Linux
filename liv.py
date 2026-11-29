#!/usr/bin/env python
"""Endorfy LIV Onyx White (USB 3738:00b4) on Linux: protocol, USB access and settings.

    liv.py apply PROFILE.json      send a saved profile to the mouse

The mouse's settings cannot be read back by this tool: a profile is sent as a whole.
"""
import copy, ctypes, fcntl, glob, json, os, struct, sys, time

# ---------------------------------------------------------------- commands
KEY = b"FB1567"
ADD = (0x25, -10, -0x1c, 0x76, 0x47, 0x54, -0x1a, 0x76)
ORDER = (5, 4, 7, 6, 1, 0, 3, 2)
XOR = (0, *KEY, 0)


def command(cmd, *args):
    """A plain 8-byte command; the last byte makes the sum 0xff."""
    body = [cmd, *args] + [0] * (6 - len(args))
    return bytes(body + [(0xff - sum(body)) & 0xff])


def scramble(plain):
    q = [plain[ORDER[i]] ^ XOR[i] for i in range(8)]
    return bytes((((q[i] << 3) | (q[(i + 1) % 8] >> 5)) + ADD[i]) & 0xff for i in range(8))


def unscramble(wire):
    r = [(wire[i] - ADD[i]) & 0xff for i in range(8)]
    plain = bytearray(8)
    for i in range(8):
        plain[ORDER[i]] = (((r[i] >> 3) | (r[i - 1] << 5)) & 0xff) ^ XOR[i]
    return bytes(plain)


# ---------------------------------------------------------------- settings
# sensor code for each DPI/100 (index 0 is unused)
DPI_CODES = [
    80, 0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27,
    29, 30, 31, 32, 33, 35, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 48, 50, 51, 52, 53, 54, 56,
    57, 58, 59, 60, 62, 63, 64, 65, 66, 68, 69, 70, 71, 72, 74, 75, 76, 77, 78, 80, 81, 82, 83,
    84, 86, 87, 88, 89, 90, 92, 93, 94, 95, 96, 98, 99, 100, 101, 102, 104, 105, 106, 107, 108,
    110, 111, 112, 113, 114, 116, 117, 118, 119, 120, 122, 123, 124, 125, 126, 128, 129, 130,
    131, 132, 134, 135, 136, 137, 138, 140, 141, 142, 143
]
EFFECTS = ["Off", "Standard", "Breathing", "Neon", "Wave", "Key reaction", "Trailing",
           "Drag back and forth", "Slide", "YO-YO", "Marbles", "Flying star"]
# which controls each effect has
CONTROLS = {0: "", 1: "brightness color", 2: "speed color", 3: "brightness speed",
            4: "brightness speed", 5: "brightness color", 6: "length color", 7: "length color",
            8: "brightness color", 9: "brightness speed color", 10: "brightness speed",
            11: "brightness"}
POLLING = {125: 8, 250: 4, 500: 2, 1000: 1}
BUTTON_NAMES = ["Left button", "Right button", "Wheel button", "Front side", "Rear side", "Top button"]
ACTIONS = {
    "Mouse": {"Left click": "0100f000", "Right click": "0100f100", "Middle click": "0100f200",
              "Back": "0100f300", "Forward": "0100f400", "Double click": "0af03202",
              "Triple click": "0af03203", "Scroll up": "04000100", "Scroll down": "04000200"},
    "DPI and rate": {"DPI cycle": "07000300", "DPI +": "07000100", "DPI -": "07000200",
                     "Sniper": "07000402", "Polling rate cycle": "05000300"},
    "Media": {"Play / pause": "0300cd00", "Next track": "0300b500", "Previous track": "0300b600",
              "Stop": "0300b700", "Volume +": "0300e900", "Volume -": "0300ea00", "Mute": "0300e200"},
    "Shortcuts": {"Copy": "00010600", "Cut": "00011b00", "Paste": "00011900", "Select all": "00010400",
                  "Find": "00010900", "Save": "00011600", "Close window": "00043d00",
                  "Show desktop": "00080700", "Run command": "00081500"},
    "Other": {"Light effect switch": "0b000000", "Disabled": "00000000"},
}
CODE_NAMES = {code: name for group in ACTIONS.values() for name, code in group.items()}
# slots 6..31 of the button table, as the vendor app sends them (nothing to do with the six buttons)
REST = bytes.fromhex(
    "00001f0000002000"
    "0100f400000022000000230001 00f300000024000000250004000100 04000200"
    "000b000000000000000000000000000000000000000000000000000000000000"
    "000000000000000000000000000000000000000000000000 0400010004000200")

COLORS = ["#ff0000", "#00ff00", "#0000ff", "#ffff00", "#ff00ff", "#00ffff", "#ff8000", "#ffffff"]
DEFAULT = {
    "light": {"effect": 4, "brightness": 255, "speed": 3, "length": 2, "loop": True,
              "color": "#ff0000", "palette": COLORS},
    "dpi": {"count": 6, "stages": [400, 800, 1000, 1500, 2000, 3000],
            "colors": ["#ff0000", "#00ff00", "#0000ff", "#ffff00", "#ff00ff", "#00ffff"]},
    "polling": 1000,
    "response": 4,
    "buttons": [{"code": c} for c in ("0100f000", "0100f100", "0100f200", "0100f400", "0100f300",
                                      "07000300")],
}


def rgb(color):
    return bytes.fromhex(color.lstrip("#"))


def block(data, size=32):
    if len(data) > size:
        raise ValueError("block too long")
    return data.ljust(size, b"\0")


def light_command(light):
    mode, bright, speed = light["effect"], light["brightness"], light["speed"]
    color = 2 if light["loop"] else 0
    length = 4 - light["length"]
    a, b = {0: (0, 0), 1: (bright, color), 2: (speed, color), 3: (speed, bright), 4: (speed, bright),
            5: (bright, color), 6: (length, color), 7: (length, color), 8: (bright, int(light["loop"])),
            9: (bright, color | (4 - speed) << 4), 10: (bright, 4 - speed), 11: (bright, color)}[mode]
    return command(0x0d, mode, a, b)


def macro_data(macro):
    """Loop count, then events. An event's delay is the pause after it, in milliseconds."""
    out = bytearray(struct.pack(">H", macro["loops"]))
    for event in macro["events"]:
        delay = event["delay"]
        if event["type"] == "move":
            if not 0 <= delay < 1271:
                raise ValueError("A mouse movement can only be followed by up to 1270 ms")
            out += bytes((max(delay, 10) // 10, 0xfb)) + struct.pack("<hh", event["x"], event["y"])
            continue
        release = event["type"] == "release"
        if delay < 1271:
            out += bytes((max(delay, 10) // 10 | (0x81 if release else 1), event["key"]))
        else:
            low = (delay % 20 + 5) // 10 | (0x80 if release else 0)
            out += bytes((low, event["key"], 0, 1)) + struct.pack(">H", delay // 20)
    if len(out) > 128:
        raise ValueError("Macro is too long for the mouse (128 bytes)")
    return block(bytes(out), 128)


def check(profile):
    """Raise ValueError for a profile that should not be sent."""
    if not any(b.get("code") == "0100f000" for b in profile["buttons"]):
        raise ValueError("No button is set to Left click, so you could not click anything.")
    macros = [b["macro"] for b in profile["buttons"] if "macro" in b]
    if len(macros) > 3:
        raise ValueError("The mouse can hold macros on three buttons at most.")
    for macro in macros:
        if not macro["events"]:
            raise ValueError("A button has an empty macro.")
        macro_data(macro)


def messages(profile, status=(0x02, 0x0f, 0xf2), stage=1):
    """The whole upload as a list of ("cmd", 8 plain bytes) and ("data", 32 bytes).

    stage: the DPI stage (1-based) that is active after the upload.
    """
    check(profile)
    light, dpi = profile["light"], profile["dpi"]
    out = []
    cmd = lambda *a: out.append(("cmd", command(*a)))
    data = lambda d: out.extend(("data", block(d[i:i + 32])) for i in range(0, len(d), 32))

    cmd(0x03, *status, 0x40)
    cmd(0x02, 1)
    cmd(0x01, POLLING[profile["polling"]])
    cmd(0x0b, min(max(stage, 1), dpi["count"]))
    cmd(0x0c, *rgb(light["color"]))
    out.append(("cmd", light_command(light)))
    cmd(0x10, 0, 0x18)
    data(b"".join(map(rgb, light["palette"])))
    cmd(0x10, 1, 0x18)
    stage_colors = dpi["colors"] + ["#ff5300", "#ffffff"]
    data(b"".join(map(rgb, stage_colors)))
    cmd(0x11, dpi["count"], 8)
    data(bytes(DPI_CODES[v // 100] for v in dpi["stages"]) + bytes((0x4c, 0x8f)))

    table, macros = bytearray(), []
    for button in profile["buttons"]:
        if "macro" in button:
            macros.append(button["macro"])
            table += bytes((0x09, 0, len(macros), 0))
        else:
            table += bytes.fromhex(button["code"])
    table += REST
    cmd(0x12, 1, 0x40)
    data(bytes(table[:64]))
    cmd(0x12, 2, 0x40)
    data(bytes(table[64:128]))
    for number, macro in enumerate(macros, 1):
        cmd(0x13, number, 0x80)
        data(macro_data(macro))
    cmd(0x10, 3, 0x0c)
    data(b"\xff")
    cmd(0x04, 0, profile["response"])
    cmd(0x08, 0xaa, 0xcc, 0xee)
    cmd(0x07, 0, 0xc0)
    return out


# ---------------------------------------------------------------- USB (usbfs, no extra packages)
CONTROL, BULK, CLAIM, RELEASE = 0xC0185500, 0xC0185502, 0x8004550F, 0x80045510
INTERFACE, ENDPOINT = 2, 0x03


def find():
    """Device node of the mouse, or None."""
    for d in glob.glob("/sys/bus/usb/devices/*"):
        try:
            with open(d + "/idVendor") as v, open(d + "/idProduct") as p:
                if (v.read().strip(), p.read().strip()) != ("3738", "00b4"):
                    continue
            with open(d + "/busnum") as bus, open(d + "/devnum") as dev:
                return "/dev/bus/usb/%03d/%03d" % (int(bus.read()), int(dev.read()))
        except OSError:
            continue


class Mouse:
    def __enter__(self):
        node = find()
        if not node:
            raise OSError("The mouse is not connected.")
        self.fd = os.open(node, os.O_RDWR)
        try:
            fcntl.ioctl(self.fd, CLAIM, struct.pack("I", INTERFACE))
        except OSError:
            os.close(self.fd)
            raise
        return self

    def __exit__(self, *exc):
        try:
            fcntl.ioctl(self.fd, RELEASE, struct.pack("I", INTERFACE))
        finally:
            os.close(self.fd)

    def _control(self, request_type, request, data):
        buf = ctypes.create_string_buffer(data, 8)
        arg = struct.pack("BBHHHIP", request_type, request, 0x0300, INTERFACE, 8, 1000, ctypes.addressof(buf))
        fcntl.ioctl(self.fd, CONTROL, bytearray(arg), True)
        time.sleep(0.02)
        return buf.raw

    def command(self, plain):
        self._control(0x21, 9, scramble(plain))

    def status(self):
        self.command(command(0x83))
        reply = unscramble(self._control(0xa1, 1, bytes(8)))
        if reply[0] != 0x83:
            raise OSError("The mouse gave an unexpected answer; nothing was changed.")
        return tuple(reply[1:4])

    def stage(self):
        """The active DPI stage, 1-based."""
        self.command(command(0x8b))
        reply = unscramble(self._control(0xa1, 1, bytes(8)))
        if reply[0] != 0x8b:
            raise OSError("The mouse gave an unexpected answer; nothing was changed.")
        return reply[1]

    def data(self, chunk):
        buf = ctypes.create_string_buffer(chunk, len(chunk))
        arg = struct.pack("IIIP", ENDPOINT, len(chunk), 1000, ctypes.addressof(buf))
        fcntl.ioctl(self.fd, BULK, bytearray(arg), True)
        time.sleep(0.01)


def apply(profile):
    check(profile)
    with Mouse() as mouse:
        status, stage = mouse.status(), mouse.stage()      # read first, so Apply keeps your stage
        for kind, value in messages(profile, status, stage):
            mouse.command(value) if kind == "cmd" else mouse.data(value)


def load(path):
    with open(path) as f:
        return {**copy.deepcopy(DEFAULT), **json.load(f)}


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] != "apply":
        raise SystemExit(__doc__)
    try:
        apply(load(sys.argv[2]))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
    print("Sent", sys.argv[2])
