#!/usr/bin/env python
"""Print the configuration traffic of the mouse from a Linux usbmon capture.

    decode.py CAPTURE.pcapng

Capture only the mouse (other devices on the same bus may be sensitive, e.g. microphones):
    lsusb -d 3738:00b4        # gives bus B and device D
    dumpcap -i usbmonB -w - | tshark -r - -Y 'usb.device_address == D' -w capture.pcapng
"""
import os, struct, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from liv import unscramble


def packets(path):
    """Packet bytes of every Enhanced Packet Block."""
    blob, offset = open(path, "rb").read(), 0
    while offset + 12 <= len(blob):
        kind, size = struct.unpack_from("<II", blob, offset)
        if size < 12 or offset + size > len(blob):
            break
        if kind == 6:
            captured = struct.unpack_from("<I", blob, offset + 20)[0]
            yield blob[offset + 28:offset + 28 + captured]
        offset += size


def main(path):
    waiting = set()
    for p in packets(path):
        urb, event, transfer, endpoint, data = p[:8], chr(p[8]), p[9], p[10], p[64:]   # usbmon header
        if transfer == 2:                                       # control
            if event == "S":
                setup = p[40:48]
                if setup[:2] == b"\x21\x09" and len(data) == 8:
                    print("SET ", data.hex(" "), "  plain:", unscramble(data).hex(" "))
                elif setup[:2] == b"\xa1\x01":
                    waiting.add(urb)
            elif urb in waiting:
                waiting.discard(urb)
                print("GET ", data.hex(" "), "  plain:", unscramble(data).hex(" "))
        elif transfer == 1 and endpoint == 0x03 and data:       # interrupt OUT
            print("DATA", data.hex(" "))


if __name__ == "__main__":
    main(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
