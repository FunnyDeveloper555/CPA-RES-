"""Usable clean speech per split (speaker-disjoint). Exit code 1 if there is too little for the study."""
import sys
from dsp import SpeechPool, scan_speech
dirs = sys.argv[1:]
_, cnt = scan_speech(dirs)
print('files found:', cnt['found'], '| skipped Git-LFS placeholders:', cnt['lfs_placeholder'],
      '| skipped noisy far-end:', cnt['noisy_farend'])
need = {'train': 1000, 'val': 80, 'test': 120}
ok = True
for sp in ('train', 'val', 'test'):
    try:
        p = SpeechPool(dirs, sp)
        print(f'{sp:5s}: {len(p.files):5d} files, {len(p.speakers):4d} speakers, {p.hours:5.1f} h')
        ok &= len(p.files) >= need[sp]
    except Exception as e:
        print(f'{sp}: ERROR {e}')
        ok = False
if not ok:
    print('NOT ENOUGH SPEECH: SPEECH in settings.bat must point to folders with clean speech (.wav/.flac), '
          'and Git-LFS audio must be downloaded (fetch_speech.py).')
sys.exit(0 if ok else 1)
