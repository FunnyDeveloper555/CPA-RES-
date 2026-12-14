"""Environment check: Python packages, GPU, PESQ and pyroomacoustics (bundled in ./vendor). Exit 1 on a problem."""
import sys
import importlib

ok = True
print('python', sys.version.split()[0], sys.executable)
for m in ('numpy', 'scipy', 'soundfile', 'pandas', 'torch', 'pyroomacoustics'):
    try:
        mod = importlib.import_module(m)
        print(f'  {m:16s} {getattr(mod, "__version__", "?")}  ({getattr(mod, "__file__", "")})')
    except Exception as e:
        print(f'  {m:16s} MISSING: {e}')
        ok = False
try:
    import torch
    cuda = torch.cuda.is_available()
    print('  CUDA available:', cuda, '|', torch.cuda.get_device_name(0) if cuda else 'training would run on the CPU (slow)')
    if cuda:
        free, total = torch.cuda.mem_get_info()
        print(f'  GPU memory free {free / 2**30:.1f} of {total / 2**30:.1f} GiB')
        x = torch.randn(16, 400, 644, device='cuda')
        g = torch.nn.GRU(644, 256, 2, batch_first=True).cuda()
        g(x)[0].sum().backward()
        print('  GPU GRU forward/backward: OK')
except Exception as e:
    print('  GPU test failed:', e)
    ok = False
try:
    import numpy as np
    from pesq_compat import pesq, _pkg_pesq
    rng = np.random.default_rng(0)
    t = np.arange(3 * 16000) / 16000
    s = np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 1.5 * t) > 0) + 0.05 * rng.standard_normal(len(t))
    v = pesq(16000, s, s + 0.1 * rng.standard_normal(len(s)), 'wb')
    print(f'  PESQ self-test {v:.3f} (valid range 1.0-4.64) via', 'pesq package' if _pkg_pesq else 'bundled pesq_score library')
    ok &= 1.0 <= v <= 4.65
except Exception as e:
    print('  PESQ failed:', e)
    ok = False
try:
    import numpy as np
    from simulate import make_rir_pair
    from dsp import FS
    h = make_rir_pair(np.random.default_rng(0), 0.5)['h1']
    i0 = int(np.argmax(np.abs(h))) + int(0.05 * FS)          # late tail starts 50 ms after the direct path
    env = np.convolve(h[i0:] ** 2, np.ones(160) / 160, 'valid')
    k = int(len(env) * 0.8)
    slope = np.polyfit(np.arange(k) / FS, 10 * np.log10(env[:k] + 1e-30), 1)[0]
    print(f'  RIR test (pyroomacoustics): target late-tail T60 0.50 s, measured {-60 / slope:.2f} s')
except Exception as e:
    print('  RIR test failed:', e)
    ok = False
print('ENV OK' if ok else 'ENV PROBLEM')
sys.exit(0 if ok else 1)
