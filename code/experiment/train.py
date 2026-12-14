"""Train one RES: python train.py --data D --alg nlms --inputs E,X --seed 0"""
import argparse, json, os, time, random
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from res_model import RES, SLOTS, FS, stft, load_clip, slot_signals, n_params, build_model, run_name, ARCHS


def read_meta(root, split):
    out = []
    for l in open(os.path.join(root, split, 'meta.jsonl')):
        try:
            out.append(json.loads(l))
        except ValueError:      # a line still being written by make_data.py
            pass
    return out


class Clips(Dataset):
    def __init__(self, root, split, alg, ids, crop_sec, seed, aug=False):
        self.root, self.split, self.alg, self.ids = root, split, alg, ids
        self.crop = int(FS * crop_sec) if crop_sec else None
        self.seed, self.aug = seed, aug

    def __len__(self):
        return len(self.ids)

    def __getitem__(self, i):
        sig = load_clip(self.root, self.split, self.ids[i], self.alg)
        n = len(sig['y'])
        if self.crop and self.crop < n:
            st = np.random.randint(0, n - self.crop + 1)
            sig = {k: v[st:st + self.crop] for k, v in sig.items()}
        if self.aug:
            # A2 augmentation: joint level change (real devices record at other levels) and errors in the echo
            # estimate D (gain error, late by up to 5 ms) so the model does not over-trust D in double talk
            g = 10 ** (np.random.uniform(-25, 5) / 20)
            sig = {k: (v * g).astype(np.float32) for k, v in sig.items()}
            d = sig['d'] * 10 ** (np.random.uniform(-4, 4) / 20)
            sh = np.random.randint(0, 81)
            if sh:
                d = np.concatenate([np.zeros(sh, np.float32), d[:-sh]])
            sig['d'] = d.astype(np.float32)
        return {k: torch.from_numpy(np.ascontiguousarray(v)) for k, v in sig.items()}


def _wif(w):
    np.random.seed(torch.initial_seed() % 2 ** 32)


def specs_of(batch, device):
    sl = slot_signals({k: v.to(device) for k, v in batch.items()})
    return {k: stft(v) for k, v in sl.items()}, stft(batch['s'].to(device))


def loss_fn(mask, E, S, beta=1.0):
    """MSE of power-law compressed magnitudes; beta > 1 weights over-suppression of the near-end (estimate
    below target) beta times more than residual echo or noise (estimate above target)."""
    d = (mask * E.abs() + 1e-8) ** 0.3 - (S.abs() + 1e-8) ** 0.3
    if beta == 1.0:
        return torch.mean(d ** 2)
    return torch.mean(torch.where(d < 0, beta, 1.0) * d ** 2)


