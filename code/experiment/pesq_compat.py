"""PESQ (ITU-T P.862.2 wide-band) without a C compiler.

Uses the `pesq` package when it is installed. Otherwise it loads pesq_score.dll (Windows) or
libpesq_score.so (Linux), built from the same ludlows/PESQ C sources as that package (see
PESQ_LICENSE.txt), with the same input scaling, so scores match the package.
"""
import ctypes
import os
import sys
import numpy as np

try:
    from pesq import pesq as _pkg_pesq
except Exception:          # not installed (no wheel for Windows) -> use the bundled library
    _pkg_pesq = None

_lib = None


def _load():
    global _lib
    if _lib is None:
        here = os.path.dirname(os.path.abspath(__file__))
        name = 'pesq_score.dll' if sys.platform.startswith('win') else 'libpesq_score.so'
        _lib = ctypes.CDLL(os.path.join(here, name))
        _lib.pesq_score.restype = ctypes.c_double
        fp = ctypes.POINTER(ctypes.c_float)
        _lib.pesq_score.argtypes = [ctypes.c_int, fp, ctypes.c_int, fp, ctypes.c_int, ctypes.c_int]
    return _lib


def pesq(fs, ref, deg, mode='wb'):
    if _pkg_pesq is not None:
        return _pkg_pesq(fs, ref, deg, mode)
    if fs not in (8000, 16000) or mode not in ('wb', 'nb') or (fs == 8000 and mode == 'wb'):
        raise ValueError('fs must be 8000/16000 and mode wb/nb (wb needs 16000)')
    ref = np.asarray(ref, dtype=np.float64)
    deg = np.asarray(deg, dtype=np.float64)
    m = max(np.max(np.abs(ref)), np.max(np.abs(deg)))
    r = np.ascontiguousarray(ref / m, dtype=np.float32)
    d = np.ascontiguousarray(deg / m, dtype=np.float32)
    fp = ctypes.POINTER(ctypes.c_float)
    v = _load().pesq_score(fs, r.ctypes.data_as(fp), len(r), d.ctypes.data_as(fp), len(d), 1 if mode == 'wb' else 0)
    if v < 0:
        raise RuntimeError(f'PESQ error code {int(v)}')
    return float(v)


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    t = np.arange(3 * 16000) / 16000
    s = np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 1.5 * t) > 0) + 0.05 * rng.standard_normal(len(t))
    print('PESQ self-test (clean vs. noisy copy):', round(pesq(16000, s, s + 0.1 * rng.standard_normal(len(s))), 3),
          '| backend:', 'pesq package' if _pkg_pesq else 'bundled library')
