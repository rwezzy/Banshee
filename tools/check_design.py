"""Verify the frozen v1 test patterns and the timing budget, without board firmware."""
from math import gcd
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
HEADER = struct.Struct("<4sBBHIIQQ")


def inspect(name, kind, length):
    raw = (ROOT / "contracts" / name).read_bytes()
    magic, version, actual_kind, plen, seq, epoch, index, us = HEADER.unpack_from(raw)
    assert (magic, version, actual_kind, plen, seq, index) == (b"BNS1", 1, kind, length, 0, 0)
    assert len(raw) == HEADER.size + plen + 4
    assert int.from_bytes(raw[-4:], "little") == zlib.crc32(raw[:-4])
    return raw[HEADER.size:-4], epoch, us


def check():
    pcm, epoch, us = inspect("fpga-audio-v1.bin", 1, 1920)
    assert (epoch, us) == (0, 0)
    for n in range(160):
        word = pcm[n*12:(n+1)*12]
        values = [int.from_bytes(word[i:i+3], "little", signed=True) for i in range(0, 12, 3)]
        assert values == [-8388608, 8388607, -1, n]
    grid, epoch, us = inspect("tof-v1.bin", 2, 260)
    assert epoch > 0 and us > 0 and grid[:4] == bytes((0, 8, 8, 0))
    zones = list(struct.iter_unpack("<hBB", grid[4:]))
    assert zones[0] == (-1, 0, 0)
    assert all(zone == (800 + i, 5, 1) for i, zone in enumerate(zones[1:], 1))
    oscillator, toggles = 27_000_000, 16_000 * 64 * 2
    period = oscillator // gcd(oscillator, toggles)
    accumulator, previous = 0, 0
    spacings = []
    for tick in range(1, period+1):
        accumulator += toggles
        if accumulator >= oscillator:
            accumulator -= oscillator
            spacings.append(tick-previous)
            previous = tick
    assert (period, len(spacings), set(spacings), accumulator) == (3375, 256, {13, 14}, 0)
    line = (HEADER.size + len(pcm) + 4) * 100
    usb = line + 20 * (HEADER.size + len(grid) + 4)
    assert line < 3_000_000 // 10 and usb < 250_000
    print(f"{len(spacings)} clock toggles in {period} ticks; UART {line:,} B/s; USB {usb:,} B/s before health/sync.")


if __name__ == "__main__":
    check()
