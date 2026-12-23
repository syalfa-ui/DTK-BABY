"""Batched VoxCPM2 synthesis. Same model weights, prompt, cfg_value, inference_timesteps and seed as the single
path (VoxCPM.generate); only the scheduling differs.

Why: on this CPU the decoder loop is bound by memory bandwidth - every generated patch reads ~8 GB of weights
(base LM 2.6 GB, residual LM 0.8 GB, and the local DiT 9x). Running B chunks through the same forward pass reads
the weights once for all B.

Faithfulness to the single path:
* every chunk is built exactly like VoxCPM2Model._generate_with_prompt_cache (mode ref_continuation) builds it;
* chunks are left-padded to a common length; pad positions are masked out of every attention (RoPE depends only on
  relative position, so real tokens see the same scores as without padding);
* each chunk has its own torch.Generator seeded with the profile seed and drawn in the same shapes and order as the
  single path's global RNG, so its flow-matching noise is the noise it would get if generated alone;
* stop rule, max_len, the 3 prompt-context patches, VAE decode and trimming are the library's;
* a chunk that trips the library's bad-case rule is regenerated with the library's own single path, continuing
  at seed+1 for the remaining attempts (the same retry sequence the single path would follow).
"""
import re, torch
import torch.nn.functional as F
from einops import rearrange
import voxcpm.modules.minicpm4.model as mm
import voxcpm.modules.locdit.unified_cfm as ucfm
from voxcpm.model.utils import get_dtype

FULL_MASK = True                                       # False: slice the cache to the filled part (the self-tested original)
_orig_attn_fwd = mm.MiniCPMAttention.forward
_orig_attn_step = mm.MiniCPMAttention.forward_step
_orig_cfm_fwd = ucfm.UnifiedCFM.forward


def _attn_fwd(self, hidden_states, position_emb, is_causal):
    mask = getattr(self, '_bmask_prefill', None)
    if mask is None:
        return _orig_attn_fwd(self, hidden_states, position_emb, is_causal)
    bsz, q_len, _ = hidden_states.size()
    q = self.q_proj(hidden_states).view(bsz, q_len, self.num_heads, self.head_dim).transpose(1, 2)
    k = self.k_proj(hidden_states).view(bsz, q_len, self.num_key_value_heads, self.head_dim).transpose(1, 2)
    v = self.v_proj(hidden_states).view(bsz, q_len, self.num_key_value_heads, self.head_dim).transpose(1, 2)
    if position_emb is not None:
        cos, sin = position_emb
        q, k = mm.apply_rotary_pos_emb(q, k, cos, sin)
    q, k, v = q.contiguous(), k.contiguous(), v.contiguous()
    out = F.scaled_dot_product_attention(q, k, v, attn_mask=mask, enable_gqa=True)
    out = out.transpose(1, 2).contiguous().reshape(bsz, q_len, self.num_heads * self.head_dim)
    return self.o_proj(out), (k, v)


def _attn_step(self, hidden_states, position_emb, position_id, kv_cache):
    keys = getattr(self, '_bmask_keys', None)
    if keys is None:
        return _orig_attn_step(self, hidden_states, position_emb, position_id, kv_cache)
    bsz, _ = hidden_states.size()
    q = self.q_proj(hidden_states).view(bsz, 1, self.num_heads, self.head_dim).transpose(1, 2)
    k = self.k_proj(hidden_states).view(bsz, 1, self.num_key_value_heads, self.head_dim).transpose(1, 2)
    v = self.v_proj(hidden_states).view(bsz, 1, self.num_key_value_heads, self.head_dim).transpose(1, 2)
    if position_emb is not None:
        cos, sin = position_emb
        q, k = mm.apply_rotary_pos_emb(q, k, cos, sin)
    key_cache, value_cache = kv_cache
    key_cache[:, :, position_id, :] = k
    value_cache[:, :, position_id, :] = v
    n = int(position_id.reshape(-1)[0]) + 1            # positions 0..n-1 are filled
    if not FULL_MASK:
        out = F.scaled_dot_product_attention(q.contiguous(), key_cache[:, :, :n].contiguous(), value_cache[:, :, :n].contiguous(),
                                             attn_mask=keys[:, None, None, :n], enable_gqa=True)
        out = out.transpose(1, 2).contiguous().reshape(bsz, self.num_heads * self.head_dim)
        return self.o_proj(out)
    # attend over the whole (contiguous) batch cache with the not-yet-filled positions masked out: same result as a
    # sliced cache, without copying ~0.2 GB of K/V per step (the copies cost page faults and system time)
    mask = keys[:, None, None, :] & (torch.arange(keys.size(1), device=keys.device) < n)
    out = F.scaled_dot_product_attention(q.contiguous(), key_cache, value_cache, attn_mask=mask, enable_gqa=True)
    out = out.transpose(1, 2).contiguous().reshape(bsz, self.num_heads * self.head_dim)
    return self.o_proj(out)


