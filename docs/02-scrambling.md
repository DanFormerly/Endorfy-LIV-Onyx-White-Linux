# 2. Command scrambling

## Plain command

Eight bytes:

| byte | 0 | 1 .. 6 | 7 |
|---|---|---|---|
| meaning | command | parameters, unused ones `00` | checksum |

The checksum makes the sum of all eight bytes equal `0xff` modulo 256:

    checksum = (0xff - sum(bytes 0..6)) & 0xff

Only the 8-byte feature reports are scrambled. The 32-byte data blocks are sent **in the clear**.

## Key

The key is the six ASCII characters of `Password=` in the vendor program's `Data.ini`:

    FB1567  =  46 42 31 35 36 37

## Scramble (host to mouse)

Let `p` be the plain bytes.

1. Reorder: `q = [p5, p4, p7, p6, p1, p0, p3, p2]`
2. XOR `q1..q6` with the six key bytes. `q0` and `q7` are not XORed.
3. Rotate the whole 64-bit string left by 3 bits and add a constant to each byte (mod 256):
   `out[i] = ((q[i] << 3 | q[(i+1) % 8] >> 5) + add[i]) & 0xff`

| i | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| add | +0x25 | -0x0a | -0x1c | +0x76 | +0x47 | +0x54 | -0x1a | +0x76 |

## Unscramble (mouse to host)

1. `r[i] = (in[i] - add[i]) & 0xff`
2. `q[i] = (r[i] >> 3 | r[(i-1) % 8] << 5) & 0xff`
3. XOR `q1..q6` with the key
4. `p5=q0, p4=q1, p7=q2, p6=q3, p1=q4, p0=q5, p3=q6, p2=q7`

Replies to reads are scrambled the same way. Their checksum byte is not filled in.

## Reference code

```python
KEY = b"FB1567"
ADD = (0x25, -10, -0x1c, 0x76, 0x47, 0x54, -0x1a, 0x76)
ORDER = (5, 4, 7, 6, 1, 0, 3, 2)
XOR = (0, *KEY, 0)

def scramble(p):
    q = [p[ORDER[i]] ^ XOR[i] for i in range(8)]
    return bytes((((q[i] << 3) | (q[(i + 1) % 8] >> 5)) + ADD[i]) & 0xff for i in range(8))

def unscramble(w):
    r = [(w[i] - ADD[i]) & 0xff for i in range(8)]
    p = bytearray(8)
    for i in range(8):
        p[ORDER[i]] = (((r[i] >> 3) | (r[i - 1] << 5)) & 0xff) ^ XOR[i]
    return bytes(p)
```

## Test vectors

| plain | on the wire |
|---|---|
| `83 00 00 00 00 00 00 7c` | `27 27 d5 ff f4 fd 9e 76` |
| `03 02 0f f2 40 00 00 b9` | `25 2d bd ff 00 02 0e ee` |
| `01 01 00 00 00 00 00 fd` | `27 2b dd ff e8 0d 9e 76` |
| `0c ff 00 00 00 00 00 f4` | `27 2b 95 04 98 25 9e 76` |
| `0d 04 03 ff 00 00 00 ec` | `27 2b 55 ff d0 32 26 8e` |
| `07 00 c0 00 00 00 00 38` | `27 29 b5 ff f0 dd a4 76` |
