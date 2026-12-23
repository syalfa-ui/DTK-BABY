"""Word-level forced alignment for Bumiliy narration.

CTC forced alignment (Viterbi over the CTC trellis) with a character-level wav2vec2 CTC model (20 ms frames).
Production model: `indonesian-nlp/wav2vec2-large-xlsr-indonesian` (Apache-2.0). The approved v6 test audios were
aligned with `MahmoudAshraf/mms-300m-1130-forced-aligner` (CC BY-NC 4.0): Aligner(model_id=MMS_MODEL_ID, revision=None).
The known script is aligned to the audio, so every on-screen word gets a start and end time;
nothing is guessed from word counts or audio length.
"""
import re
import numpy as np

# Production aligner (from batch01): Apache-2.0, fine-tuned from facebook/wav2vec2-large-xlsr-53 on Indonesian
# Common Voice. Pinned to the commit of its safetensors weights (HF PR #2), so no pickled checkpoint is loaded.
MODEL_ID = "indonesian-nlp/wav2vec2-large-xlsr-indonesian"
REVISION = "c481c72ac326e0a1ca6ea64dd09add845d0ef42a"
# Used for the approved v6 test audios only. CC BY-NC 4.0 (non-commercial): not part of the production pipeline.
MMS_MODEL_ID = "MahmoudAshraf/mms-300m-1130-forced-aligner"
FRAME_S = 0.02
from lexicon import number_words, heard_words


def spoken_words(display_token: str):
    return heard_words(display_token)


class Aligner:
    def __init__(self, device="cpu", cache_dir=None, model_id=MODEL_ID, revision=REVISION):
        """model_id: any character-level wav2vec2 CTC model with 20 ms frames. If its vocabulary has a word
        delimiter ("|"), it is placed between words (it belongs to no word)."""
        import torch
        if cache_dir is None:
            from paths import ALIGNER_CACHE as cache_dir
        from transformers import AutoModelForCTC, AutoTokenizer
        self.torch = torch; self.model_id = model_id; self.revision = revision
        # safetensors only: a pickled checkpoint (pytorch_model.bin) is never loaded
        self.model = AutoModelForCTC.from_pretrained(model_id, revision=revision, cache_dir=cache_dir, use_safetensors=True).to(device).eval()
        self.tok = AutoTokenizer.from_pretrained(model_id, revision=revision, cache_dir=cache_dir)
        self.vocab = self.tok.get_vocab()
        self.blank = self.vocab.get("<blank>", self.tok.pad_token_id)
        self.device = device
        self.sep = self.vocab.get("|")

    def emissions(self, wav16):
        torch = self.torch
        x = torch.tensor(wav16, dtype=torch.float32)[None].to(self.device)
        x = (x - x.mean()) / (x.std() + 1e-7)
        out = []
        win, hop = 16000 * 30, 16000 * 28          # 30 s windows, 2 s overlap, for long audio
        with torch.no_grad():
            if x.shape[1] <= win:
                return torch.log_softmax(self.model(x).logits[0], -1).cpu().numpy()
            start = 0
            while start < x.shape[1]:
                seg = x[:, start:start + win]
                lp = torch.log_softmax(self.model(seg).logits[0], -1).cpu().numpy()
                keep_from = 0 if start == 0 else int(1.0 / FRAME_S)
                keep_to = lp.shape[0] if start + win >= x.shape[1] else lp.shape[0] - int(1.0 / FRAME_S)
                out.append(lp[keep_from:keep_to]); start += hop
            return np.concatenate(out)

    def align(self, wav16, display_tokens):
        """Return one dict per display token: start/end seconds and mean CTC log-prob (confidence)."""
        words = [spoken_words(t) for t in display_tokens]
        ids, owner = [], []                       # token ids and which display token they belong to
        for di, ws in enumerate(words):
            for w in ws:
                if self.sep is not None and ids:
                    ids.append(self.sep); owner.append(None)
                for ch in w:
                    if ch in self.vocab:
                        ids.append(self.vocab[ch]); owner.append(di)
        em = self.emissions(wav16)
        path = _viterbi(em, ids, self.blank)      # list of (token_index, frame)
        spans = {}
        for ti, fr in path:
            if owner[ti] is not None:
                spans.setdefault(owner[ti], []).append((fr, em[fr, ids[ti]]))
        res = []
        for di, tok in enumerate(display_tokens):
            fr = spans.get(di)
            if not fr:
                res.append(dict(text=tok, start=None, end=None, score=None)); continue
            frames = [f for f, _ in fr]
            res.append(dict(text=tok, start=round(min(frames) * FRAME_S, 3), end=round((max(frames) + 1) * FRAME_S, 3),
                            score=round(float(np.exp(np.mean([s for _, s in fr]))), 3)))
        return res


def _viterbi(em, ids, blank):
    """CTC forced alignment: best path through blank/token states; returns (token_index, frame) per emitting frame."""
    T, S = em.shape[0], 2 * len(ids) + 1
    lab = np.full(S, blank); lab[1::2] = ids
    NEG = -1e30
    dp = np.full((T, S), NEG); bp = np.zeros((T, S), dtype=np.int8)
    dp[0, 0] = em[0, lab[0]]; dp[0, 1] = em[0, lab[1]]
    skip_ok = np.zeros(S, dtype=bool)
    skip_ok[3::2] = lab[3::2] != lab[1:-2:2]
    for t in range(1, T):
        stay = dp[t - 1]
        prev1 = np.concatenate([[NEG], dp[t - 1, :-1]])
        prev2 = np.concatenate([[NEG, NEG], dp[t - 1, :-2]]); prev2[~skip_ok] = NEG
        stack = np.stack([stay, prev1, prev2])
        bp[t] = stack.argmax(0); dp[t] = stack.max(0) + em[t, lab]
    s = S - 1 if dp[-1, S - 1] >= dp[-1, S - 2] else S - 2
    path = []
    for t in range(T - 1, -1, -1):
        if s % 2 == 1:
            path.append(((s - 1) // 2, t))
        s -= int(bp[t, s])
    return path[::-1]
