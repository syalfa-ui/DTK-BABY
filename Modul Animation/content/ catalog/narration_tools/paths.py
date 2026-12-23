"""One place for model locations. Everything lives under <production>/models/ unless an environment
variable points elsewhere. profile.json's "model_dir_default" (../../models/VoxCPM2, relative to the
profile folder) resolves to the same <production>/models/VoxCPM2 as VOXCPM2 below."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # <production>/
MODELS = os.environ.get("BUMILIY_MODELS_DIR", os.path.join(ROOT, "models"))

VOXCPM2 = os.environ.get("VOXCPM2_MODEL_DIR", os.path.join(MODELS, "VoxCPM2"))      # synthesis
ALIGNER_CACHE = os.environ.get("BUMILIY_ALIGNER_CACHE", os.path.join(MODELS, "hf"))  # forced aligner (HF cache)
WHISPER_CACHE = os.environ.get("BUMILIY_WHISPER_CACHE", os.path.join(MODELS, "whisper"))  # check only
ECAPA_DIR = os.environ.get("BUMILIY_ECAPA_DIR", os.path.join(MODELS, "ecapa"))      # check only
