"""Download and check an AEC Challenge blind test set with Git LFS: ICASSP 2022 (PLAN v3.0/v3.1) or ICASSP 2023 (PLAN v4.0).

Every mic/loopback .wav in doubletalk/, farend-singletalk/ and nearend-singletalk/ must be real audio (not an LFS
placeholder) and read as audio at 16 kHz or more (real_eval.py resamples to 16 kHz). Enrollment files (*_enrl.wav,
2023 set) are not used and not downloaded. Safe to re-run. Exit 0 only if every file passes.
Usage: python fetch_blind.py --root C:\\data\\AEC-Challenge [--set 2023]
"""
import argparse, os, subprocess, sys, time
import soundfile as sf

REL = 'datasets/blind_test_set_icassp2022'
SETS = {'2022': 'datasets/blind_test_set_icassp2022', '2023': 'datasets/blind_test_set_icassp2023'}
SUBS = ('doubletalk', 'farend-singletalk', 'nearend-singletalk')


def wavs(root):
    out = []
    for s in SUBS:
        d = os.path.join(root, *REL.split('/'), s)
        out += [(s, f) for f in sorted(os.listdir(d)) if f.endswith(('_mic.wav', '_lpb.wav'))]
    return out


def ok(root, s, f):
    p = os.path.join(root, *REL.split('/'), s, f)
    if os.path.getsize(p) < 1024:
        return False
    try:
        return sf.info(p).samplerate >= 16000
    except Exception:
        return False


def lfs_pull(root, include):
    r = subprocess.run(['git', 'lfs', 'pull', '--include=' + include, '--exclude=*_enrl.wav'], cwd=root,
                       capture_output=True, text=True)
    if r.returncode != 0:
        print('git lfs error:', (r.stderr or r.stdout)[-600:], flush=True)
    return r.returncode


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--set', default='2022', choices=sorted(SETS))
    a = ap.parse_args()
    REL = SETS[a.set]
    t0 = time.time()
    files = wavs(a.root)
    todo = [x for x in files if not ok(a.root, *x)]
    print(f'{REL}: {len(files)} wav files, {len(todo)} to download', flush=True)
    if todo:
        lfs_pull(a.root, REL + '/**')
        todo = [x for x in todo if not ok(a.root, *x)]
        print(f'  after folder pull: {len(todo)} left ({time.time() - t0:.0f} s)', flush=True)
    for attempt in range(3):
        if not todo:
            break
        for k in range(0, len(todo), 40):
            lfs_pull(a.root, ','.join(f'{REL}/{s}/{f}' for s, f in todo[k:k + 40]))
        todo = [x for x in todo if not ok(a.root, *x)]
        print(f'  retry {attempt + 1}: {len(todo)} left ({time.time() - t0:.0f} s)', flush=True)
    counts = {s: sum(1 for t, f in files if t == s and f.endswith('_mic.wav')) for s in SUBS}
    gb = sum(os.path.getsize(os.path.join(a.root, *REL.split('/'), s, f)) for s, f in files) / 1e9
    print(f'DONE: clips {counts}; {len(files) - len(todo)}/{len(files)} files valid ({gb:.2f} GB), '
          f'{time.time() - t0:.0f} s', flush=True)
    for s, f in todo[:20]:
        print('  not valid:', s, f, flush=True)
    sys.exit(0 if not todo else 2)
