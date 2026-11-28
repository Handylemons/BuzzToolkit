"""Step 2 of the host-voice trainer: turn the corpus into Chatterbox training features (GPU).

    tools/clone_venv/Scripts/python.exe -m voice_trainer.features --work <dir>

Per clip (exactly what Chatterbox computes for a reference at inference time):
  tokens   S3 speech tokens, 25 Hz, from the 16 kHz audio (s3gen.tokenizer)
  mel      S3Gen 80-bin mel at 24 kHz (50 Hz frames, = 2 x tokens; audio padded to 40 ms)
  xvec     CAMPPlus speaker x-vector (s3gen.speaker_encoder, 16 kHz) - S3Gen conditioning
  ve       voice-encoder speaker embedding (256) - T3 conditioning
  text     T3 text tokens of the normalised transcript (question clips / exact text only)
Written to <work>/features/shard_NNN.pt (lists of dicts, 500 clips per shard) + speakers.json
(cosine similarity of each clip's x-vector to the host centroid, used to drop other voices).
"""
import argparse
import glob
import json
import os
import sys
import time

import librosa
import numpy as np
import soundfile as sf
import torch

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from chatterbox.tts import ChatterboxTTS, punc_norm  # noqa: E402
import buzz_respell  # noqa: E402
from voice_trainer.data import describe, pick_device, record_speed, work_lang  # noqa: E402

SHARD = 500


def load_model(iso):
    """English -> Chatterbox's English model; any other language -> the multilingual one (same
    S3Gen and voice encoder, its own T3 and text tokenizer)."""
    if iso == "en":
        model = ChatterboxTTS.from_pretrained(device=pick_device())
    else:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        model = ChatterboxMultilingualTTS.from_pretrained(device=pick_device())
    model.buzz_iso = iso
    return model


def norm_text(t):
    """Same normalisation as buzz_voice.host_line (ALL CAPS -> sentence case) + Chatterbox's."""
    t = t.strip()
    if t.isupper():
        t = t.lower()
        t = t[:1].upper() + t[1:]
    return punc_norm(t)


