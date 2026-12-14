"""Real-recording check (PLAN §5-6): official AECMOS v4 (16 kHz, scenario model) on AEC Challenge real recordings.

Clips: the 300 GUIDs already downloaded for the earlier experiments (idea_a/real_subset_guids.json), three scenarios each:
st = far-end single talk, dt = double talk, nst = near-end single talk.
Phase 1 (CPU pool): GCC-PHAT bulk-delay alignment of the loopback (minus 24 ms pre-roll), then the linear stages; cached
in <data>/real. Phase 2: every trained RES run (stageA, stageB, followup) -> enhanced clip -> AECMOS (echo_mos, deg_mos);
one CSV per run in <runs>/real, plus 'unprocessed' (mic) and 'linear_<alg>' (AEC output only) baselines. Resumable.
NLMS uses an ideal double-talk detector that needs labels real recordings do not have, so NLMS is scored on st and nst only.
python real_eval.py --root C:\\data\\AEC-Challenge --data C:\\data\\res_study_data --runs C:\\data\\res_study_runs
--set blind2022 (PLAN v3.0): the ICASSP 2022 blind test set; clips with talker movement count in their scenario, and AECMOS
scores only the rated part (AECMOS readme): last half of far-end single talk, last (len - 15)/2 s of double talk, whole near-end.
"""
import argparse, csv, glob, json, os, re, sys, time
import numpy as np
import soundfile as sf
import torch
from multiprocessing import Pool
import linear_aec as la
from res_model import RES, stft, istft, build_model

FS = 16000
PRE = int(0.024 * FS)
NAME = {'st': 'farend_singletalk', 'dt': 'doubletalk', 'nst': 'nearend_singletalk'}
ALGS = ['nlms', 'nslms', 'kalman', 'wrls']
SCEN_OF = {'nlms': ('st', 'nst')}          # all other stages: st, dt, nst
G = {}


def scens(alg):
    return SCEN_OF.get(alg, ('st', 'dt', 'nst'))


def estimate_delay(x, d, max_ms=600):
    n = len(x); nf = 1 << int(np.ceil(np.log2(2 * n)))
    X, D = np.fft.rfft(x, nf), np.fft.rfft(d, nf)
    g = D * np.conj(X); g /= np.abs(g) + 1e-9
    return int(np.argmax(np.fft.irfft(g, nf)[: int(max_ms * FS / 1000)]))


