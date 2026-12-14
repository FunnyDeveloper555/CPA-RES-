"""Download the clean near-end speech of the AEC Challenge synthetic set with Git LFS.

The folder holds 10,000 clips (1,622 speakers, about 3.2 GB) that are Git-LFS placeholders until pulled.
Safe to re-run: files already downloaded are not fetched again.
Usage: python fetch_speech.py --root C:\\data\\AEC-Challenge [--folder nearend_speech]
"""
import argparse
import os
import subprocess
import sys
import time


def placeholders(d):
    out = []
    for f in sorted(os.listdir(d)):
        p = os.path.join(d, f)
        if f.endswith('.wav') and os.path.getsize(p) < 1024:
            out.append(f)
    return out


def lfs_pull(root, include):
    r = subprocess.run(['git', 'lfs', 'pull', '--include=' + include], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        print('git lfs error:', (r.stderr or r.stdout)[-800:], flush=True)
    return r.returncode


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True)
    ap.add_argument('--folder', default='nearend_speech')
    a = ap.parse_args()
    rel = f'datasets/synthetic/{a.folder}'
    d = os.path.join(a.root, *rel.split('/'))
    n_all = sum(f.endswith('.wav') for f in os.listdir(d))
    todo = placeholders(d)
    print(f'{rel}: {n_all} files, {len(todo)} still Git-LFS placeholders', flush=True)
    t0 = time.time()
    if todo:
        # one pull for the whole folder (git-lfs downloads in parallel), then file lists for anything left
        lfs_pull(a.root, rel + '/*')
        todo = placeholders(d)
        print(f'  after folder pull: {len(todo)} placeholders left ({time.time() - t0:.0f} s)', flush=True)
        for attempt in range(3):
            if not todo:
                break
            for k in range(0, len(todo), 100):
                lfs_pull(a.root, ','.join(f'{rel}/{f}' for f in todo[k:k + 100]))
            todo = placeholders(d)
            print(f'  retry {attempt + 1}: {len(todo)} placeholders left ({time.time() - t0:.0f} s)', flush=True)
    gb = sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) / 1e9
    print(f'DONE: {n_all - len(todo)}/{n_all} files are audio ({gb:.2f} GB), {time.time() - t0:.0f} s', flush=True)
    # a handful of failures is harmless (the pool just has fewer files); many means the download is broken
    sys.exit(0 if len(todo) <= 0.01 * n_all else 2)