@torch.inference_mode()
def extract(model, wav24, text):
    dev = model.device
    n = len(wav24) // 960 * 960                       # 40 ms multiple -> mel = 2 x tokens exactly
    wav24 = wav24[:n]
    wav16 = librosa.resample(wav24, orig_sr=24000, target_sr=16000)
    s3 = model.s3gen
    w24 = torch.from_numpy(wav24).float().to(dev)[None]
    w16 = torch.from_numpy(wav16).float().to(dev)[None]
    mel = s3.mel_extractor(w24)[0]                                   # (80, T)
    tok, tl = s3.tokenizer(w16)
    tok = tok[0, :tl[0]]
    T = min(len(tok), mel.shape[1] // 2)
    tok, mel = tok[:T], mel[:, :2 * T]
    xvec = s3.speaker_encoder.inference(w16)[0]
    ve = model.ve.embeds_from_wavs([wav16], sample_rate=16000)[0]
    item = {"tokens": tok.short().cpu(), "mel": mel.half().cpu(), "xvec": xvec.float().cpu(),
            "ve": torch.from_numpy(np.asarray(ve)).float()}
    if text:
        item["text"] = text_tokens(model, text)
    return item


def text_tokens(model, text):
    """Tokenised exactly as buzz_tts_clone.generate will at inference (pronunciation list included)."""
    iso = getattr(model, "buzz_iso", "en")
    t, tag = buzz_respell.prepare(norm_text(text), iso)
    if iso == "en":
        return model.tokenizer.text_to_tokens(t)[0].short().cpu()
    return model.tokenizer.text_to_tokens(t, language_id=tag)[0].short().cpu()


def retext(work):
    """Re-tokenise the training text of every prepared clip with the current pronunciation list and
    number spelling (minutes, not the hours of a full features run). Returns how many changed."""
    model = load_model(work_lang(work)[1])
    changed = total = 0
    for f in sorted(glob.glob(os.path.join(work, "features", "shard_*.pt"))):
        items, dirty = torch.load(f), False
        for it in items:
            if "text" in it and it.get("raw_text"):
                total += 1
                new = text_tokens(model, it["raw_text"])
                if not torch.equal(new, it["text"]):
                    it["text"], dirty = new, True
                    changed += 1
        if dirty:
            torch.save(items, f + ".tmp")
            os.replace(f + ".tmp", f)
    print("training text: %d of %d clips changed by the pronunciation list / numbers" % (changed, total), flush=True)
    import buzz_pronounce
    buzz_pronounce.stamp_training_text(work, work_lang(work)[1])
    return changed


def main(work, limit=0):
    """limit > 0 (run.py --preview): stop once that many clips are done, spread over the whole corpus so
    questions and commentary are both in it. A later full run carries on from there."""
    out_dir = os.path.join(work, "features")
    os.makedirs(out_dir, exist_ok=True)
    man = [json.loads(l) for l in open(os.path.join(work, "manifest.jsonl"), encoding="utf-8")]
    man = [m for m in man if m["dur"] <= 20.0]
    done = set()
    for f in glob.glob(os.path.join(out_dir, "shard_*.pt")):
        done |= {it["id"] for it in torch.load(f)}
    todo = [m for m in man if m["id"] not in done]
    if limit and len(done) < limit:
        k = max(1, len(man) // limit)
        todo = [m for m in man[::k] if m["id"] not in done][:limit - len(done)]
    elif limit:
        todo = []
    print("clips %d, already done %d, to do %d" % (len(man), len(done), len(todo)), flush=True)
    model = load_model(work_lang(work)[1]) if todo else None
    if model is not None:
        print(describe(str(model.device).split(":")[0]), flush=True)
    t0 = time.time()
    shard_no = len(glob.glob(os.path.join(out_dir, "shard_*.pt")))
    buf = []
    for i, m in enumerate(todo):
        wav, sr = sf.read(os.path.join(work, "audio", m["id"] + ".flac"), dtype="float32")
        item = extract(model, wav, m["text"] if m.get("text_exact") else None)
        item.update(id=m["id"], kind=m["kind"], dur=m["dur"], raw_text=m.get("text"))
        buf.append(item)
        if len(buf) == SHARD or i == len(todo) - 1:
            torch.save(buf, os.path.join(out_dir, "shard_%03d.pt" % shard_no))
            shard_no += 1
            buf = []
            print("  %d/%d  %.2f s/clip" % (i + 1, len(todo), (time.time() - t0) / (i + 1)), flush=True)
    if todo:
        record_speed(work, "features_s_per_clip", round((time.time() - t0) / len(todo), 3), str(model.device).split(":")[0])
        import buzz_pronounce    # which pronunciation rules the training text was made with (voice report)
        iso, stamp = work_lang(work)[1], os.path.join(work, "text_rules.json")
        old = json.load(open(stamp)).get("fingerprint") if os.path.exists(stamp) else None
        buzz_pronounce.stamp_training_text(work, iso, mixed=bool(done) and old != buzz_pronounce.fingerprint(iso))
    speakers(work)
    if not limit and len(done) + len(todo) >= len(man):
        open(os.path.join(work, "features.done"), "w").write("%d clips" % len(man))


def speakers(work):
    """Cosine similarity of every clip's x-vector to the centroid of the question readings
    (all read by the host) -> speakers.json. Commentary can include other characters."""
    items = []
    for f in sorted(glob.glob(os.path.join(work, "features", "shard_*.pt"))):
        items += [(it["id"], it["kind"], it["xvec"]) for it in torch.load(f)]
    X = torch.stack([F / F.norm() for _, _, F in items])
    q = torch.tensor([k == "question" for _, k, _ in items])
    c = X[q].mean(0)
    c = c / c.norm()
    sims = (X @ c).tolist()
    qs = sorted(s for s, isq in zip(sims, q.tolist()) if isq)
    floor = qs[int(0.01 * len(qs))]                     # 1st percentile of the host's own clips
    json.dump({"floor": floor, "sim": {i: round(s, 4) for (i, _, _), s in zip(items, sims)}},
              open(os.path.join(work, "speakers.json"), "w"))
    com = [s for s, isq in zip(sims, q.tolist()) if not isq]
    print("speaker floor %.3f; commentary kept %d of %d" % (floor, sum(s >= floor for s in com), len(com)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True)
    ap.add_argument("--limit", type=int, default=0, help="preview: only this many clips (reused by the full run)")
    ap.add_argument("--retext", action="store_true", help="only redo the training text (after editing a pronunciation list)")
    a = ap.parse_args()
    retext(a.work) if a.retext else main(a.work, a.limit)
