"""Fixed-size causal RES. Four input slots in fixed order (E, X, D, Y); an absent signal is a zero slot,
so every input set has exactly the same parameter count."""
import json, os
import numpy as np
import soundfile as sf
import torch
import torch.nn as nn
import torch.nn.functional as Fn

FS, NFFT, HOP = 16000, 320, 160
NBIN = NFFT // 2 + 1
SLOTS = ['E', 'X', 'D', 'Y']           # AEC output, far-end reference, linear echo estimate, microphone
COL = {'x': 0, 'y': 1, 's': 2, 'n': 3}  # channels of <id>_base.flac; <id>_<alg>.flac = (e, dhat)


def window(device):
    return torch.sqrt(torch.hann_window(NFFT, periodic=True, device=device))


def stft(x):                      # x: (B, n) -> (B, T, F) complex
    return torch.stft(x, NFFT, HOP, window=window(x.device), center=True, return_complex=True).transpose(1, 2)


def istft(X, n):
    return torch.istft(X.transpose(1, 2), NFFT, HOP, window=window(X.device), center=True, length=n)


def load_clip(root, split, cid, alg):
    b, _ = sf.read(os.path.join(root, split, f'{cid}_base.flac'), dtype='float32')
    l, _ = sf.read(os.path.join(root, split, f'{cid}_{alg}.flac'), dtype='float32')
    return {'x': b[:, 0], 'y': b[:, 1], 's': b[:, 2], 'n': b[:, 3], 'e': l[:, 0], 'd': l[:, 1]}


def slot_signals(sig):
    """time-domain signal for each slot."""
    return {'E': sig['e'], 'X': sig['x'], 'D': sig['d'], 'Y': sig['y']}


class RES(nn.Module):
    def __init__(self, inputs, hidden=256, layers=2):
        super().__init__()
        self.inputs = list(inputs)
        self.register_buffer('mean', torch.zeros(len(SLOTS), NBIN))
        self.register_buffer('std', torch.ones(len(SLOTS), NBIN))
        self.inp = nn.Sequential(nn.Linear(len(SLOTS) * NBIN, hidden), nn.LayerNorm(hidden), nn.PReLU())
        self.gru = nn.GRU(hidden, hidden, num_layers=layers, batch_first=True)
        self.out = nn.Linear(hidden, NBIN)

    def features(self, specs):
        """specs: dict slot -> (B, T, F) complex.  Absent slots -> zeros (after normalisation)."""
        any_spec = specs['E']
        B, T, F = any_spec.shape
        feats = []
        for k, slot in enumerate(SLOTS):
            if slot in self.inputs:
                lp = torch.log(specs[slot].abs() ** 2 + 1e-8)
                feats.append((lp - self.mean[k]) / self.std[k])
            else:
                feats.append(torch.zeros(B, T, F, device=any_spec.device))
        return torch.cat(feats, dim=-1)

    def forward(self, specs, h=None):
        z = self.inp(self.features(specs))
        z, h = self.gru(z, h)
        return torch.sigmoid(self.out(z)), h


def n_params(m):
    return sum(p.numel() for p in m.parameters() if p.requires_grad)


# ---------------------------------------------------------------- proposed: phase-aware dual-reference RES (PADR)
def _ema_kernel(alpha, K, device):
    w = (1 - alpha) * alpha ** torch.arange(K - 1, -1, -1, dtype=torch.float32, device=device)
    return (w / w.sum()).view(1, 1, K)


def _smooth(z, kern):
    """causal exponential smoothing over time; z (B, T, F) real."""
    B, T, F = z.shape
    y = Fn.conv1d(Fn.pad(z.permute(0, 2, 1).reshape(B * F, 1, T), (kern.shape[-1] - 1, 0)), kern)
    return y.reshape(B, F, T).permute(0, 2, 1)


def cross_features(E, R, kern, eps=1e-10):
    """Short-time coherence |Phi_ER|^2 / (Phi_EE Phi_RR) and the phase of Phi_ER (cos, sin), per bin and frame."""
    c = E * torch.conj(R)
    p_er_re, p_er_im = _smooth(c.real, kern), _smooth(c.imag, kern)
    p_ee, p_rr = _smooth(E.abs() ** 2, kern), _smooth(R.abs() ** 2, kern)
    mag2 = p_er_re ** 2 + p_er_im ** 2
    coh = (mag2 / (p_ee * p_rr + eps)).clamp(0, 1)
    mag = torch.sqrt(mag2 + eps)
    return coh, p_er_re / mag, p_er_im / mag


class PADR(nn.Module):
    """RES that sees log|E|, log|X|, log|D| plus E-D and E-X short-time coherence and the E-D cross-phase;
    with gate=True it predicts an X-based mask, a D-based mask and a per-bin gate g: mask = g*m_D + (1-g)*m_X."""
    def __init__(self, inputs=('E', 'X', 'D'), hidden=256, layers=2, gate=True, alpha=0.8, K=32):
        super().__init__()
        self.inputs, self.gate, self.alpha, self.K = list(inputs), gate, alpha, K
        self.register_buffer('mean', torch.zeros(len(SLOTS), NBIN))
        self.register_buffer('std', torch.ones(len(SLOTS), NBIN))
        self.inp = nn.Sequential(nn.Linear(7 * NBIN, hidden), nn.LayerNorm(hidden), nn.PReLU())
        self.gru = nn.GRU(hidden, hidden, num_layers=layers, batch_first=True)
        self.out = nn.Linear(hidden, (3 if gate else 1) * NBIN)
        self.last_gate = None

    def features(self, specs):
        E, X, D = specs['E'], specs['X'], specs['D']
        f = []
        for k, slot in enumerate(SLOTS[:3]):
            lp = torch.log(specs[slot].abs() ** 2 + 1e-8)
            f.append((lp - self.mean[k]) / self.std[k])
        kern = _ema_kernel(self.alpha, self.K, E.device)
        coh_d, cos_d, sin_d = cross_features(E, D, kern)
        coh_x, _, _ = cross_features(E, X, kern)
        f += [2 * coh_d - 1, 2 * coh_x - 1, cos_d, sin_d]
        return torch.cat(f, dim=-1)

    def forward(self, specs, h=None):
        z = self.inp(self.features(specs))
        z, h = self.gru(z, h)
        o = torch.sigmoid(self.out(z))
        if not self.gate:
            return o, h
        m_x, m_d, g = o.chunk(3, dim=-1)
        self.last_gate = g.detach()
        return g * m_d + (1 - g) * m_x, h


ARCHS = ('res', 'res_wide', 'padr', 'padr_nogate')


def build_model(inputs, arch='res'):
    if arch == 'res':
        return RES(inputs)
    if arch == 'res_wide':                   # capacity-matched baseline: same parameter count as PADR (1.20 M)
        return RES(inputs, hidden=284)
    if arch == 'padr':
        return PADR(inputs, gate=True)
    if arch == 'padr_nogate':
        return PADR(inputs, gate=False)
    raise ValueError(arch)


def run_name(alg, inputs, seed, arch='res'):
    slots = ''.join(s for s in SLOTS if s in inputs)
    return f"{alg}_{slots}_s{seed}" if arch == 'res' else f"{alg}_{slots}-{arch}_s{seed}"
