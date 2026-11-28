"""Pronunciation lists: per-language text files that change what the host voice is given to read.

    pronunciation/<LANG>.txt     (LANG = the pack language code the Studio shows: GRC, ESP, CRO ...)

    # notes start with #
    numbers = words              # words | digits  (spell numbers out before reading them)
    [words]
    2024 = δύο χιλιάδες είκοσι τέσσερα
    Mallorca = Majorka
    [letters]
    ë = e

[words] replace whole words or phrases (any capitalisation; a capital first letter is kept).
[letters] replace a letter or letter group anywhere inside words. Lines before any section count as
[words]. The file is read again whenever it changes, so edits apply to the next line generated.
Order: words -> numbers -> letters -> Czech/Croatian respelling. See PRONUNCIATION.md.
"""
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(ROOT, "pronunciation")
NUMBERS_DEFAULT_ON = ("cs", "hr", "el")      # languages whose digits were mis-read before these files


# pack language code -> speech language; same pairs as build_pack.LANGUAGES "whisper" (build_pack
# itself needs pycryptodome, which the voice environment does not have). INE = the disc's English.
ISO = {"GBR": "en", "INE": "en", "ESP": "es", "PRT": "pt", "DEU": "de", "FRA": "fr", "ITA": "it",
       "NLD": "nl", "RUS": "ru", "POL": "pl", "CZE": "cs", "CRO": "hr", "GRC": "el"}


def codes_for(iso):
    """Pack language codes that use this speech language (GBR and INE are both English)."""
    return sorted(c for c, v in ISO.items() if v == iso)


def path_for(code):
    return os.path.join(FOLDER, code.upper() + ".txt")


class Rules:
    def __init__(self):
        self.words, self.letters, self.numbers, self.problems, self.files = {}, {}, None, [], []

    def apply_words(self, text):
        if not self.words:
            return text
        keys = sorted(self.words, key=len, reverse=True)       # longest phrase first
        pat = re.compile(r"(?<!\w)(" + "|".join(re.escape(k) for k in keys) + r")(?!\w)", re.I)

        def repl(m):
            new = self.words.get(m.group(0).casefold(), m.group(0))
            if m.group(0)[:1].isupper() and new[:1].islower():
                new = new[:1].upper() + new[1:]
            return new
        return pat.sub(repl, text)

    def apply_letters(self, text):
        for k in sorted(self.letters, key=len, reverse=True):
            v = self.letters[k]
            text = text.replace(k, v)
            if k.upper() != k:
                text = text.replace(k.upper(), v[:1].upper() + v[1:])
        return text

    def numbers_on(self, iso):
        return self.numbers if self.numbers is not None else iso in NUMBERS_DEFAULT_ON

    def count(self):
        return len(self.words) + len(self.letters)


def parse(path, rules):
    section = "words"
    for n, raw in enumerate(open(path, encoding="utf-8-sig"), 1):
        line = unicodedata.normalize("NFC", raw.split("#", 1)[0].strip())
        if not line:
            continue
        low = line.lower()
        if low in ("[words]", "[letters]"):
            section = low[1:-1]
            continue
        if "=" not in line:
            rules.problems.append("%s line %d: no '=' in %r" % (os.path.basename(path), n, line))
            continue
        k, v = (s.strip() for s in line.split("=", 1))
        if k.lower() == "numbers":
            if v.lower() not in ("words", "digits"):
                rules.problems.append("%s line %d: numbers must be words or digits" % (os.path.basename(path), n))
            else:
                rules.numbers = v.lower() == "words"
            continue
        if not k or not v:
            rules.problems.append("%s line %d: empty side in %r" % (os.path.basename(path), n, line))
            continue
        if section == "words":
            rules.words[k.casefold()] = v
        else:
            rules.letters[k] = v


_CACHE = {}


def rules(iso):
    """Merged rules of every language file for this speech language, re-read when a file changes."""
    paths = [path_for(c) for c in codes_for(iso or "en")]
    paths = [p for p in paths if os.path.isfile(p)]
    stamp = tuple((p, os.path.getmtime(p)) for p in paths)
    hit = _CACHE.get(iso)
    if hit and hit[0] == stamp:
        return hit[1]
    r = Rules()
    for p in paths:
        parse(p, r)
        r.files.append(p)
    _CACHE[iso] = (stamp, r)
    return r


# Bump when number spelling or text preparation changes in a way that alters training text
# (2 = Greek numbers, 0.1.6-beta.3). Part of the fingerprint, so old training text shows as stale.
TEXT_VERSION = 2


def fingerprint(iso):
    """What the training text of this language was prepared with: compared by the voice report."""
    import hashlib
    r = rules(iso)
    h = hashlib.sha1(("v%d|numbers=%s" % (TEXT_VERSION, r.numbers_on(iso))).encode())
    for p in r.files:
        h.update(open(p, "rb").read())
    return h.hexdigest()[:12]


def stamp_training_text(work, iso, mixed=False):
    """features.py: record the fingerprint the training text was made with (mixed = part old, part new)."""
    import json
    json.dump({"fingerprint": "mixed" if mixed else fingerprint(iso), "files": [os.path.basename(p) for p in rules(iso).files]},
              open(os.path.join(work, "text_rules.json"), "w"))

def cache_suffix(text, iso):
    """Extra part of a voiced line's cache key (buzz_voice), so editing the pronunciation list re-voices
    exactly the lines it changes. Empty when the line is voiced as older versions did (no list rule
    touches it; numbers as before), so existing caches stay valid. Pure Python: runs in the Studio's
    environment, which has no num2words (digits are keyed by the number setting instead)."""
    r = rules(iso or "en")
    base = unicodedata.normalize("NFC", text)
    t = r.apply_letters(r.apply_words(base))
    parts = [t] if t != base else []
    if re.search(r"\d", base):
        on = r.numbers_on(iso)
        if on != (iso in ("cs", "hr")):          # before: only Czech/Croatian spelled numbers out
            parts.append("numbers=%s,v%d" % (on, TEXT_VERSION))
        if on and r.letters:                     # letter rules also reach the spelled-out numbers
            parts.append(repr(sorted(r.letters.items())))
    return "|".join(parts)
