"""Generate simulated clips and run the four linear AEC stages.
Writes <out>/<split>/<id>_base.flac (x, y, s, n), <id>_<alg>.flac (e, dhat) and <out>/<split>/meta.jsonl.
Test grids: 'test' = 3 NL x 3 T60 x 3 SER x 2 path-change x n_per_cell (half noisy),
'delay' = delay error 0/10/30 ms, 'neonly' = near-end single talk only.
"""
import argparse, json, os, itertools
import numpy as np
import soundfile as sf
from multiprocessing import Pool
from dsp import FS, SpeechPool, SyntheticSpeech
from simulate import make_clip, make_rir_pair, sample_factors
import linear_aec as la

ALGS = ['nlms', 'nslms', 'kalman', 'wrls']
G = {}


def _init(speech, split, lin_params):
    pool = SpeechPool(speech, 'train' if split == 'train' else ('val' if split == 'val' else 'test')) \
        if speech else SyntheticSpeech(split)
    G['pool'] = pool
    G['lin'] = lin_params


def factor_list(split, n, n_per_cell, seed):
    rng = np.random.default_rng(seed)
    out = []
    if split in ('train', 'val'):
        for i in range(n):
            f = sample_factors(rng, split)
            f['t60'] = float(rng.uniform(0.15, 1.0))
            out.append(f)
    elif split == 'test':
        for nl, t60, ser, pc in itertools.product(['none', 'mild', 'strong'], [0.2, 0.5, 0.9], [-10.0, 0.0, 10.0], [False, True]):
            for k in range(n_per_cell):
                noisy = k % 2 == 1
                out.append(dict(nl=nl, t60=t60, ser=ser, path_change=pc, delay_ms=0.0,
                                noise=('babble' if k % 4 == 1 else 'colored') if noisy else 'none',
                                snr=float(rng.uniform(10, 40)), ne_only=False))
    elif split == 'delay':
        for dm in (0.0, 10.0, 30.0):
            for k in range(n_per_cell):
                out.append(dict(nl=['none', 'mild', 'strong'][k % 3], t60=[0.2, 0.5, 0.9][(k // 3) % 3],
                                ser=float(rng.uniform(-10, 10)), path_change=False, delay_ms=dm,
                                noise='none', snr=40.0, ne_only=False))
    elif split == 'neonly':
        for k in range(n_per_cell):
            out.append(dict(nl='none', t60=[0.2, 0.5, 0.9][k % 3], ser=0.0, path_change=False, delay_ms=0.0,
                            noise='none' if k % 2 == 0 else 'colored', snr=float(rng.uniform(10, 40)), ne_only=True))
    return out


def ne_mask(lab, n):
    """Near-end-speech window from the clip labels (used only by NLMS, as an ideal double-talk detector)."""
    a = np.zeros(n, bool)
    a[int(FS * lab['ne_start']):int(FS * lab['ne_end'])] = True
    return a


def work(args):
    i, f, out_dir, seed, algs = args
    rng = np.random.default_rng(seed * 1000003 + i)
    rir = make_rir_pair(rng, f['t60'])
    sig, lab = make_clip(rng, G['pool'], G['pool'], rir, f)
    cid = f'{i:05d}'
    sf.write(os.path.join(out_dir, f'{cid}_base.flac'),
             np.stack([sig['x'], sig['y'], sig['s'], sig['n']], 1), FS, subtype='PCM_16')
    clipped = 0
    ne = ne_mask(lab, len(sig['y']))
    for alg in algs:
        o = la.run(alg, sig['x'], sig['y'], params=G['lin'].get(alg, {}).get('params'), ne_active=ne)
        z = np.stack([o['e'], o['dhat']], 1)
        clipped += int(np.sum(np.abs(z) > 0.999))
        sf.write(os.path.join(out_dir, f'{cid}_{alg}.flac'), np.clip(z, -0.999, 0.999), FS, subtype='PCM_16')
    lab = dict(lab, id=cid, clipped_samples=clipped)
    return lab


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--speech', nargs='*', default=[], help='speech folders; empty = synthetic speech (smoke test only)')
    ap.add_argument('--out', required=True)
    ap.add_argument('--split', required=True, choices=['train', 'val', 'test', 'delay', 'neonly'])
    ap.add_argument('--n', type=int, default=4000, help='clips for train/val')
    ap.add_argument('--n_per_cell', type=int, default=20, help='clips per cell for test grids')
    ap.add_argument('--algs', default=','.join(ALGS))
    ap.add_argument('--lin_params', default='p0_linear.json')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument('--seed', type=int, default=None)
    a = ap.parse_args()
    seed = a.seed if a.seed is not None else {'train': 1, 'val': 2, 'test': 3, 'delay': 4, 'neonly': 5}[a.split]
    lin = json.load(open(a.lin_params)) if os.path.exists(a.lin_params) else {}
    out_dir = os.path.join(a.out, a.split)
    os.makedirs(out_dir, exist_ok=True)
    flist = factor_list(a.split, a.n, a.n_per_cell, seed)
    algs = a.algs.split(',')
    done = set()
    mp = os.path.join(out_dir, 'meta.jsonl')
    if os.path.exists(mp):
        done = {json.loads(l)['id'] for l in open(mp)}
    todo = [(i, f, out_dir, seed, algs) for i, f in enumerate(flist) if f'{i:05d}' not in done]
    print(f'{a.split}: {len(flist)} clips, {len(todo)} to generate, {a.workers} workers', flush=True)
    with Pool(a.workers, initializer=_init, initargs=(a.speech, a.split, lin)) as pool, open(mp, 'a') as fm:
        for k, lab in enumerate(pool.imap_unordered(work, todo, chunksize=2)):
            fm.write(json.dumps(lab) + '\n'); fm.flush()
            if (k + 1) % 50 == 0 or k + 1 == len(todo):
                print(f'  {k + 1}/{len(todo)}', flush=True)