def _cfm_fwd(self, mu, n_timesteps, patch_size, cond, temperature=1.0, cfg_value=1.0, sway_sampling_coef=1.0,
             use_cfg_zero_star=True):
    gens = getattr(self, '_bgens', None)
    if gens is None:
        return _orig_cfm_fwd(self, mu, n_timesteps, patch_size, cond, temperature, cfg_value, sway_sampling_coef,
                             use_cfg_zero_star)
    t = patch_size
    zs = [torch.randn((1, self.in_channels, t), generator=g, device=mu.device, dtype=mu.dtype) if a else
          torch.zeros((1, self.in_channels, t), device=mu.device, dtype=mu.dtype) for g, a in zip(gens, self._bactive)]
    z = torch.cat(zs, 0) * temperature
    t_span = torch.linspace(1, 0, n_timesteps + 1, device=mu.device, dtype=mu.dtype)
    t_span = t_span + sway_sampling_coef * (torch.cos(torch.pi / 2 * t_span) - 1 + t_span)
    return self.solve_euler(x=z, t_span=t_span, mu=mu, cond=cond, cfg_value=cfg_value, use_cfg_zero_star=use_cfg_zero_star)


mm.MiniCPMAttention.forward = _attn_fwd
mm.MiniCPMAttention.forward_step = _attn_step
ucfm.UnifiedCFM.forward = _cfm_fwd


def _attn_modules(tts):
    return [l.self_attn for l in tts.base_lm.layers] + [l.self_attn for l in tts.residual_lm.layers]


def build_inputs(tts, target_text, cache):
    """Verbatim the ref_continuation branch of VoxCPM2Model._generate_with_prompt_cache (1-D tensors)."""
    text = cache.get("prompt_text", "") + target_text
    text_token = torch.LongTensor(tts.text_tokenizer(text))
    text_token = torch.cat([text_token, torch.tensor([tts.audio_start_token], dtype=torch.int32, device=text_token.device)], dim=-1)
    text_length = text_token.shape[0]
    ref_audio_feat = cache["ref_audio_feat"]; prompt_audio_feat = cache["audio_feat"]; prompt_audio_length = prompt_audio_feat.size(0)
    ref_tokens, ref_feats, ref_t_mask, ref_a_mask = tts._make_ref_prefix(ref_audio_feat, text_token.device)
    prompt_pad_token = torch.zeros(prompt_audio_length, dtype=torch.int32, device=text_token.device)
    text_pad_feat = torch.zeros((text_length, tts.patch_size, tts.audio_vae.latent_dim), dtype=torch.float32, device=text_token.device)
    text_token = torch.cat([ref_tokens, text_token, prompt_pad_token])
    audio_feat = torch.cat([ref_feats, text_pad_feat, prompt_audio_feat], dim=0)
    text_mask = torch.cat([ref_t_mask, torch.ones(text_length, dtype=torch.int32), torch.zeros(prompt_audio_length, dtype=torch.int32)])
    audio_mask = torch.cat([ref_a_mask, torch.zeros(text_length, dtype=torch.int32), torch.ones(prompt_audio_length, dtype=torch.int32)])
    return text_token, text_mask, audio_feat, audio_mask, len(tts.text_tokenizer(target_text))


