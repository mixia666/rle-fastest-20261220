import os
from itertools import compress

# Boundary mask via big-integer XOR: byte i of x ^ (x >> 8) is
# data[i] ^ data[i-1] (data[0] for i=0), nonzero exactly at run starts.
MASK_TABLE = bytes([0] + [1] * 255)
# Segment length (run length - 1) -> digit char for runs of 1..9,
# 0 placeholder for longer runs, fixed up afterwards.
DIGIT_TABLE = bytes([49 + i if i < 9 else 0 for i in range(256)])


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    x = int.from_bytes(data, "big")
    mask = (x ^ (x >> 8)).to_bytes(n, "big").translate(MASK_TABLE)
    # segs[0] is b"" (before the first run start); segs[i+1] is a run of
    # zero bytes whose length is (length of run i) - 1.
    segs = mask.split(b"\x01")
    big = {}
    pos = mask.find(b"\x00" * 255)
    last = 0
    ones = 0
    while pos != -1:
        ones += mask.count(b"\x01", last, pos)
        last = pos
        ri = ones - 1
        big[ri] = len(segs[ri + 1]) + 1
        segs[ri + 1] = b"\x00" * 254
        nxt = mask.find(b"\x01", pos)
        if nxt == -1:
            break
        pos = mask.find(b"\x00" * 255, nxt)
    digits = bytes(map(len, segs[1:])).translate(DIGIT_TABLE)
    letters = bytes(compress(data, mask))
    out = bytearray(2 * len(letters))
    out[0::2] = letters
    out[1::2] = digits
    if 0 not in out:
        return bytes(out)
    pieces = bytes(out).split(b"\x00")
    parts = [pieces[0]]
    p = out.find(0)
    i = 1
    while p != -1:
        ri = p // 2
        ln = big.get(ri)
        if ln is None:
            ln = len(segs[ri + 1]) + 1
        parts.append(str(ln).encode())
        parts.append(pieces[i])
        i += 1
        p = out.find(0, p + 1)
    return b"".join(parts)


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(inp)[0]
    with open(os.path.join(inp, name), "rb") as f:
        data = f.read().rstrip(b"\r\n")
    with open(os.path.join(out, name.replace(".in", ".out")), "wb") as f:
        f.write(encode(data))
        f.write(b"\n")


main()
