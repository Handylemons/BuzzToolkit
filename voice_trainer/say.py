"""Hear how the trained host voice says a word or line, and (optionally) the real host saying it.

    tools\\clone_venv\\Scripts\\python.exe -m voice_trainer.say --lang GRC "2024" ["another line" ...]
        --takes 3       how many versions of each (take 1 is the one a pack gets first)
        --real          also copy up to 3 clips of the REAL host saying the word, from your training folder
        --file F.txt    one word or line per line (a test list you keep and re-run after every change)
        --show          only print what the voice is given to read (after your pronunciation list); instant

Writes voice_models/<voice>/say/<word>/take1.wav ... and real_1.flac ..., then opens the folder.
Edit pronunciation/<LANG>.txt and run it again: the change applies straight away, no retraining.
"""
import argparse
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import buzz_pronounce  # noqa: E402
import buzz_respell  # noqa: E402
from voice_trainer.report import find_voice  # noqa: E402

OPTS = {"exaggeration": 0.5, "cfg": 0.5, "temperature": 0.8, "seed": 1234}   # = buzz_voice.CLONE_OPTS


def slug(text):
    s = re.sub(r"[^\w]+", "_", text.casefold(), flags=re.U).strip("_")[:40]
    return s or "line"


def real_clips(work, text, n=3):
    """Training clips whose text contains every word of `text` (or the letter, for one letter)."""
    man = os.path.join(work, "manifest.jsonl") if work else ""
    if not os.path.exists(man):
        return []
    want = [w for w in re.findall(r"[^\W_]+", text.casefold())]
    hits = []
    for line in open(man, encoding="utf-8"):
        m = json.loads(line)
        t = (m.get("text") or "").casefold()
        if not m.get("text_exact") or not t:
            continue
        if len(text.strip()) == 1:
            ok = text.strip().casefold() in t
        else:
            words = set(re.findall(r"[^\W_]+", t))
            ok = all(w in words for w in want)
        if ok:
            hits.append(m)
            if len(hits) == n:
                break
    return hits


def main():
    for f in (sys.stdout, sys.stderr):
        f.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("lines", nargs="*")
    ap.add_argument("--lang", required=True, help="pack language code (GRC) or voice_models folder name")
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--real", action="store_true")
    ap.add_argument("--file", default=None)
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    lines = list(a.lines)
    if a.file:
        lines += [l.strip() for l in open(a.file, encoding="utf-8-sig") if l.strip() and not l.startswith("#")]
    if not lines:
        raise SystemExit("Give a word or line to say, or --file with one per line.")
    voice = find_voice(a.lang)
    info = json.load(open(os.path.join(voice, "info.json"), encoding="utf-8"))
    iso = buzz_pronounce.ISO.get(info.get("lang", "GBR"), "en")
    rules = buzz_pronounce.rules(iso)
    for p in rules.problems:
        print("PRONUNCIATION LIST PROBLEM:", p)
    for t in lines:
        print("%-30s -> given to the voice: %s" % (t, buzz_respell.prepare(t, iso)[0]))
    if a.show:
        return
    work = info.get("work")
    if work and not os.path.isabs(work):
        work = os.path.join(HERE, work)
    import soundfile as sf
    import buzz_tts_clone
    from voice_trainer.data import pick_device
    print("loading the voice (a minute on a processor)...", flush=True)
    model = buzz_tts_clone.load(voice, device=pick_device(), lang=None if iso == "en" else iso)
    model.prepare_conditionals(os.path.join(voice, "reference.wav"), exaggeration=OPTS["exaggeration"])
    root = os.path.join(voice, "say")
    for t in lines:
        out = os.path.join(root, slug(t))
        os.makedirs(out, exist_ok=True)
        for k in range(a.takes):
            sf.write(os.path.join(out, "take%d.wav" % (k + 1)), buzz_tts_clone.generate(model, t, OPTS, take=k), model.sr)
        msg = "%s: %d take%s" % (t, a.takes, "" if a.takes == 1 else "s")
        if a.real:
            hits = real_clips(work, t)
            for i, m in enumerate(hits, 1):
                shutil.copy(os.path.join(work, "audio", m["id"] + ".flac"), os.path.join(out, "real_%d.flac" % i))
            open(os.path.join(out, "real.txt"), "w", encoding="utf-8").write(
                "".join("real_%d: %s\n" % (i, m["text"]) for i, m in enumerate(hits, 1)) or "The host never said this in training.\n")
            msg += ", %d real host clip%s" % (len(hits), "" if len(hits) == 1 else "s") if hits else ", the host never said it in training"
        print(msg, "->", out, flush=True)
    if not a.no_open and os.name == "nt":
        os.startfile(root if len(lines) > 1 else os.path.join(root, slug(lines[0])))


if __name__ == "__main__":
    main()
