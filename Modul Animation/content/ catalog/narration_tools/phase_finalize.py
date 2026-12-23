"""Finalize every synthesized item of a batch that is not finalized yet (align, shape pauses, verify, write the
narration folder), then run the voice-consistency check on the given IDs.
Usage: python phase_finalize.py <batch.json> <compare_out.json> [ID ...]"""
import os, sys, time, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('HF_HUB_OFFLINE', '1')
import produce
t0 = time.time()
done = produce.finalize_batch(sys.argv[1], log=lambda s: print(time.strftime('%H:%M:%S'), s, flush=True))
print(time.strftime('%H:%M:%S'), 'finalized', done, f'{time.time() - t0:.0f}s', flush=True)
ids = sys.argv[3:]
if ids:
    r = subprocess.run([sys.executable, os.path.join(HERE, 'voice_compare.py'), sys.argv[2], *ids])
    print(time.strftime('%H:%M:%S'), 'voice_compare rc', r.returncode, flush=True)
