"""Voice report: how much a trained host voice has learned, and where it is thin.

    python -m voice_trainer.report --voice GRC      (a pack language code, a voice_models folder name or a path)

Writes VOICE_REPORT.txt next to the voice (voice_models/<name>/) and prints it. It reads only text files
from the training folder (no audio, no model), so it takes seconds; Buzz Pack Studio runs it too.

What it shows:
  training     clips and hours of the real host it learned from, and steps trained vs the presets
  scores       how alike the voice is to the real host, and how many words speech recognition mishears
  letters      how many training lines contain each accented letter used in your packs (thin = few examples)
  words        words in your Studio packs that the host never said in any training line: listen to these first
  numbers      whether numbers are spelled out, and whether the training text is up to date with your
               pronunciation list (if not: run.py ... --retext)
"""
import argparse
import glob
import json
import os
import re
import sys
import time
import unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import buzz_pronounce  # noqa: E402

PRESETS = {"standard": (1500, 500), "best": (4000, 1000)}      # same as run.py (s3gen, t3)
THIN = 20                                                      # fewer training lines than this = thin
WORD = re.compile(r"[^\W\d_]+")
SKIP_KEYS = {"images", "image", "subject_key", "key_tag", "category", "content_suffix", "speech_source",
             "voice", "pack_number", "uppercase", "language", "audio", "author"}


def nfc(s):
    return unicodedata.normalize("NFC", s)


def marked(c):
    return len(unicodedata.normalize("NFD", c)) > 1           # a letter with an accent or other mark


def find_voice(v):
    if os.path.isfile(os.path.join(v, "info.json")):
        return v
    d = os.path.join(HERE, "voice_models", v)
    if os.path.isfile(os.path.join(d, "info.json")):
        return d
    for p in sorted(glob.glob(os.path.join(HERE, "voice_models", "*", "info.json"))):
        if json.load(open(p, encoding="utf-8")).get("lang", "").upper() == v.upper() \
                and os.path.exists(os.path.join(os.path.dirname(p), "s3gen_flow.pt")):
            return os.path.dirname(p)
    raise SystemExit("No trained voice %r. Give a pack language code (GRC), a voice_models folder name or a path." % v)


def training_lines(work):
    """(all clips, clips the trainer keeps, clips with exact text) - same filters as data.load_items."""
    man = [json.loads(l) for l in open(os.path.join(work, "manifest.jsonl"), encoding="utf-8")]
    man = [m for m in man if m["dur"] <= 20.0]
    kept = man
    sp = os.path.join(work, "speakers.json")
    if os.path.exists(sp):
        s = json.load(open(sp))
        kept = [m for m in man if s["sim"].get(m["id"], 0) >= s["floor"]]
    return man, kept, [m for m in kept if m.get("text_exact") and m.get("text")]


def collect(x, out, key=None):
    if key in SKIP_KEYS:
        return
    if isinstance(x, str):
        if WORD.search(x) and not re.search(r"[\\/]|\.\w{2,4}$", x):
            out.append(nfc(x))
    elif isinstance(x, dict):
        for k, v in x.items():
            collect(v, out, k)
    elif isinstance(x, list):
        for v in x:
            collect(v, out)


def pack_lines(lang):
    """Every text line of the Studio projects in this language -> (lines, project count)."""
    lines, n = [], 0
    for p in glob.glob(os.path.join(HERE, "content", "projects", "*", "pack.json")):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if d.get("language", "GBR") == lang:
            collect(d, lines)
            n += 1
    return lines, n


def steps_of(info, work, key, done):
    if info.get(key):
        return info[key]
    p = os.path.join(work, "models", *done) if work else None
    return int(open(p).read().split()[0]) if p and os.path.exists(p) else None


def score(work, label):
    p = os.path.join(work, "eval", label, "result.json")
    return json.load(open(p)) if os.path.exists(p) else None


