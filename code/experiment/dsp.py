"""Shared DSP helpers: STFT, speech pool, RIR bank, nonlinearity, synthetic speech (smoke tests only)."""
import os, glob, hashlib, json
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, lfilter, fftconvolve

FS = 16000
NFFT = 320          # 20 ms
HOP = 160           # 10 ms
NBIN = NFFT // 2 + 1

_win = np.sqrt(np.hanning(NFFT + 1)[:-1]).astype(np.float64)  # periodic sqrt-Hann -> perfect reconstruction at 50 %


def stft(x):
    """x: (n,) -> (T, NBIN) complex. Frames cover the signal with HOP padding on both ends."""
    x = np.concatenate([np.zeros(HOP), x, np.zeros(NFFT)])
    T = (len(x) - NFFT) // HOP + 1
    idx = np.arange(NFFT)[None, :] + HOP * np.arange(T)[:, None]
    return np.fft.rfft(x[idx] * _win, axis=1)


def istft(X, n):
    T = X.shape[0]
    frames = np.fft.irfft(X, n=NFFT, axis=1) * _win
    out = np.zeros(HOP * (T - 1) + NFFT)
    for t in range(T):
        out[t * HOP:t * HOP + NFFT] += frames[t]
    return out[HOP:HOP + n]


# ---------------------------------------------------------------- speech pool
def _speaker_of(path):
    parts = os.path.normpath(path).split(os.sep)
    # LibriSpeech layout: .../<speaker>/<chapter>/<file>.flac
    if len(parts) >= 3 and parts[-2].isdigit() and parts[-3].isdigit():
        return parts[-3]
    return os.path.splitext(parts[-1])[0]


_META = {}


def _aec_meta(d):
    """AEC Challenge synthetic set: meta.csv next to the speech folder gives speaker ids (-> speaker-disjoint
    splits) and flags far-end files that contain background noise (never used here). None for other corpora."""
    m = os.path.join(os.path.dirname(os.path.normpath(d)), 'meta.csv')
    if m not in _META:
        res = None
        if os.path.exists(m):
            import csv
            spk, noisy = {}, set()
            with open(m, newline='') as fh:
                for r in csv.DictReader(fh):
                    if 'fileid' not in r or 'nearend_speaker' not in r:
                        break
                    i = r['fileid']
                    spk[f'nearend_speech_fileid_{i}'] = r['nearend_speaker']
                    spk[f'farend_speech_fileid_{i}'] = r['farend_speaker']
                    if r.get('is_farend_noisy') == '1':
                        noisy.add(f'farend_speech_fileid_{i}')
            res = (spk, noisy) if spk else None
        _META[m] = res
    return _META[m]


def split_of(key):
    h = int(hashlib.md5(key.encode()).hexdigest(), 16) % 100
    return 'train' if h < 80 else ('val' if h < 88 else 'test')


DEFAULT_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'speech_durations.json')


def scan_speech(dirs, cache=DEFAULT_CACHE):
    """All usable files with speaker ids. Skips Git-LFS placeholders (< 1 KB) and noisy far-end files.
    Returns (list of (file, speaker, seconds), counts dict)."""
    files, cnt = [], dict(found=0, lfs_placeholder=0, noisy_farend=0, too_short=0)
    for d in dirs:
        meta = _aec_meta(d)
        for ext in ('wav', 'flac'):
            for f in glob.glob(os.path.join(d, '**', f'*.{ext}'), recursive=True):
                cnt['found'] += 1
                stem = os.path.splitext(os.path.basename(f))[0]
                if meta and stem in meta[1]:
                    cnt['noisy_farend'] += 1
                    continue
                try:
                    size = os.path.getsize(f)
                except OSError:
                    size = 0
                if size < 1024:
                    cnt['lfs_placeholder'] += 1
                    continue
                spk = (meta[0].get(stem) if meta else None) or _speaker_of(f)
                files.append((f, spk, size))
    dur = {}
    if cache and os.path.exists(cache):
        try:
            dur = json.load(open(cache))
        except Exception:
            dur = {}
    changed, out = False, []
    for f, spk, size in sorted(files):
        e = dur.get(f)
        if not (isinstance(e, list) and e[0] == size):
            try:
                e = [size, sf.info(f).duration]
            except Exception:
                e = [size, 0.0]
            dur[f] = e
            changed = True
        out.append((f, spk, e[1]))
    if cache and changed:
        tmp = f'{cache}.{os.getpid()}.tmp'
        try:
            json.dump(dur, open(tmp, 'w'))
            os.replace(tmp, cache)
        except OSError:      # another process is writing the same cache: fine, it is only a speed-up
            pass
    return out, cnt


