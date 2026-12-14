"""Exploratory sensitivity check of the AECMOS scoring windows on the ICASSP 2023 blind test set (added 2026-12-10,
after the planned analysis; nothing here replaces the pre-registered scores).
  dt : the final third of each double-talk clip (as the ICASSP 2023 challenge report describes), instead of (T - 15)/2 s.
  nst: the whole near-end clip in consecutive 20-s pieces (AECMOS scores at most 20 s per call), duration-weighted mean;
       a last piece shorter than 5 s is dropped. The planned scores used only the first 20 s.
Same models, cached linear-stage outputs, scorer and CSV format as real_eval.py; CSVs go to <runs>/real_blind2023_sens."""
import argparse, glob, json, os, re, time
import numpy as np, torch
from multiprocessing import Pool
import real_eval as R

FS = R.FS


def pieces(scen, n):
    if scen == 'dt':
        return [(n - n // 3, n)]
    out, i = [], 0
    while i < n:
        j = min(n, i + 20 * FS)
        if j - i >= 5 * FS or not out:
            out.append((i, j))
        i = j
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True); ap.add_argument('--data', required=True); ap.add_argument('--runs', required=True)
    ap.add_argument('--workers', type=int, default=4); ap.add_argument('--include', default='')
    a = ap.parse_args(); a.set = 'blind2023'
    t0 = time.time()
    paths = R.clip_paths(a, None)
    clips = sorted(k for k in paths if k[1] in ('dt', 'nst'))
    out = os.path.join(a.data, 'real_blind2023')
    res_dir = os.path.join(a.runs, 'real_blind2023_sens'); os.makedirs(res_dir, exist_ok=True)
    print(f'{len(clips)} clips ' + str({s: sum(c[1] == s for c in clips) for s in ("dt", "nst")}), flush=True)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    pool = Pool(a.workers, initializer=R._init_scorer, initargs=(os.path.join(a.root, 'AECMOS', 'AECMOS_local'),))
    runs = sorted(r for st in ('stageA', 'stageB', 'followup', 'method', 'full') for r in glob.glob(os.path.join(a.runs, st, '*'))
                  if os.path.exists(os.path.join(r, 'best.pt')))
    for r in runs:
        cfg = json.load(open(os.path.join(r, 'config.json')))
        if a.include and not re.fullmatch(a.include, cfg['name']):
            continue
        p = os.path.join(res_dir, cfg['name'] + '.csv')
        if os.path.exists(p):
            continue
        model = R.build_model(cfg['inputs'].split(','), cfg.get('arch', 'res')).to(device)
        model.load_state_dict(torch.load(os.path.join(r, 'best.pt'), map_location=device)); model.eval()
        acc, buf = {}, []

        def flush():
            for (g, s, w), (ec, dg) in pool.map(R.score, buf):
                acc.setdefault((g, s), []).append((w, ec, dg))
            buf.clear()
        for g, s in clips:
            c = R.clip(out, g, s, cfg['alg'])
            enh = R.enhance(model, c, device)
            n = min(len(c['lpb']), len(c['y']), len(enh))
            for i, j in pieces(s, n):
                buf.append(((g, s, j - i), s, c['lpb'][i:j], c['y'][i:j], enh[i:j]))
            if len(buf) >= 48:
                flush()
        if buf:
            flush()
        rows = []
        for (g, s) in clips:
            v = np.array(acc[(g, s)], float); w = v[:, 0] / v[:, 0].sum()
            rows.append([g, s, f'{(w * v[:, 1]).sum():.4f}', f'{(w * v[:, 2]).sum():.4f}'])
        R.write_csv(p, rows)
        print(f'scored {cfg["name"]} ({time.time() - t0:.0f} s)', flush=True)
    pool.close()
    open(os.path.join(res_dir, 'DONE'), 'w').write('ok\n')
    print(f'ALL DONE ({time.time() - t0:.0f} s)', flush=True)


if __name__ == '__main__':
    main()