def build(voice):
    info = json.load(open(os.path.join(voice, "info.json"), encoding="utf-8"))
    lang = info.get("lang", "GBR")
    work = info.get("work")
    if work and not os.path.isabs(work):
        work = os.path.join(HERE, work)
    if not (work and os.path.exists(os.path.join(work, "manifest.jsonl"))):
        work = None
    iso = buzz_pronounce.ISO.get(lang, "en")
    rules = buzz_pronounce.rules(iso)
    L, todo = [], []
    add = L.append

    add("VOICE REPORT - %s (%s)   %s" % (os.path.basename(voice), lang, time.strftime("%Y-%m-%d %H:%M")))
    add("=" * 78)
    if not work:
        add("The training folder of this voice is not on this PC (info.json: %s)," % info.get("work"))
        add("so only the parts that do not need it are shown.")

    # ---- training -------------------------------------------------------------------------
    add("")
    add("TRAINING")
    tl = []
    if work:
        man, kept, texted = training_lines(work)
        hours = sum(m["dur"] for m in kept) / 3600
        add("  Real host clips learned from   %6d  (%.1f h of speech; %d other clips filtered out)"
            % (len(kept), hours, len(man) - len(kept)))
        add("  ...with exact text             %6d  (questions: the only lines that teach pronunciation)" % len(texted))
        tl = [nfc(m["text"]) for m in texted]
    s3 = steps_of(info, work, "s3gen_steps", ("s3gen.done",))
    t3 = steps_of(info, work, "t3_steps", ("t3_lora", "t3.done"))
    want_t3 = {k: (max(1500, v[1]) if lang in ("CZE", "CRO") else v[1]) for k, v in PRESETS.items()}
    fmt = lambda n: "%d steps" % n if n else "not recorded (trained before 0.1.6-beta.2)"
    add("  Voice (s3gen) trained          %s   standard %d, best %d" % (fmt(s3), PRESETS["standard"][0], PRESETS["best"][0]))
    add("  Delivery (t3) trained          %s   standard %d, best %d" % (fmt(t3), want_t3["standard"], want_t3["best"]))
    if t3 and t3 < want_t3["standard"]:
        todo.append("The delivery (t3) had fewer steps than the standard preset (%d < %d): fewer steps means more "
                    "mispronounced words. Run the training again with --retrain-t3." % (t3, want_t3["standard"]))

    # ---- scores ---------------------------------------------------------------------------
    add("")
    add("SCORES  (12 held-out questions the training never saw)")
    res = {k: score(work, k) for k in ("base", "trained", "preview_base", "preview_trained")} if work else {}
    if res.get("trained"):
        b, t = res.get("base"), res["trained"]
        pct = 100 * t["speaker_sim"] / t["real_ceiling"]
        add("  Sounds like the host           %5.1f%%  of how alike two real host clips are%s"
            % (pct, "" if not b else " (untrained %.1f%%)" % (100 * b["speaker_sim"] / b["real_ceiling"])))
        add("  Words misheard                 %5.1f%%  by speech recognition%s"
            % (100 * t["wer"], "" if not b else " (untrained %.1f%%)" % (100 * b["wer"])))
        add("  Speech recognition hears words, not stress or accent: a word stressed on the wrong syllable")
        add("  still counts as right. Use the LETTERS and WORDS lists below and your ears for that.")
        if b and t["wer"] > b["wer"] + 0.02:
            todo.append("Training made more words misheard than the untrained model (%.0f%% vs %.0f%%). Listen to "
                        "<training folder>\\eval\\trained, then try --retrain-t3 with more --t3-steps."
                        % (100 * t["wer"], 100 * b["wer"]))
    else:
        add("  No scores yet (they are made at the end of a full training run).")

    # ---- letters --------------------------------------------------------------------------
    plines, nproj = pack_lines(lang)
    add("")
    add("LETTERS WITH ACCENTS OR MARKS  (training lines containing each; thin = under %d)" % THIN)
    lc = Counter(c for t in tl for c in set(t.lower()) if c.isalpha())
    pc = Counter(c for t in plines for c in set(t.lower()) if c.isalpha())
    letters = sorted({c for c in list(lc) + list(pc) if marked(c)}, key=lambda c: (lc[c], c))
    if not letters:
        add("  (none in the training text or your packs)")
    examples = {}
    for t in tl:
        for w in WORD.findall(t.lower()):
            for c in set(w):
                if marked(c) and len(examples.setdefault(c, [])) < 3 and w not in examples[c]:
                    examples[c].append(w)
    thin_used = []
    for c in letters:
        state = "NEVER HEARD" if not lc[c] else ("thin" if lc[c] < THIN else "")
        add("  %s  %5d training lines   %4d of your pack lines   %-11s %s"
            % (c, lc[c], pc[c], state, ", ".join(examples.get(c, []))))
        if state and pc[c]:
            thin_used.append(c)
    if thin_used and tl:
        todo.append("Your packs use letters the host rarely or never said in training: %s. Listen to words with them "
                    "(voice_trainer.say --lang %s \"word\"); fix wrong ones in pronunciation\\%s.txt."
                    % (" ".join(thin_used), lang, lang))

    # ---- words ----------------------------------------------------------------------------
    add("")
    add("WORDS IN YOUR PACKS THE HOST NEVER SAID  (%d Studio project%s in %s)" % (nproj, "" if nproj == 1 else "s", lang))
    if not nproj:
        add("  No Studio projects in this language yet.")
    elif not tl:
        add("  (needs the training folder)")
    else:
        tw = Counter(w for t in tl for w in WORD.findall(t.casefold()))
        pw = Counter(w for t in plines for w in WORD.findall(t.casefold()))
        never = [(w, n) for w, n in pw.most_common() if not tw[w] and w not in rules.words]
        add("  %d of %d different words. The voice has to guess these from spelling alone; the most used first,"
            % (len(never), len(pw)))
        add("  * = has an accented letter. Already in your pronunciation list: not shown.")
        row = []
        for w, n in never[:60]:
            row.append(("%s%s (%d)" % ("*" if any(marked(c) for c in w) else "", w, n)))
        for i in range(0, len(row), 4):
            add("  " + "".join("%-19s" % x for x in row[i:i + 4]))
        if len(never) > 60:
            add("  ... and %d more" % (len(never) - 60))
        if never:
            todo.append("Listen to the most used words the host never said (list above) with voice_trainer.say; "
                        "fix wrong ones in pronunciation\\%s.txt. No retraining is needed for that." % lang)

    # ---- numbers and pronunciation list ---------------------------------------------------
    add("")
    add("NUMBERS AND YOUR PRONUNCIATION LIST")
    path = buzz_pronounce.path_for(lang)
    add("  List file                      %s" % (path if os.path.exists(path) else "none yet (%s)" % path))
    add("  Entries                        %d words/phrases, %d letter rules" % (len(rules.words), len(rules.letters)))
    for pr in rules.problems:
        add("  PROBLEM: " + pr)
        todo.append("Fix the line the pronunciation list could not read: " + pr)
    num_on = rules.numbers_on(iso)
    add("  Numbers                        %s" % ("spelled out as words before reading" if num_on else "read as digits"))
    digits_train = sum(bool(re.search(r"\d", t)) for t in tl)
    digits_pack = sum(bool(re.search(r"\d", t)) for t in plines)
    add("  Lines with numbers             %d in training, %d in your packs" % (digits_train, digits_pack))
    if digits_pack and not num_on:
        todo.append("Your packs contain numbers, which this language reads as digits. If one sounds wrong (years "
                    "often do), add 'numbers = words' or a [words] line for it to pronunciation\\%s.txt." % lang)
    if work:
        stamp = os.path.join(work, "text_rules.json")
        made = json.load(open(stamp)).get("fingerprint") if os.path.exists(stamp) else None
        now = buzz_pronounce.fingerprint(iso)
        if made is None and not rules.files and num_on == (iso in ("cs", "hr")):
            made = now           # not recorded, but older versions used exactly these rules (no list,
                                 # numbers spelled only for Czech/Croatian): the text is the same
        state = ("up to date" if made == now else "made with older rules" if made and made != "mixed"
                 else "partly older rules" if made == "mixed" else "made before this was recorded")
        add("  Training text                  %s" % state)
        lora = os.path.join(work, "models", "t3_lora")
        t3_time = max([os.path.getmtime(p) for p in glob.glob(os.path.join(lora, "adapter_model.*"))] or [0])
        if made != now and (digits_train or rules.count()):
            todo.append("The training text does not match your current pronunciation list or number spelling. Run "
                        "the training command again with --retext (redoes the text in minutes, then retrains t3).")
        elif os.path.exists(stamp) and t3_time and os.path.getmtime(stamp) > t3_time:
            todo.append("The training text was redone after the delivery (t3) was trained: run again with --retrain-t3.")

    # ---- what to do -----------------------------------------------------------------------
    add("")
    add("WHERE TO IMPROVE")
    if not todo:
        add("  Nothing stands out. If a word still sounds wrong, test it with voice_trainer.say and add it to")
        add("  pronunciation\\%s.txt." % lang)
    for i, t in enumerate(todo, 1):
        words, line = t.split(), "  %d." % i
        for w in words:
            if len(line) + len(w) > 76:
                add(line)
                line = "    "
            line += " " + w
        add(line)
    add("")
    add("How to use the pronunciation list and the say command: PRONUNCIATION.md in the toolkit folder.")
    return "\n".join(L) + "\n"


def main(voice):
    d = find_voice(voice)
    text = build(d)
    out = os.path.join(d, "VOICE_REPORT.txt")
    open(out, "w", encoding="utf-8").write(text)
    return out, text


if __name__ == "__main__":
    for f in (sys.stdout, sys.stderr):
        f.reconfigure(errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", required=True, help="pack language code (GRC), voice_models folder name, or path")
    a = ap.parse_args()
    path, text = main(a.voice)
    print(text)
    print("written to", path)
