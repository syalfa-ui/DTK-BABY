"""Load VoxCPM2 on a CPU with ~7 GB RAM.
Two workarounds, library code untouched:
1. torch>=2.16 lacks torch.jit.script; VoxCPM uses it only as a speed decorator -> plain function.
2. VoxCPM builds the 2B model in float32 (~9 GB) and reads model.safetensors fully into RAM.
   We build it directly in bfloat16 (the checkpoint's own dtype) and map the weights from disk (zero-copy)."""
import json, mmap, struct, torch
torch.set_num_threads(2)
if not hasattr(torch.jit, 'script'):
    torch.jit.script = lambda fn=None, *a, **k: fn
_DT = {'BF16': torch.bfloat16, 'F16': torch.float16, 'F32': torch.float32, 'I64': torch.int64, 'I32': torch.int32, 'BOOL': torch.bool}
def mmap_load_file(path, device='cpu'):
    f = open(path, 'rb'); n = struct.unpack('<Q', f.read(8))[0]; hdr = json.loads(f.read(n)); base = 8 + n
    mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_COPY)  # private copy-on-write map: pages come from the file, not RAM
    out = {}
    for k, v in hdr.items():
        if k == '__metadata__': continue
        s, e = v['data_offsets']; dt = _DT[v['dtype']]
        t = torch.frombuffer(mm, dtype=dt, count=(e - s) // dt.itemsize, offset=base + s) if e > s else torch.empty(0, dtype=dt)
        out[k] = t.reshape(v['shape'])
    return out
import voxcpm.model.voxcpm as vm
import voxcpm.model.voxcpm2 as vm2
vm.load_file = mmap_load_file
vm2.load_file = mmap_load_file
# 3. Let the model's parameters BE the mapped tensors (assign=True) instead of copying them into a second
#    4.6 GB set of buffers; the freshly built bf16 parameters are then freed.
_orig_lsd = vm.VoxCPMModel.load_state_dict
def _lsd_assign(self, sd, strict=True, assign=False):
    return _orig_lsd(self, sd, strict=strict, assign=True)
vm.VoxCPMModel.load_state_dict = _lsd_assign
_orig_lsd2 = vm2.VoxCPM2Model.load_state_dict
def _lsd2_assign(self, sd, strict=True, assign=False):
    r = _orig_lsd2(self, sd, strict=strict, assign=True)
    import gc, ctypes; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)   # free build-time buffers BEFORE warm-up
    return r
vm2.VoxCPM2Model.load_state_dict = _lsd2_assign
# 4. torch.jit.script used to fuse AudioVAE's Snake activation ("1.4x model speed up" in the library). Without it the
#    activation makes four full-size temporaries per call. Same operations in the same order, computed in place:
#    bit-identical output (checked with torch.equal), ~2.8x faster for this function.
import voxcpm.modules.audiovae.audio_vae_v2 as _av2
def _snake_inplace(x, alpha):
    shape = x.shape
    x = x.reshape(shape[0], shape[1], -1)
    t = alpha * x
    t.sin_(); t.pow_(2); t.mul_((alpha + 1e-9).reciprocal()); t.add_(x)
    return t.reshape(shape)
_av2.snake = _snake_inplace
from voxcpm import VoxCPM
import warnings; warnings.filterwarnings('ignore', message='.*non-writable.*')
def load(path):
    prev = torch.get_default_dtype(); torch.set_default_dtype(torch.bfloat16)
    try:
        m = VoxCPM.from_pretrained(path, load_denoiser=False)
    finally:
        torch.set_default_dtype(prev)
    import gc, ctypes; gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)  # hand freed build-time buffers back to the OS
    return m