def restore_single_cache(vox):
    tts = vox.tts_model; dt = get_dtype(tts.config.dtype)
    if not getattr(tts, '_single_cache_ok', True):
        tts.base_lm.setup_cache(1, tts.config.max_length, tts.device, dt); tts.residual_lm.setup_cache(1, tts.config.max_length, tts.device, dt)
        tts._single_cache_ok = True


def trim_memory():
    import gc, ctypes
    gc.collect(); ctypes.CDLL('libc.so.6').malloc_trim(0)


def clean_text(text):
    """VoxCPM.generate's own preprocessing (normalize=False)."""
    return re.sub(r"\s+", " ", text.replace("\n", " "))


@torch.inference_mode()
def generate_batch(vox, texts, cache, cfg_value, inference_timesteps, seed, min_len=2, max_len=2000, ratio=6.0,
                   streaming_prefix_len=4, stats=None):
    """Returns a list of (wav float32 numpy, badcase bool) in input order."""
    tts = vox.tts_model; dev = tts.device; dt = get_dtype(tts.config.dtype)
    B = len(texts); P = tts.patch_size
    built = [build_inputs(tts, clean_text(t), cache) for t in texts]
    lens = [b[0].shape[0] for b in built]; L = max(lens)
    mlen = [min(int(b[4] * ratio + 10), max_len) for b in built]
    tok, tm, fe, am, real = [], [], [], [], []
    for (t_, tmask, afeat, amask, _), n in zip(built, lens):
        p = L - n
        tok.append(torch.cat([torch.zeros(p, dtype=t_.dtype), t_]))
        tm.append(torch.cat([torch.zeros(p, dtype=tmask.dtype), tmask]))
        am.append(torch.cat([torch.zeros(p, dtype=amask.dtype), amask]))
        fe.append(torch.cat([torch.zeros((p,) + tuple(afeat.shape[1:]), dtype=afeat.dtype), afeat]))
        real.append(torch.cat([torch.zeros(p, dtype=torch.bool), torch.ones(n, dtype=torch.bool)]))
    text = torch.stack(tok).to(dev); text_mask = torch.stack(tm).to(dev); feat_mask = torch.stack(am).to(dev)
    feat = torch.stack(fe).to(dev).to(dt); real = torch.stack(real).to(dev)

    steps_cap = max(mlen); Lc = L + steps_cap + 2
    tts.base_lm.setup_cache(B, Lc, dev, dt); tts.residual_lm.setup_cache(B, Lc, dev, dt)
    causal = torch.tril(torch.ones(L, L, dtype=torch.bool, device=dev))
    pmask = (causal[None] & real[:, None, :]) | torch.eye(L, dtype=torch.bool, device=dev)[None]   # pads attend only to themselves (no all-masked rows)
    pmask = pmask[:, None]
    attn = _attn_modules(tts)
    keys = torch.zeros(B, Lc, dtype=torch.bool, device=dev); keys[:, :L] = real; keys[:, L:] = True
    gens = [torch.Generator(device='cpu').manual_seed(int(seed)) for _ in range(B)]
    active = [True] * B; fin = [0] * B
    cfm = tts.feat_decoder
    import time as _t; t_a = _t.time(); t_b = None
    try:
        for a in attn: a._bmask_prefill = pmask
        prefill_encoder = getattr(tts, "_feat_encoder_raw", tts.feat_encoder)
        feat_embed = tts.enc_to_lm_proj(prefill_encoder(feat))
        scale_emb = tts.config.lm_config.scale_emb if tts.config.lm_config.use_mup else 1.0
        text_embed = tts.base_lm.embed_tokens(text) * scale_emb
        combined_embed = text_mask.unsqueeze(-1) * text_embed + feat_mask.unsqueeze(-1) * feat_embed
        prefix_feat_cond = feat[:, -1, ...]
        n_audio = int(feat_mask[0].sum())          # identical prompt audio for every chunk
        context_len = min(streaming_prefix_len - 1, n_audio)
        pred_feat_seq = list(feat[:, L - context_len:L, :, :].split(1, dim=1))
        enc_outputs, kv = tts.base_lm(inputs_embeds=combined_embed, is_causal=True)
        tts.base_lm.kv_cache.fill_caches(kv)
        enc_outputs = tts.fsq_layer(enc_outputs) * feat_mask.unsqueeze(-1) + enc_outputs * text_mask.unsqueeze(-1)
        lm_hidden = enc_outputs[:, -1, :]
        residual_enc_inputs = tts.fusion_concat_proj(torch.cat((enc_outputs, feat_mask.unsqueeze(-1) * feat_embed), dim=-1))
        res_out, rkv = tts.residual_lm(inputs_embeds=residual_enc_inputs, is_causal=True)
        tts.residual_lm.kv_cache.fill_caches(rkv)
        residual_hidden = res_out[:, -1, :]
        for a in attn: a._bmask_prefill = None; a._bmask_keys = keys
        cfm._bgens = gens; cfm._bactive = active
        t_b = _t.time()
        for i in range(steps_cap):
            dit_hidden = torch.cat((tts.lm_to_dit_proj(lm_hidden), tts.res_to_dit_proj(residual_hidden)), dim=-1)
            pred_feat = tts.feat_decoder(mu=dit_hidden, patch_size=P, cond=prefix_feat_cond.transpose(1, 2).contiguous(),
                                         n_timesteps=inference_timesteps, cfg_value=cfg_value).transpose(1, 2)
            curr_embed = tts.enc_to_lm_proj(tts.feat_encoder(pred_feat.unsqueeze(1)))
            pred_feat_seq.append(pred_feat.unsqueeze(1)); prefix_feat_cond = pred_feat
            stop_flag = tts.stop_head(tts.stop_actn(tts.stop_proj(lm_hidden))).argmax(dim=-1).tolist()
            for b in range(B):
                if active[b] and ((i > min_len and stop_flag[b] == 1) or i + 1 >= mlen[b]):
                    active[b] = False; fin[b] = i + 1
            if not any(active):
                break
            lm_hidden = tts.base_lm.forward_step(curr_embed[:, 0, :], torch.tensor([tts.base_lm.kv_cache.step()], device=dev)).clone()
            lm_hidden = tts.fsq_layer(lm_hidden)
            cri = tts.fusion_concat_proj(torch.cat((lm_hidden, curr_embed[:, 0, :]), dim=-1))
            residual_hidden = tts.residual_lm.forward_step(cri, torch.tensor([tts.residual_lm.kv_cache.step()], device=dev)).clone()
        if stats is not None:
            stats.update(steps=i + 1, L=L, B=B, fin=list(fin), prefill_s=round(t_b - t_a, 2), loop_s=round(_t.time() - t_b, 2))
    finally:
        for a in attn:
            a._bmask_prefill = None; a._bmask_keys = None
        cfm._bgens = None; cfm._bactive = None
        # free the batch caches; the library's full-size B=1 cache is rebuilt only when the single path runs (restore_single_cache)
        tts.base_lm.setup_cache(1, 16, dev, dt); tts.residual_lm.setup_cache(1, 16, dev, dt); tts._single_cache_ok = False
    seq = torch.cat(pred_feat_seq, dim=1)
    out = []
    decode_patch_len = P * tts._decode_chunk_size
    for b in range(B):
        sb = seq[b:b + 1, :context_len + fin[b]]
        bad = fin[b] >= built[b][4] * ratio
        feat_pred = rearrange(sb, "b t p d -> b d (t p)", b=1, p=P)
        audio = tts.audio_vae.decode(feat_pred.to(torch.float32))
        audio = audio[..., decode_patch_len * context_len:].squeeze(1).cpu() if context_len > 0 else audio.squeeze(1).cpu()
        out.append((audio.squeeze(0).numpy(), bad))
    if stats is not None:
        stats['decode_s'] = round(_t.time() - t_a - stats.get('prefill_s', 0) - stats.get('loop_s', 0), 2)
    return out
