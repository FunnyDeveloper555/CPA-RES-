"""Follow-up: add one more linear stage to clips that already exist (reads <id>_base.flac and the near-end
window from meta.jsonl, writes <id>_<alg>.flac). Resumable. Writes <data>/<alg>_DONE when every split is done.
python add_alg.py --data D --alg kalmandtd --params_from kalman --splits train,val,test,delay,neonly"""
import argparse, json, os
import numpy as np
import soundfile as sf
from multiprocessing import Pool
from dsp import FS
import linear_aec as la
from make_data import ne_mask

G = {}


def _init(alg, params):
    G['alg'], G['params'] = alg, params


def work(args):
    root, split, m = args
    out = os.path.join(root, split, f"{m['id']}_{G['alg']}.flac")
    if os.path.exists(out):
        return 0
    b, _ = sf.read(os.path.join(root, split, f"{m['id']}_base.flac"), dtype='float64')
    x, y = b[:, 0], b[:, 1]
    o = la.run(G['alg'], x, y, params=G['params'], ne_active=ne_mask(m, len(y)))
    z = np.stack([o['e'], o['dhat']], 1)
    tmp = out + '.tmp.flac'
    sf.write(tmp, np.clip(z, -0.999, 0.999), FS, subtype='PCM_16')
    os.replace(tmp, out)
    return 1


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--alg', default='kalmandtd')
    ap.add_argument('--params_from', default='kalman', help='take the tuned parameters of this stage from p0_linear.json')
    ap.add_argument('--lin_params', default='p0_linear.json')
    ap.add_argument('--splits', default='train,val,test,delay,neonly')
    ap.add_argument('--workers', type=int, default=4)
    a = ap.parse_args()
    lin = json.load(open(a.lin_params)) if os.path.exists(a.lin_params) else {}
    params = lin.get(a.params_from, {}).get('params')
    print(f'{a.alg}: parameters of {a.params_from} = {params}', flush=True)
    with Pool(a.workers, initializer=_init, initargs=(a.alg, params)) as pool:
        for split in a.splits.split(','):
            metas = [json.loads(l) for l in open(os.path.join(a.data, split, 'meta.jsonl')) if l.strip()]
            n = 0
            for k, r in enumerate(pool.imap_unordered(work, [(a.data, split, m) for m in metas], chunksize=4)):
                n += r
                if (k + 1) % 200 == 0:
                    print(f'  {split}: {k + 1}/{len(metas)}', flush=True)
            print(f'{split}: {len(metas)} clips ({n} new)', flush=True)
    open(os.path.join(a.data, f'{a.alg}_DONE'), 'w').write('ok\n')
    print('DONE', flush=True)
