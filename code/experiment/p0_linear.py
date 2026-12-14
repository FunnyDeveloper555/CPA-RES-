"""P0: sanity check and step-size tuning of the four linear stages (pre-registered criteria in PLAN.md §7).
Score = mean ERLE (dB) over far-end single-talk samples after the first second, including the part after
double-talk (so divergence during double-talk is penalised)."""
import argparse, json, itertools, numpy as np, pickle, os, sys
from dsp import FS, SpeechPool, SyntheticSpeech
from simulate import make_clip, make_rir_pair
from make_data import ne_mask
import linear_aec as la

GRID = {
    'nlms':   [dict(mu=m) for m in (0.05, 0.1, 0.2, 0.3, 0.5)],
    'nslms':  [dict(mu=m) for m in (0.01, 0.03, 0.1)],
    'kalman': [dict(A=a, P0=1.0, psi='prior') for a in (0.99, 0.999, 0.9995)],
    'wrls':   [dict(alpha=a) for a in (0.95, 0.98, 0.995, 0.999)],
}


def fe_mask(lab, n, start=1.0):
    m = np.ones(n, bool)
    m[:int(FS * start)] = False
    if not lab['ne_only']:
        m[int(FS * lab['ne_start']):int(FS * lab['ne_end'])] = False
    return m


def erle(y_echo_part, e, m):
    return 10 * np.log10(np.sum(y_echo_part[m] ** 2) / (np.sum(e[m] ** 2) + 1e-20) + 1e-20)


def build_clips(pool, n, seed, ser=0.0):
    rng = np.random.default_rng(seed)
    clips = []
    for i in range(n):
        t60 = [0.2, 0.5, 0.9][i % 3]
        nl = ['none', 'mild', 'strong'][(i // 3) % 3]
        f = dict(nl=nl, ser=ser, path_change=False, delay_ms=0.0, noise='none', snr=40, ne_only=False)
        sig, lab = make_clip(rng, pool, pool, make_rir_pair(rng, t60), f)
        clips.append((sig, lab))
    return clips


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--speech', nargs='*', default=[], help='speech folders (empty = synthetic, smoke test only)')
    ap.add_argument('--n', type=int, default=18)
    ap.add_argument('--out', default='p0_linear.json')
    a = ap.parse_args()
    pool = SpeechPool(a.speech, 'val') if a.speech else SyntheticSpeech('val')
    clips = build_clips(pool, a.n, seed=123)
    res = {}
    for alg, grid in GRID.items():
        best = None
        for p in grid:
            sc = []
            for sig, lab in clips:
                o = la.run(alg, sig['x'], sig['y'], params=p, ne_active=ne_mask(lab, len(sig['y'])))
                m = fe_mask(lab, len(sig['y']))
                sc.append(erle(sig['y'] - sig['s'] - sig['n'], o['e'] - sig['s'] - sig['n'], m))
            score = float(np.mean(sc))
            print(f'{alg:7s} {json.dumps(p):32s} mean FE-ST ERLE {score:6.2f} dB', flush=True)
            if best is None or score > best[0]:
                best = (score, p)
        res[alg] = {'params': best[1], 'erle': best[0]}
    # convergence speed on linear echo, T60 = 0.2 s, far-end only (criterion: >= 15 dB steady state)
    rng = np.random.default_rng(7)
    conv = {}
    for alg in GRID:
        st, t10 = [], []
        for k in range(4):
            f = dict(nl='none', ser=0.0, path_change=False, delay_ms=0.0, noise='none', snr=40, ne_only=False)
            sig, lab = make_clip(rng, pool, pool, make_rir_pair(rng, 0.2), f)
            echo = sig['y'] - sig['s'] - sig['n']
            o = la.run(alg, sig['x'], echo, params=res[alg]['params'])
            # 50-ms segments; segments without echo (speech pauses) carry no information about ERLE
            seg = FS // 20
            idx = list(range(0, len(echo) - seg + 1, seg))
            pw = np.array([np.mean(echo[i:i + seg] ** 2) for i in idx])
            active = pw > 1e-3 * np.max(pw)
            c = [erle(echo[i:i + seg], o['e'][i:i + seg], slice(None)) for i in idx]
            tail = np.zeros(len(echo), bool)
            tail[-3 * FS:] = True                 # steady state = power ratio over the last 3 s
            st.append(erle(echo, o['e'], tail))
            hit = [k for k in range(len(c) - 2) if all(active[k + j] and c[k + j] >= 10 for j in range(3))]
            t10.append((hit[0] + 1) * seg / FS if hit else np.inf)
        conv[alg] = {'steady_erle_db': float(np.mean(st)), 'time_to_10db_s': float(np.mean(t10))}
    res['convergence'] = conv
    ok = all(conv[a]['steady_erle_db'] >= 15 for a in GRID) and \
        all(conv[a]['time_to_10db_s'] <= conv['nlms']['time_to_10db_s'] for a in ('kalman', 'wrls'))
    res['P0_pass'] = bool(ok)
    json.dump(res, open(a.out, 'w'), indent=1)
    print(json.dumps(res, indent=1))
    print('P0_pass' if ok else 'P0_FAIL', flush=True)
    sys.exit(0 if ok else 4)