class SpeechPool:
    def __init__(self, dirs, split, min_sec=2.0, cache=DEFAULT_CACHE):
        allf, self.counts = scan_speech(dirs, cache)
        keep = [(f, s, t) for f, s, t in allf if split_of(s) == split]
        self.counts['too_short'] = sum(t < min_sec for _, _, t in keep)
        keep = [(f, s, t) for f, s, t in keep if t >= min_sec]
        if not keep:
            raise RuntimeError(f'no speech files for split {split} in {dirs} ({self.counts})')
        self.files = [f for f, _, _ in keep]
        self.speakers = sorted({s for _, s, _ in keep})
        self.hours = sum(t for _, _, t in keep) / 3600

    def utterance(self, rng):
        for _ in range(20):
            f = self.files[rng.integers(len(self.files))]
            x, fs = sf.read(f, dtype='float64', always_2d=True)
            x = x[:, 0]
            if fs != FS:
                g = np.gcd(fs, FS)
                x = resample_poly(x, FS // g, fs // g)
            x = trim_silence(x)
            if len(x) >= FS // 2:
                return x
        raise RuntimeError('could not find an utterance with at least 0.5 s of speech')


def trim_silence(x, frame=320, rel_db=45.0, keep_gap=0.15):
    """Drop silent stretches longer than `keep_gap` s (the AEC Challenge near-end clips are 40-70 % digital
    zeros); short pauses inside speech are kept. Silent = frame energy more than rel_db below the loudest frame."""
    n = len(x) // frame
    if n == 0:
        return x[:0]
    e = np.mean(x[:n * frame].reshape(n, frame) ** 2, axis=1)
    act = e > np.max(e) * 10 ** (-rel_db / 10)
    keep = act.copy()
    gap = int(round(keep_gap * FS / frame))
    i = 0
    while i < n:                                  # keep inactive runs of <= gap frames that sit between speech
        if not act[i]:
            j = i
            while j < n and not act[j]:
                j += 1
            if j - i <= gap and i > 0 and j < n:
                keep[i:j] = True
            i = j
        else:
            i += 1
    return x[:n * frame].reshape(n, frame)[keep].reshape(-1)


class SyntheticSpeech:
    """Speech-like test signal (AR formants + pitch pulses + syllabic envelope). For smoke tests ONLY."""
    def __init__(self, split):
        self.split = split

    def utterance(self, rng):
        n = int(FS * rng.uniform(2.5, 5.0))
        f0 = rng.uniform(90, 230)
        t = np.arange(n) / FS
        pulses = np.zeros(n)
        pulses[(np.arange(0, n, FS / f0)).astype(int)] = 1.0
        exc = 0.6 * pulses + 0.05 * rng.standard_normal(n)
        y = exc
        for fc, bw in [(rng.uniform(300, 800), 80), (rng.uniform(900, 2200), 120), (rng.uniform(2300, 3500), 200)]:
            r = np.exp(-np.pi * bw / FS)
            a = [1, -2 * r * np.cos(2 * np.pi * fc / FS), r * r]
            y = lfilter([1 - r], a, y)
        env = np.clip(np.sin(2 * np.pi * rng.uniform(3, 5) * t + rng.uniform(0, 6)), 0, None) ** 0.7
        return y * env


# ---------------------------------------------------------------- RIR bank
def load_rir_bank(path):
    z = np.load(path, allow_pickle=True)
    return list(z['rirs'])


# ---------------------------------------------------------------- loudspeaker nonlinearity
def nonlinearity(x, level):
    """level: 'none' | 'mild' (hard clip at 80 % of peak) | 'strong' (clip at 50 % + memoryless sigmoid)."""
    if level == 'none':
        return x.copy()
    peak = np.max(np.abs(x)) + 1e-12
    xn = x / peak
    if level == 'mild':
        return np.clip(xn, -0.8, 0.8) * peak
    xc = np.clip(xn, -0.5, 0.5)
    b = 1.5 * xc - 0.3 * xc ** 2
    a = np.where(b > 0, 4.0, 0.5)
    xs = 2.0 * (2.0 / (1.0 + np.exp(-a * b)) - 1.0)
    return xs * peak


def colored_noise(rng, n):
    alpha = rng.uniform(0.0, 2.0)
    w = rng.standard_normal(n)
    W = np.fft.rfft(w)
    f = np.arange(len(W)) + 1.0
    return np.fft.irfft(W / f ** (alpha / 2), n=n)


def rms(x):
    return np.sqrt(np.mean(x ** 2) + 1e-20)


def conv(x, h):
    return fftconvolve(x, h)[:len(x)]
