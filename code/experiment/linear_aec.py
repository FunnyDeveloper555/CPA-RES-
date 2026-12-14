"""Four linear AEC stages with one shared structure: STFT (320/160, sqrt-Hann), convolutive transfer
function with L taps per bin, echo estimate D^ = sum_l conj(w_l) X[t-l].  Only the adaptation rule differs.
Output is the a-priori error E = Y - D^ and the echo estimate D^ (both STFT), plus their waveforms.
"""
import numpy as np
from dsp import FS

NFFT_L, HOP_L = 512, 128          # oversampled (75 %) subband domain for the linear stage
_wl = np.sqrt(np.hanning(NFFT_L + 1)[:-1])
_norm = np.sum(_wl ** 2) / HOP_L   # = 2 for sqrt-Hann at 75 % overlap


def lstft(x):
    x = np.concatenate([np.zeros(NFFT_L - HOP_L), x, np.zeros(NFFT_L)])
    T = (len(x) - NFFT_L) // HOP_L + 1
    idx = np.arange(NFFT_L)[None, :] + HOP_L * np.arange(T)[:, None]
    return np.fft.rfft(x[idx] * _wl, axis=1)


def listft(X, n):
    T = X.shape[0]
    fr = np.fft.irfft(X, n=NFFT_L, axis=1) * _wl / _norm
    out = np.zeros(HOP_L * (T - 1) + NFFT_L)
    for t in range(T):
        out[t * HOP_L:t * HOP_L + NFFT_L] += fr[t]
    o = NFFT_L - HOP_L
    return out[o:o + n]

DEFAULTS = {
    'nlms':   dict(mu=0.1),
    'nslms':  dict(mu=0.03),
    'kalman': dict(A=0.999, P0=1.0, beta=0.5, psi='prior', lam=1.0),
    'wrls':   dict(alpha=0.995, beta_shape=0.2),
}


def _buffers(X, L):
    T, K = X.shape
    Xp = np.concatenate([np.zeros((L - 1, K), complex), X], axis=0)
    return Xp  # x_t = Xp[t:t+L][::-1].T  -> (K, L), tap 0 = current frame


def frame_mask(active, T):
    """Sample mask -> per-frame mask of the 512/128 analysis (frame t holds samples t*128-384 ... t*128+127)."""
    out = np.zeros(T, bool)
    if active is None:
        return out
    a = np.concatenate([np.zeros(NFFT_L - HOP_L, bool), np.asarray(active, bool), np.zeros(NFFT_L, bool)])
    c = np.concatenate([[0], np.cumsum(a)])
    for t in range(T):
        out[t] = c[t * HOP_L + NFFT_L] - c[t * HOP_L] > 0
    return out


def run(alg, x, y, L=16, params=None, ne_active=None):
    """ne_active: optional per-sample near-end-speech mask. Only NLMS uses it, as an ideal double-talk detector
    (adaptation frozen while near-end speech is active); the other three rules are double-talk robust by design."""
    if alg == 'kalmandtd':          # follow-up check: Kalman with the same ideal double-talk freeze as NLMS
        alg, dtd = 'kalman', True
    else:
        dtd = alg == 'nlms'
    p = dict(DEFAULTS[alg]); p.update(params or {})
    X, Y = lstft(x), lstft(y)
    T, K = X.shape
    freeze = frame_mask(ne_active, T) if dtd else np.zeros(T, bool)
    Xp = _buffers(X, L)
    pX = np.mean(np.abs(X) ** 2) + 1e-12
    pY = np.mean(np.abs(Y) ** 2) + 1e-12
    delta = 1e-3 * L * pX
    w = np.zeros((K, L), complex)
    E = np.zeros_like(Y); D = np.zeros_like(Y)
    if alg == 'kalman':
        Il = np.eye(L)[None]
        P = np.tile(Il * p['P0'], (K, 1, 1)).astype(complex)
        psi_s = np.full(K, pY)
        A = p['A']
    if alg == 'wrls':
        R = np.tile(np.eye(L, dtype=complex)[None] * 1e-6 * pX, (K, 1, 1))
        r = np.zeros((K, L), complex)
        eps = 1e-3 * pY
        I = np.eye(L)[None]
    for t in range(T):
        xb = Xp[t:t + L][::-1].T                       # (K, L)
        px = np.sum(np.abs(xb) ** 2, axis=1)            # (K,)
        if alg == 'kalman' and freeze[t]:            # adaptation frozen: filter and noise estimate kept
            dh = np.sum(np.conj(w) * xb, axis=1)
            e = Y[t] - dh
        elif alg == 'kalman':
            w_pred = A * w
            P_pred = A * A * P + (1 - A * A) * (np.abs(w) ** 2 + 1e-6 * pX)[:, :, None] * Il
            dh = np.sum(np.conj(w_pred) * xb, axis=1)
            e = Y[t] - dh
            Px = np.einsum('kij,kj->ki', P_pred, xb)                  # P x
            denom = np.real(np.sum(np.conj(xb) * Px, axis=1)) + psi_s   # x^H P x + psi_s
            G = Px / denom[:, None]
            w = w_pred + G * np.conj(e)[:, None]
            P_pred = P_pred - G[:, :, None] * np.conj(Px)[:, None, :]
            P = 0.5 * (P_pred + np.conj(np.transpose(P_pred, (0, 2, 1))))
            if p.get('psi', 'post') == 'post':
                ee = Y[t] - np.sum(np.conj(w) * xb, axis=1)
            else:
                ee = e
            psi_s = p['beta'] * psi_s + (1 - p['beta']) * p.get('lam', 1.0) * np.abs(ee) ** 2 + 1e-12
        else:
            dh = np.sum(np.conj(w) * xb, axis=1)
            e = Y[t] - dh
            if alg == 'nlms':
                if not freeze[t]:
                    w = w + p['mu'] * xb * np.conj(e)[:, None] / (px + delta)[:, None]
            elif alg == 'nslms':
                sg = e / (np.abs(e) + 1e-12)
                w = w + p['mu'] * xb * np.conj(sg)[:, None] / np.sqrt(px + delta)[:, None]
            elif alg == 'wrls':
                phi = (np.abs(e) ** 2 + eps) ** ((p['beta_shape'] - 2) / 2) * eps ** ((2 - p['beta_shape']) / 2)
                a = p['alpha']
                R = a * R + (1 - a) * phi[:, None, None] * (xb[:, :, None] * np.conj(xb)[:, None, :])
                r = a * r + (1 - a) * phi[:, None] * xb * np.conj(Y[t])[:, None]
                load = 1e-3 * np.real(np.trace(R, axis1=1, axis2=2)) / L + 1e-12   # relative diagonal loading
                w = np.linalg.solve(R + load[:, None, None] * I, r[:, :, None])[:, :, 0]
            else:
                raise ValueError(alg)
        E[t] = e; D[t] = dh
    n = len(y)
    return {'E': E, 'D': D, 'e': listft(E, n), 'dhat': listft(D, n)}
