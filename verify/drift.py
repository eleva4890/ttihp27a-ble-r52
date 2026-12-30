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


def reference_khz(white: float, pair_rms_hz: float, ramp_khz: float, packets: int = 60000, seed: int = 3) -> float:
    """The same 99.9 % drift by another way: no noise record and no Fourier transform.  The covariance of the 208 bit means follows from the spectrum
    (white: Hz^2/Hz, one-sided; 1/f: rms of the difference of two 10 us means 208 us apart); packets are drawn from it directly."""
    g = np.logspace(-0.5, 7, 20000)
    dg = np.gradient(g)
    a = pair_rms_hz**2 / float(np.sum(4 * np.sin(np.pi * g * T_PKT) ** 2 * np.sinc(g * T_AV) ** 2 / g * dg))
    d = np.array([float(np.sum(a / g * np.sinc(g * 1e-6) ** 2 * 2 * (1 - np.cos(2 * np.pi * g * k * 1e-6)) * dg)) for k in range(208)])
    k = np.abs(np.subtract.outer(np.arange(208), np.arange(208)))
    one_f = 0.5 * (d[:, None] + d[None, :] - d[k])[1:, 1:]                       # relative to bit 0
    rng = np.random.default_rng(seed)
    x = np.zeros((packets, 208))
    x[:, 1:] = rng.normal(size=(packets, 207)) @ np.linalg.cholesky(one_f + 1e-6 * (np.trace(one_f) / 207 + 1.0) * np.eye(207)).T
    x += rng.normal(size=(packets, 208)) * math.sqrt(white / (2 * 1e-6))         # mean over 1 us of white noise
    y = x / 1e3 + (np.arange(208) + 0.5) / 208 * ramp_khz
    return float(np.quantile(np.abs(y[:, 40:200].reshape(packets, 16, 10).mean(2) - y[:, :8].mean(1)[:, None]).max(1), 0.999))


def selftest() -> str:
    """Noise of known size through evaluate(), against reference_khz(); and the same with 1.5 times the noise power, which has to be noticed (review 3, H2-12)."""
    f = list(np.logspace(0, 6.5, 50))
    known = (("white", 125.0, 1.0, 0.0), ("one_over_f", 1e-9, 2829.0, 5.0))
    got = evaluate([dict(f_hz=f, tail_hz2_per_hz=[w * p] * 50, pair_rms_hz=r * math.sqrt(p), ramp_khz=ramp, step_khz=0.0) for _, w, r, ramp in known for p in (1.0, 1.5)], 24, 5)
    for i, (name, w, r, ramp) in enumerate(known):
        want = reference_khz(w, r, ramp)
        if abs(got[2 * i]["drift_khz"] / want - 1.0) > 0.03 or abs(got[2 * i + 1]["drift_khz"] / want - 1.0) < 0.06:
            return f"{name}:{got[2 * i]['drift_khz']:.2f}:{got[2 * i + 1]['drift_khz']:.2f}:{want:.2f}"
    return ""


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        print(json.dumps({"bad": selftest()}))
        raise SystemExit(0)
    q = json.load(sys.stdin)
    print(json.dumps(evaluate(q["cases"], int(q.get("records", 60)), int(q.get("seed", 20261227)))))
