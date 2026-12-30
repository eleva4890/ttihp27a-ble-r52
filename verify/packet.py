"""Reads a transmitted packet back from the lines that move the carrier: codes -> frequency -> bits -> PDU with a valid CRC (critic review, P0-PACKET-ORACLE).

Independent of the transmitter: whitening, CRC and framing are written from the Bluetooth Core Specification (Vol 6 Part B 2.1, 3.1.1, 3.2), not from the RTL.
The frequency is code x unit (one modulation line moves the oscillator by `unit_khz`, measured by W_rf_sch.fine_mod_lines); a carrier drift of the full packet
limit is added in both directions.  Not covered: the noise and the band limit of a real receiver.  Standard library only."""
from __future__ import annotations

SPB = 16                    # samples (16 MHz) per bit at 1 Mbit/s
AA = 0x8E89BED6
DRIFT_KHZ = 34.0            # contract: packet_drift_khz_max
# Modulation characteristics (Vol 6 Part A 3.1 and its RF PHY test): average deviation of 1111/0000, smallest deviation of 1010, their ratio
F1_KHZ, F2_MIN_KHZ, RATIO_MIN = (225.0, 275.0), 185.0, 0.8


def crc24(bits: list[int]) -> list[int]:
    reg = 0xAAAAAA          # 0x555555 in reversed bit order
    for b in bits:
        fb = (reg ^ b) & 1
        reg = (reg >> 1) ^ (0xDA6000 if fb else 0)
    return [reg >> k & 1 for k in range(24)]


def whiten(bits: list[int], channel: int) -> list[int]:
    s = [1] + [channel >> k & 1 for k in range(5, -1, -1)]
    out = []
    for b in bits:
        w = s[6]
        out.append(b ^ w)
        s = [w, *s[:6]]
        s[4] ^= w
    return out


def decode(codes: list[int], unit_khz: float, channel: int) -> tuple[bool, str, dict[str, int]]:
    """codes: number of modulation lines above the middle, one value per clk (16 MHz).  The unmodulated carrier before and after the
    packet (tx_o is high from the start of the lock) is cut off; the packet has to begin with the first modulated sample."""
    met = {"dev_f1_khz": 0, "dev_f2_min_khz": 0}
    want = [k & 1 for k in range(8)] + [AA >> k & 1 for k in range(32)]
    on = [k for k, c in enumerate(codes) if c != 0]
    codes = codes[on[0]:on[-1] + 1] if on else []
    n = len(codes)
    if n < 200 * SPB:
        return False, "too_short", met
    start = total = 0
    bits: list[int] = []
    for sign in (1.0, -1.0):
        f = [c * unit_khz + sign * DRIFT_KHZ * k / n for k, c in enumerate(codes)]
        for start in range(4 * SPB):
            bits = [int(sum(f[k + 4:k + 12]) > 0.0) for k in range(start, n - SPB + 1, SPB)]
            if bits[:40] == want:
                break
        else:
            return False, "no_access_address", met
        pdu = whiten(bits[40:], channel)
        size = 16 + 8 * sum(b << k for k, b in enumerate(pdu[8:16]))
        if not 16 + 48 <= size <= 16 + 8 * 37 or len(pdu) < size + 24:
            return False, "length", met
        if crc24(pdu[:size]) != pdu[size:size + 24]:
            return False, "crc", met
        total = 40 + size + 24
    # Deviation without drift; for 1010 the best quarter bit (4 samples) of each bit
    g = [c * unit_khz for c in codes]
    f1, f2 = [], []
    for i in range(1, total - 1):
        a = start + i * SPB
        s = 1.0 if bits[i] else -1.0
        if bits[i - 1] == bits[i] == bits[i + 1]:
            f1.append(s * sum(g[a:a + SPB]) / SPB)
        elif bits[i - 1] != bits[i] != bits[i + 1]:
            f2.append(max(s * sum(g[k:k + 4]) / 4 for k in range(a, a + SPB - 3)))
    if not f1 or not f2:
        return False, "no_pattern", met
    d1 = sum(f1) / len(f1)
    met = {"dev_f1_khz": round(d1), "dev_f2_min_khz": round(min(f2))}
    if not F1_KHZ[0] <= d1 <= F1_KHZ[1]:
        return False, "deviation", met
    if min(f2) < F2_MIN_KHZ or sum(f2) / len(f2) < RATIO_MIN * d1:
        return False, "deviation_1010", met
    return True, "", met


def selftest(ref_codes: list[int]) -> str:
    """ref_codes: reference stream of channel 39, 4 values per bit.  Returns the first wrong answer or an empty string."""
    air = [c for c in ref_codes for _ in range(4)]
    unit = 250.0 / 7.0
    one = list(air)
    one[100 * SPB:101 * SPB] = [-c for c in one[100 * SPB:101 * SPB]]
    cases = (("good", air, unit, 39, ""), ("inverted", [-c for c in air], unit, 39, "no_access_address"), ("one_bit", one, unit, 39, "crc"),
             ("channel", air, unit, 38, "length crc"), ("deviation_high", air, 45.0, 39, "deviation"), ("deviation_low", air, 25.0, 39, "deviation"),
             ("dead", [0] * len(air), unit, 39, "too_short"),
             ("late", [0] * 500 + air + [0] * 90, unit, 39, ""))
    for name, codes, u, ch, reason in cases:
        ok, why, _ = decode(codes, u, ch)
        if ok != (reason == "") or (reason and why not in reason.split()):
            return f"packet_{name}:{why or 'accepted'}"
    return ""