def read(p):
    """Mono float32 at 16 kHz; other rates (the ICASSP 2022 blind test set is 48 kHz) are resampled (polyphase, PLAN v3.1)."""
    x, fs = sf.read(p, dtype='float32')
    x = x if x.ndim == 1 else x[:, 0]
    if fs != FS:
        from math import gcd
        from scipy.signal import resample_poly
        g = gcd(fs, FS)
        x = resample_poly(x, FS // g, fs // g).astype(np.float32)
    return x


def load_real(mic_path, lpb_path, scen):
    mic = read(mic_path)
    if scen == 'nst':
        return np.zeros_like(mic), mic
    lpb = read(lpb_path)
    n = min(len(lpb), len(mic))
    return lpb[:n], mic[:n]


BLIND = {'blind2022': 'blind_test_set_icassp2022', 'blind2023': 'blind_test_set_icassp2023'}


def clip_paths(a, guids=None):
    """{(clip id, scen): (mic path, lpb path)} for the chosen set."""
    out = {}
    if a.set in BLIND:
        base = os.path.join(a.root, 'datasets', BLIND[a.set])
        for sub, scen in (('farend-singletalk', 'st'), ('doubletalk', 'dt'), ('nearend-singletalk', 'nst')):
            d = os.path.join(base, sub)
            for f in sorted(os.listdir(d)):
                if f.endswith('_mic.wav'):
                    key = f[:-len('_mic.wav')]
                    out[(key, scen)] = (os.path.join(d, f), os.path.join(d, key + '_lpb.wav'))
        return out
    d = os.path.join(a.root, 'datasets', 'real')
    for g in guids:
        for scen in ('st', 'dt', 'nst'):
            out[(g, scen)] = (os.path.join(d, f'{g}_{NAME[scen]}_mic.wav'), os.path.join(d, f'{g}_{NAME[scen]}_lpb.wav'))
    return out


def rated(scen, n, protocol):
    """Sample range AECMOS scores. icassp2022: as the AECMOS readme requires for that test set; PLAN v4.0 applies the
    same rule to the ICASSP 2023 blind test set (same design), fixed before scoring."""
    if protocol != 'icassp2022' or scen == 'nst':
        return 0, n
    if scen == 'st':
        return n // 2, n
    keep = int(max(0.0, (n / FS - 15.0) / 2.0) * FS)
    return (n - keep, n) if keep > 0 else (0, n)


def align(lpb, mic):
    if np.abs(lpb).max() < 1e-4:
        return lpb.copy()
    lag = estimate_delay(lpb, mic) - PRE
    if lag > 0:
        return np.concatenate([np.zeros(lag, np.float32), lpb[:len(lpb) - lag]])
    return lpb.copy()


def prep(job):
    out, g, scen, mic_path, lpb_path, lin, algs = job
    base = os.path.join(out, f'{g}_{scen}_base.flac')
    if not os.path.exists(base):
        lpb, mic = load_real(mic_path, lpb_path, scen)
        xal = align(lpb, mic)
        sf.write(base + '.tmp.flac', np.clip(np.stack([xal, mic, lpb], 1), -0.999999, 0.999999), FS, subtype='PCM_24')
        os.replace(base + '.tmp.flac', base)
    b, _ = sf.read(base, dtype='float64')
    for alg in algs:
        if scen not in scens(alg):
            continue
        p = os.path.join(out, f'{g}_{scen}_{alg}.flac')
        if os.path.exists(p):
            continue
        o = la.run(alg, b[:, 0], b[:, 1], params=lin.get(alg, {}).get('params'))   # no labels: NLMS adapts freely (st/nst only)
        sf.write(p + '.tmp.flac', np.clip(np.stack([o['e'], o['dhat']], 1), -0.999999, 0.999999), FS, subtype='PCM_24')
        os.replace(p + '.tmp.flac', p)
    return 1


class Scorer:
    """Official AECMOS v4 estimator (features from aecmos.py), one cached ONNX session per process."""
    def __init__(self, aecmos_dir, model='Run_1663915512_Stage_0.onnx'):
        sys.path.insert(0, aecmos_dir)
        from aecmos import AECMOSEstimator
        import onnxruntime as ort
        self.e = AECMOSEstimator(os.path.join(aecmos_dir, model))
        so = ort.SessionOptions(); so.intra_op_num_threads = 1; so.inter_op_num_threads = 1
        self.sess = ort.InferenceSession(self.e.model_path, so)
        self.inp = self.sess.get_inputs()[0].name

    def __call__(self, scen, lpb, mic, enh):
        e = self.e
        n = min(len(lpb), len(mic), len(enh), e.max_len * e.sampling_rate)
        l, m, h = (e.transform(np.asarray(a[:n], np.float32), e.sampling_rate) for a in (lpb, mic, enh))
        fe, ne = {'nst': (0, 1), 'st': (1, 0), 'dt': (0, 0)}[scen]
        m = np.concatenate((m, np.ones((20, m.shape[1])) * (1 - fe), np.zeros((20, m.shape[1]))), 0)
        l = np.concatenate((l, np.ones((20, l.shape[1])) * (1 - ne), np.zeros((20, l.shape[1]))), 0)
        h = np.concatenate((h, np.ones((20, h.shape[1])), np.zeros((20, h.shape[1]))), 0)
        x = np.expand_dims(np.stack((l, m, h)).astype(np.float32), 0)
        r = self.sess.run([], {self.inp: x, 'h0': np.zeros(e.hidden_size, np.float32)})[0]
        return float(r[0]), float(r[1])


def _init_scorer(aecmos_dir):
    G['sc'] = Scorer(aecmos_dir)


def score(job):
    key, scen, lpb, mic, enh = job
    return key, G['sc'](scen, lpb, mic, enh)


def clip(out, g, scen, alg=None):
    b, _ = sf.read(os.path.join(out, f'{g}_{scen}_base.flac'), dtype='float32')
    c = {'x': b[:, 0], 'y': b[:, 1], 'lpb': b[:, 2]}
    if alg:
        l, _ = sf.read(os.path.join(out, f'{g}_{scen}_{alg}.flac'), dtype='float32')
        c['e'], c['d'] = l[:, 0], l[:, 1]
    return c


@torch.no_grad()
def enhance(model, c, device):
    t = lambda a: torch.from_numpy(a[None]).to(device)
    specs = {'E': stft(t(c['e'])), 'X': stft(t(c['x'])), 'D': stft(t(c['d'])), 'Y': stft(t(c['y']))}
    mask, _ = model(specs)
    return istft(mask * specs['E'], len(c['e']))[0].cpu().numpy()


def write_csv(path, rows):
    with open(path + '.tmp', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['guid', 'scen', 'echo_mos', 'deg_mos'])
        w.writerows(rows)
    os.replace(path + '.tmp', path)


def scored(pool, jobs, chunk=48, protocol=''):
    """jobs: iterable of ((id, scen), scen, lpb, mic, enh), consumed lazily in chunks (long clips stay out of memory)."""
    rows, buf = [], []

    def flush():
        for (g, scen), (ec, dg) in pool.map(score, buf):
            rows.append([g, scen, f'{ec:.4f}', f'{dg:.4f}'])
        buf.clear()
    for key, scen, lpb, mic, enh in jobs:
        n = min(len(lpb), len(mic), len(enh))
        i, j = rated(scen, n, protocol)
        buf.append((key, scen, lpb[i:j], mic[i:j], enh[i:j]))
        if len(buf) >= chunk:
            flush()
    if buf:
        flush()
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True, help='AEC-Challenge clone (datasets/real, AECMOS/AECMOS_local)')
    ap.add_argument('--data', required=True)
    ap.add_argument('--runs', required=True)
    ap.add_argument('--guids', default='', help='json list; default <root>/idea_a/real_subset_guids.json')
    ap.add_argument('--n', type=int, default=300)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--lin_params', default='p0_linear.json')
    ap.add_argument('--tag', default='', help='held-out set name: caches in <data>/real_<tag>, CSVs in <runs>/real_<tag>')
    ap.add_argument('--algs', default=','.join(ALGS), help='linear stages to run and score')
    ap.add_argument('--include', default='', help='regex (full match) on run names to score; default all')
    ap.add_argument('--set', default='real', choices=('real', 'blind2022', 'blind2023'), help='real recordings or the ICASSP 2022 blind test set')
    a = ap.parse_args()
    t0 = time.time()
    guids = None if a.set in BLIND else \
        json.load(open(a.guids or os.path.join(a.root, 'idea_a', 'real_subset_guids.json')))[:a.n]
    paths = clip_paths(a, guids)
    protocol = 'icassp2022' if a.set in BLIND else ''
    sub = 'real' + ('_' + a.tag if a.tag else '')
    algs = [x for x in a.algs.split(',') if x in ALGS]
    out = os.path.join(a.data, sub); os.makedirs(out, exist_ok=True)
    res_dir = os.path.join(a.runs, sub); os.makedirs(res_dir, exist_ok=True)
    lin = json.load(open(a.lin_params)) if os.path.exists(a.lin_params) else {}
    clips = sorted(paths)
    print(f'{a.set}: {len(clips)} clips ' + str({s: sum(c[1] == s for c in clips) for s in ("st", "dt", "nst")}), flush=True)
    # phase 1: alignment + linear stages
    with Pool(a.workers) as p:
        for k, _ in enumerate(p.imap_unordered(prep, [(out, g, s) + paths[(g, s)] + (lin, algs) for g, s in clips], chunksize=2)):
            if (k + 1) % 100 == 0:
                print(f'linear stages {k + 1}/{len(clips)} ({time.time() - t0:.0f} s)', flush=True)
    print(f'phase 1 done ({time.time() - t0:.0f} s)', flush=True)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    pool = Pool(a.workers, initializer=_init_scorer, initargs=(os.path.join(a.root, 'AECMOS', 'AECMOS_local'),))
    # baselines
    p = os.path.join(res_dir, 'unprocessed.csv')
    if not os.path.exists(p):
        jobs = (((g, s), s, c['lpb'], c['y'], c['y']) for g, s in clips for c in [clip(out, g, s)])
        write_csv(p, scored(pool, jobs, protocol=protocol)); print('scored unprocessed', flush=True)
    for alg in algs:
        p = os.path.join(res_dir, f'linear_{alg}.csv')
        if not os.path.exists(p):
            jobs = (((g, s), s, c['lpb'], c['y'], c['e']) for g, s in clips if s in scens(alg)
                    for c in [clip(out, g, s, alg)])
            write_csv(p, scored(pool, jobs, protocol=protocol)); print('scored', p, flush=True)
    # RES runs
    runs = sorted(r for st in ('stageA', 'stageB', 'followup', 'method', 'full') for r in glob.glob(os.path.join(a.runs, st, '*'))
                  if os.path.exists(os.path.join(r, 'best.pt')))
    for r in runs:
        cfg = json.load(open(os.path.join(r, 'config.json')))
        alg = cfg['alg']
        if alg not in algs or (a.include and not re.fullmatch(a.include, cfg['name'])):
            continue
        p = os.path.join(res_dir, cfg['name'] + '.csv')
        if os.path.exists(p):
            continue
        model = build_model(cfg['inputs'].split(','), cfg.get('arch', 'res')).to(device)
        model.load_state_dict(torch.load(os.path.join(r, 'best.pt'), map_location=device))
        model.eval()
        jobs = (((g, s), s, c['lpb'], c['y'], enhance(model, c, device)) for g, s in clips if s in scens(alg)
                for c in [clip(out, g, s, alg)])
        write_csv(p, scored(pool, jobs, protocol=protocol))
        print(f'scored {cfg["name"]} ({time.time() - t0:.0f} s)', flush=True)
    pool.close()
    open(os.path.join(res_dir, 'DONE'), 'w').write('ok\n')
    print(f'ALL DONE ({time.time() - t0:.0f} s)', flush=True)


if __name__ == '__main__':
    main()
