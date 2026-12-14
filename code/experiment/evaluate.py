"""Evaluate trained RES runs on the test grids; one CSV row per clip with labels and metrics.
python evaluate.py --data D --runs runs/nlms_EX_s0 runs/nlms_ED_s0 --splits test,delay,neonly"""
import argparse, json, os, csv, glob
import numpy as np
import torch
from multiprocessing import Pool
from pesq_compat import pesq
from res_model import RES, SLOTS, FS, stft, istft, load_clip, slot_signals, build_model

EPS = 1e-12


def db(a, b):
    return float(10 * np.log10((np.sum(a ** 2) + EPS) / (np.sum(b ** 2) + EPS)))


def sisdr(ref, est):
    ref = ref - ref.mean(); est = est - est.mean()
    a = np.dot(est, ref) / (np.dot(ref, ref) + EPS)
    return db(a * ref, est - a * ref)


def regions(lab, n):
    t = np.arange(n) / FS
    ne = np.zeros(n, bool)
    if lab['ne_only']:
        ne[(t >= lab['ne_start']) & (t < lab['ne_end'])] = True
    else:
        ne[(t >= lab['ne_start']) & (t < lab['ne_end'])] = True
    fe = ~ne
    pre = fe & (t >= 0.25) & (t < 2.0)
    chg = np.zeros(n, bool)
    if lab['change_t'] > 0:
        chg = fe & (t >= lab['change_t']) & (t < lab['change_t'] + 3.0)
    post = fe & (t >= 2.0) & ~chg
    return ne, pre, post, chg


def metrics(job):
    lab, sig, out = job
    n = len(sig['y'])
    ne, pre, post, chg = regions(lab, n)
    y, e, s, nn = sig['y'], sig['e'], sig['s'], sig['n']
    sh, sp, rp, npart = out['s_hat'], out['s_part'], out['r_part'], out['n_part']
    r = e - s
    m = {}
    if not lab['ne_only']:
        for k, reg in (('pre', pre), ('post', post), ('chg', chg)):
            if reg.sum() > FS // 4:
                m[f'erle_aec_{k}'] = db(y[reg], e[reg])
                m[f'erle_{k}'] = db(y[reg], sh[reg])
        ref, est = s[ne], sh[ne]
        try:
            m['pesq_dt'] = float(pesq(FS, ref, est, 'wb'))
        except Exception:
            m['pesq_dt'] = np.nan
        m['sisdr_dt'] = sisdr(ref, est)
        gs = sp[ne]; ss = s[ne]
        ghat = np.dot(gs, ss) / (np.dot(ss, ss) + EPS)
        st = ghat * ss
        m['dsml'] = db(st, st - gs)
        m['resl'] = db(r[ne], rp[ne])
        if lab['noise'] != 'none':
            m['dsnr'] = db(sp[ne], npart[ne]) - db(s[ne], nn[ne])
    else:
        try:
            m['pesq_ne'] = float(pesq(FS, s[ne], sh[ne], 'wb'))
        except Exception:
            m['pesq_ne'] = np.nan
        if lab['noise'] != 'none':
            m['dsnr'] = db(sp[ne], npart[ne]) - db(s[ne], nn[ne])
    return m


@torch.no_grad()
def run_model(model, sigs, device):
    """sigs: list of dicts (equal length). Mask applied to E; also to S, R = E - S, N separately."""
    b = {k: torch.from_numpy(np.stack([g[k] for g in sigs])).to(device) for k in sigs[0]}
    sp = {k: stft(v) for k, v in slot_signals(b).items()}
    mask, _ = model(sp)
    n = b['y'].shape[1]
    S, N = stft(b['s']), stft(b['n'])
    outs = {
        's_hat': istft(mask * sp['E'], n),
        's_part': istft(mask * S, n),
        'r_part': istft(mask * (sp['E'] - S), n),
        'n_part': istft(mask * N, n),
    }
    return [{k: v[i].cpu().numpy().astype(np.float64) for k, v in outs.items()} for i in range(len(sigs))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--runs', nargs='+', required=True)
    ap.add_argument('--splits', default='test,delay,neonly')
    ap.add_argument('--workers', type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    pool = Pool(a.workers)
    runs = sorted({r for p in a.runs for r in (glob.glob(p) if any(c in p for c in '*?') else [p])})
    runs = [r for r in runs if os.path.exists(os.path.join(r, 'best.pt'))]
    for run in runs:
        cfg = json.load(open(os.path.join(run, 'config.json')))
        out_csv = os.path.join(run, 'eval.csv')
        if os.path.exists(out_csv):
            print('skip (exists)', out_csv); continue
        model = build_model(cfg['inputs'].split(','), cfg.get('arch', 'res')).to(device)
        model.load_state_dict(torch.load(os.path.join(run, 'best.pt'), map_location=device))
        model.eval()
        rows = []
        for split in a.splits.split(','):
            mp = os.path.join(a.data, split, 'meta.jsonl')
            if not os.path.exists(mp):
                continue
            meta = sorted((json.loads(l) for l in open(mp)), key=lambda m: m['id'])
            if a.limit:
                meta = meta[:a.limit]
            n_done = 0
            for c0 in range(0, len(meta), 64):           # stream in chunks to bound memory
                jobs = []
                for i in range(c0, min(c0 + 64, len(meta)), 8):
                    chunk = meta[i:i + 8]
                    sigs = [load_clip(a.data, split, m['id'], cfg['alg']) for m in chunk]
                    outs = run_model(model, sigs, device)
                    for m, g, o in zip(chunk, sigs, outs):
                        jobs.append((m, {k: v.astype(np.float64) for k, v in g.items()}, o))
                res = pool.map(metrics, jobs, chunksize=2)
                for (m, _, _), r in zip(jobs, res):
                    row = {'split': split, 'run': cfg['name'], 'alg': cfg['alg'], 'inputs': cfg['inputs'], 'arch': cfg.get('tag', cfg.get('arch', 'res')),
                           'seed': cfg['seed']}
                    row.update({k: m[k] for k in ('id', 'nl', 't60', 'ser', 'path_change', 'delay_ms', 'noise', 'snr', 'ne_only')})
                    row.update(r)
                    rows.append(row)
                n_done += len(jobs)
            jobs = range(n_done)
            print(f'{cfg["name"]} {split}: {len(jobs)} clips', flush=True)
        keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in rows[0], k))
        with open(out_csv, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    pool.close()


if __name__ == '__main__':
    main()