@torch.no_grad()
def norm_stats(ds, device, n=200):
    acc = {s: [] for s in SLOTS}
    for i in range(min(n, len(ds))):
        b = {k: v[None] for k, v in ds[i].items()}
        sp, _ = specs_of(b, device)
        for s in SLOTS:
            acc[s].append(torch.log(sp[s].abs() ** 2 + 1e-8)[0])
    mean = torch.stack([torch.cat(acc[s]).mean(0) for s in SLOTS])
    std = torch.stack([torch.cat(acc[s]).std(0) + 1e-3 for s in SLOTS])
    return mean, std


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True)
    ap.add_argument('--alg', required=True)
    ap.add_argument('--inputs', required=True, help='comma list from E,X,D,Y (E required)')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--epochs', type=int, default=30)
    ap.add_argument('--batch', type=int, default=16)
    ap.add_argument('--crop', type=float, default=4.0)
    ap.add_argument('--n_train', type=int, default=0, help='0 = all')
    ap.add_argument('--n_val', type=int, default=200)
    ap.add_argument('--lr', type=float, default=1e-3)
    ap.add_argument('--patience', type=int, default=5)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--out', default='runs')
    ap.add_argument('--arch', default='res', choices=ARCHS)
    ap.add_argument('--beta', type=float, default=1.0, help='asymmetric loss weight on near-end over-suppression')
    ap.add_argument('--aug', type=int, default=0, help='1 = level and echo-estimate perturbation (A2)')
    a = ap.parse_args()
    inputs = a.inputs.split(',')
    assert 'E' in inputs and set(inputs) <= set(SLOTS)
    torch.manual_seed(a.seed); np.random.seed(a.seed); random.seed(a.seed)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    tag = a.arch
    if a.beta != 1.0 or a.aug:
        tag += f"-a2b{a.beta:g}" + ('' if a.aug else 'noaug')
    name = run_name(a.alg, inputs, a.seed, a.arch) if tag == a.arch else \
        f"{a.alg}_{''.join(s for s in SLOTS if s in inputs)}-{tag}_s{a.seed}"
    out = os.path.join(a.out, name)
    if os.path.exists(os.path.join(out, 'DONE')):
        print(f'{name}: already done, skipping'); return
    os.makedirs(out, exist_ok=True)
    tr_ids = [m['id'] for m in read_meta(a.data, 'train')]
    if a.n_train:
        tr_ids = tr_ids[:a.n_train]
    va_ids = [m['id'] for m in read_meta(a.data, 'val')][:a.n_val]
    tr = Clips(a.data, 'train', a.alg, tr_ids, a.crop, a.seed, aug=bool(a.aug))
    va = Clips(a.data, 'val', a.alg, va_ids, None, a.seed)
    g = torch.Generator(); g.manual_seed(a.seed)
    dl = DataLoader(tr, batch_size=a.batch, shuffle=True, num_workers=a.workers, drop_last=True,
                    generator=g, persistent_workers=a.workers > 0, worker_init_fn=_wif)
    dv = DataLoader(va, batch_size=8, shuffle=False, num_workers=a.workers)
    model = build_model(inputs, a.arch).to(device)
    m, s = norm_stats(tr, device)
    model.mean.copy_(m); model.std.copy_(s)
    opt = torch.optim.Adam(model.parameters(), lr=a.lr)
    sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.5, patience=2)
    cfg = dict(vars(a), name=name, tag=tag, params=n_params(model), device=device)
    json.dump(cfg, open(os.path.join(out, 'config.json'), 'w'), indent=1)
    print(f'{name}: {cfg["params"]} parameters, {len(tr_ids)} train clips, device {device}', flush=True)
    best, bad, log = 1e9, 0, []
    for ep in range(1, a.epochs + 1):
        t0 = time.time(); model.train(); tl = []
        for b in dl:
            sp, S = specs_of(b, device)
            mask, _ = model(sp)
            loss = loss_fn(mask, sp['E'], S, a.beta)
            opt.zero_grad(); loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step(); tl.append(loss.item())
        model.eval(); vl = []
        with torch.no_grad():
            for b in dv:
                sp, S = specs_of(b, device)
                mask, _ = model(sp)
                vl.append(loss_fn(mask, sp['E'], S, a.beta).item())
        trl, val = float(np.mean(tl)), float(np.mean(vl))
        sched.step(val)
        log.append(dict(epoch=ep, train=trl, val=val, lr=opt.param_groups[0]['lr'], sec=time.time() - t0))
        print(f'  ep {ep:2d} train {trl:.5f} val {val:.5f} lr {opt.param_groups[0]["lr"]:.1e} {time.time() - t0:.0f}s', flush=True)
        if val < best - 1e-5:
            best, bad = val, 0
            torch.save(model.state_dict(), os.path.join(out, 'best.pt'))
        else:
            bad += 1
            if bad >= a.patience:
                break
    json.dump(log, open(os.path.join(out, 'log.json'), 'w'), indent=1)
    open(os.path.join(out, 'DONE'), 'w').write(f'best_val {best}\n')


if __name__ == '__main__':
    main()
