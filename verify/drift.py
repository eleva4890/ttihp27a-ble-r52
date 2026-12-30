"""Carrier drift inside one packet as a BLE tester measures it, 99.9 % of all packets (finding I4-01; owner decision 2026-12-27: noise is added statistically).

Same evaluation as P0 (studies/p0_inputs/sim/drift_maxwin.py): 208 bits of 1 us; f0 = mean of the 8 preamble bits; 16 blocks of 10 bits from bit 40 to
bit 200; drift = max |f_block - f0|, rate = max |f_block - f_(block-5)|.  Each packet gets
  - a ramp (leakage, light, self-heating) and one supply step at a random time, both with the same sign (worst case), and
  - two independent noise records: the held tail (spectrum from .noise) and the oscillating pair (1/f, given as rms over 208 us).
Random numbers have a fixed seed, so the result is reproducible.  numpy only; reads JSON on stdin, writes JSON on stdout.
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np

DT, N, PK = 0.5e-6, 2**19, 416                # sample 0.5 us, record 0.26 s, 416 samples per packet
T_PKT, T_AV = 208e-6, 10e-6


def flicker(rms208_hz: float, f: np.ndarray) -> np.ndarray:
    """1/f spectrum (Hz^2/Hz) whose difference of two 10 us averages 208 us apart has the given rms"""
    g = np.logspace(0, 7, 4000)
    w = 4 * np.sin(np.pi * g * T_PKT) ** 2 * np.sinc(g * T_AV) ** 2 / g
    k = float(np.sum(0.5 * (w[1:] + w[:-1]) * np.diff(g)))
    return rms208_hz**2 / k / f


def evaluate(cases: list[dict], records: int, seed: int) -> list[dict]:
    fk = np.fft.rfftfreq(N, DT)
    fk[0] = fk[1]
    lf = np.log(fk)
    amp = []
    for c in cases:
        tail = np.interp(lf, np.log(c["f_hz"]), c["tail_hz2_per_hz"])
        a = np.sqrt((tail + flicker(c["pair_rms_hz"], fk)) * N / (4 * DT))      # independent: the spectra add
        a[0] = 0.0
        amp.append(a)
    rng = np.random.default_rng(seed)
    t = np.arange(PK) * DT / T_PKT
    n = N // PK
    dr = [[] for _ in cases]
    rt = [[] for _ in cases]
    for _ in range(records):
        z = rng.normal(size=fk.size) + 1j * rng.normal(size=fk.size)
        step = np.arange(PK)[None, :] >= rng.integers(0, PK, size=(n, 1))
        for i, c in enumerate(cases):
            x = np.fft.irfft(z * amp[i], N)[: n * PK].reshape(n, PK) / 1e3
            det = c["ramp_khz"] * t + c["step_khz"] * step
            for y in (det + x, det - x):                                         # a noise record and its mirror image are equally likely
                b = y.reshape(n, PK // 2, 2).mean(2)
                f0 = b[:, :8].mean(1)
                bl = b[:, 40:200].reshape(n, 16, 10).mean(2)
                dr[i].append(np.abs(bl - f0[:, None]).max(1))
                rt[i].append(np.abs(bl[:, 5:] - bl[:, :-5]).max(1))
    out = []
    for d, r in zip(dr, rt):
        d, r = np.concatenate(d), np.concatenate(r)
        out.append({"drift_khz": float(np.quantile(d, 0.999)), "rate_khz": float(np.quantile(r, 0.999)), "packets": int(d.size)})
    return out


if __name__ == "__main__":
    q = json.load(sys.stdin)
    print(json.dumps(evaluate(q["cases"], int(q.get("records", 60)), int(q.get("seed", 20261227)))))
