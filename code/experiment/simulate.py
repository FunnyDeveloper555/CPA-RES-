"""Clip simulation with labelled factors (nonlinearity, T60, SER, echo-path change, delay error, noise)."""
import numpy as np
from dsp import FS, nonlinearity, colored_noise, rms, conv

CLIP_SEC = 10.0


def _tail_rir(rng, h_early, t60, i_dir):
    """Image-method early part (first 50 ms after the direct path) + exponentially decaying noise tail
    with the target T60 (standard hybrid, avoids huge image orders for long T60)."""
    i_mix = i_dir + int(0.05 * FS)
    n = int(FS * max(0.25, 1.2 * t60)) + i_dir
    h = np.zeros(n)
    m = min(len(h_early), i_mix, n)
    h[:m] = h_early[:m]
    if n > i_mix:
        t = np.arange(n - i_mix) / FS
        tail = rng.standard_normal(n - i_mix) * np.exp(-6.908 * t / t60)
        ref = h_early[max(0, i_mix - 160):i_mix] if len(h_early) >= i_mix else h_early[-160:]
        lvl = np.sqrt(np.mean(ref ** 2) + 1e-20)
        h[i_mix:] = tail * lvl
    return h


def make_rir_pair(rng, t60):
    """Two loudspeaker positions in one room (for echo-path change); loudspeaker 5-30 cm from the mic."""
    import pyroomacoustics as pra
    while True:
        dims = np.array([rng.uniform(3, 8), rng.uniform(3, 6), rng.uniform(2.5, 3.5)])
        try:
            e_abs, max_order = pra.inverse_sabine(t60, dims)
            break
        except ValueError:      # T60 not reachable in this room; draw another
            continue
    max_order = min(max_order, 12)
    mic = np.array([rng.uniform(0.6, dims[0] - 0.6), rng.uniform(0.6, dims[1] - 0.6), rng.uniform(0.7, 1.5)])
    rirs = []
    for _ in range(2):
        for _try in range(50):
            d = rng.uniform(0.05, 0.30)
            v = rng.standard_normal(3); v /= np.linalg.norm(v)
            src = mic + d * v
            if np.all(src > 0.2) and np.all(src < dims - 0.2):
                break
        room = pra.ShoeBox(dims, fs=FS, materials=pra.Material(e_abs), max_order=max_order)
        room.add_source(src)
        room.add_microphone(mic)
        room.compute_rir()
        he = np.array(room.rir[0][0])
        h = _tail_rir(rng, he, t60, int(np.argmax(np.abs(he))))
        rirs.append(h / (np.max(np.abs(h)) + 1e-12))
    return {'t60': float(t60), 'h1': rirs[0], 'h2': rirs[1]}


def measured_t60(h):
    """Schroeder backward integration, T20 extrapolated to 60 dB."""
    edc = np.cumsum(h[::-1] ** 2)[::-1]
    edc = 10 * np.log10(edc / edc[0] + 1e-20)
    i5 = np.argmax(edc <= -5); i25 = np.argmax(edc <= -25)
    return 3.0 * (i25 - i5) / FS


def _fill(pool, rng, n):
    out = np.zeros(0)
    while len(out) < n:
        u = pool.utterance(rng)
        out = np.concatenate([out, u / rms(u), np.zeros(int(FS * rng.uniform(0.05, 0.4)))])
    return out[:n]


def sample_factors(rng, split):
    if split == 'train' or split == 'val':
        return dict(
            nl=['none', 'mild', 'strong'][rng.integers(3)],
            ser=float(rng.uniform(-10, 10)),
            path_change=bool(rng.random() < 0.3),
            delay_ms=float(0 if rng.random() < 0.7 else rng.uniform(0, 40)),
            noise=['none', 'babble', 'colored'][0 if rng.random() < 0.5 else 1 + rng.integers(2)],
            snr=float(rng.uniform(10, 40)),
            ne_only=bool(rng.random() < 0.10),
        )
    raise ValueError('test factors are set by the grid in make_data.py')


def make_clip(rng, pool, babble_pool, rir, f):
    """Returns dict of signals (x_ref, y, s, n, d) and label dict."""
    N = int(FS * CLIP_SEC)
    # far-end
    if f['ne_only']:
        x = np.zeros(N)
    else:
        x = _fill(pool, rng, N) * 0.05
    x_nl = nonlinearity(x, f['nl']) if not f['ne_only'] else x
    # echo, with optional path change
    d1 = conv(x_nl, rir['h1'])
    if f['path_change']:
        tc = int(FS * rng.uniform(4.0, 7.0))
        d2 = conv(x_nl, rir['h2'])
        d = np.concatenate([d1[:tc], d2[tc:]])
    else:
        tc = -1
        d = d1
    # near-end speech window
    s = np.zeros(N)
    if f['ne_only']:
        t0, t1 = int(FS * 1.0), int(FS * 9.0)
    else:
        t0 = int(FS * rng.uniform(3.0, 5.0))
        t1 = min(N, t0 + int(FS * rng.uniform(3.0, 5.0)))
    seg = _fill(pool, rng, t1 - t0)
    s[t0:t1] = seg
    if not f['ne_only']:
        pd = np.mean(d[t0:t1] ** 2) + 1e-20
        ps = np.mean(s[t0:t1] ** 2) + 1e-20
        s *= np.sqrt(pd / ps * 10 ** (f['ser'] / 10))
    else:
        s *= 0.05
    # noise (scaled to the near-end speech level)
    n = np.zeros(N)
    if f['noise'] != 'none':
        if f['noise'] == 'babble':
            n = sum(_fill(babble_pool, rng, N) for _ in range(6))
        else:
            n = colored_noise(rng, N)
        ps = np.mean(s[t0:t1] ** 2) + 1e-20
        n *= np.sqrt(ps / (np.mean(n ** 2) + 1e-20) * 10 ** (-f['snr'] / 10))
    y = s + d + n
    # reference given to AEC and RES: the digital far-end signal, arriving `delay_ms` late
    k = int(FS * f['delay_ms'] / 1000)
    x_ref = np.concatenate([np.zeros(k), x[:N - k]]) if k > 0 else x.copy()
    # common scaling so nothing clips when stored as 16-bit
    g = 0.9 / max(np.max(np.abs(y)), np.max(np.abs(x_ref)), 1e-9)
    sig = {'x': x_ref * g, 'y': y * g, 's': s * g, 'n': n * g, 'd': d * g}
    lab = dict(f, t60=rir['t60'], ne_start=t0 / FS, ne_end=t1 / FS, change_t=(tc / FS if tc > 0 else -1.0))
    return sig, lab
