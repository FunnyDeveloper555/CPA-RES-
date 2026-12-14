"""Held-out real-recording set for the beta = 4 confirmation (PLAN v2.2).

Rule (fixed before any run): AEC Challenge datasets/real GUIDs that have the same seven files as the original
selection (idea_a/fetch_real_subset.py: far-end single talk with and without movement, near-end single talk, double talk),
excluding the 300 GUIDs used so far (idea_a/real_subset_guids.json), sorted by md5(guid); the first N whose five files
used here (doubletalk mic+lpb, farend_singletalk mic+lpb, nearend_singletalk mic) download (Git LFS) and read as 16 kHz audio.
The list is written once to <data>/real_confirm_guids.json and reused on re-runs.
Usage: python select_real_confirm.py --root C:\\data\\AEC-Challenge --data C:\\data\\res_study_data [--n 300]
"""
import argparse, hashlib, json, os, subprocess, sys, time
import soundfile as sf

NEED = ('doubletalk_mic', 'doubletalk_lpb', 'farend_singletalk_mic', 'farend_singletalk_lpb', 'nearend_singletalk_mic')
ELIG = NEED + ('farend_singletalk_with_movement_mic', 'farend_singletalk_with_movement_lpb')   # as the original subset
REL = 'datasets/real'


def files_of(g):
    return [f'{g}_{n}.wav' for n in NEED]


def lfs_pull(root, paths):
    r = subprocess.run(['git', 'lfs', 'pull', '--include=' + ','.join(paths)], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        print('git lfs error:', (r.stderr or r.stdout)[-600:], flush=True)
    return r.returncode


def valid(d, g):
    for f in files_of(g):
        p = os.path.join(d, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1024:
            return False
        try:
            info = sf.info(p)
        except Exception:
            return False
        if info.samplerate != 16000 or info.frames < 16000:
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--data', required=True)
    ap.add_argument('--n', type=int, default=300)
    ap.add_argument('--batch', type=int, default=40)
    a = ap.parse_args()
    t0 = time.time()
    d = os.path.join(a.root, *REL.split('/'))
    out = os.path.join(a.data, 'real_confirm_guids.json')
    old = set(json.load(open(os.path.join(a.root, 'idea_a', 'real_subset_guids.json'))))
    names = set(os.listdir(d))
    # GUIDs may contain '_' (url-safe base64), so strip the known suffixes instead of splitting
    per = [{f[:-len(f'_{n}.wav')] for f in names if f.endswith(f'_{n}.wav')} for n in ELIG]
    guids = set.union(*per)
    elig = [g for g in set.intersection(*per) if g not in old]
    elig.sort(key=lambda g: hashlib.md5(g.encode()).hexdigest())
    print(f'{REL}: {len(guids)} GUIDs, {len(elig)} eligible and not used before', flush=True)
    if os.path.exists(out):
        chosen = json.load(open(out))
        print(f'reusing fixed list {out} ({len(chosen)} GUIDs)', flush=True)
        bad = [g for g in chosen if not valid(d, g)]
        for k in range(0, len(bad), a.batch):
            lfs_pull(a.root, [f'{REL}/{f}' for g in bad[k:k + a.batch] for f in files_of(g)])
        bad = [g for g in chosen if not valid(d, g)]
        print(f'DONE: {len(chosen) - len(bad)}/{len(chosen)} valid ({time.time() - t0:.0f} s)', flush=True)
        sys.exit(0 if not bad else 2)
    chosen, skipped, pos = [], [], 0
    while len(chosen) < a.n and pos < len(elig):
        cand = elig[pos:pos + a.batch]; pos += len(cand)
        todo = [g for g in cand if not valid(d, g)]
        for attempt in range(3):
            if not todo:
                break
            lfs_pull(a.root, [f'{REL}/{f}' for g in todo for f in files_of(g)])
            todo = [g for g in todo if not valid(d, g)]
        for g in cand:                      # keep md5 order; take the first n valid
            if len(chosen) >= a.n:
                break
            (chosen if g not in todo else skipped).append(g)
        print(f'  {len(chosen)}/{a.n} valid, {len(skipped)} skipped ({time.time() - t0:.0f} s)', flush=True)
    if len(chosen) < a.n:
        print(f'FAILED: only {len(chosen)} valid GUIDs', flush=True)
        sys.exit(2)
    json.dump(chosen, open(out, 'w'), indent=0)
    json.dump(skipped, open(out.replace('.json', '_skipped.json'), 'w'), indent=0)
    mb = sum(os.path.getsize(os.path.join(d, f)) for g in chosen for f in files_of(g)) / 1e6
    print(f'DONE: {len(chosen)} GUIDs fixed in {out} ({mb:.0f} MB), {len(skipped)} skipped, {time.time() - t0:.0f} s',
          flush=True)


if __name__ == '__main__':
    main()
