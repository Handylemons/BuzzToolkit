"""Spell out numbers for TTS: Czech, Croatian and Greek always, other languages on request
(numbers = words in pronunciation/<LANG>.txt)."""

import re

_UNITS = ("nula", "jedan", "dva", "tri", "četiri", "pet", "šest", "sedam", "osam", "devet")
_TEENS = ("deset", "jedanaest", "dvanaest", "trinaest", "četrnaest", "petnaest", "šesnaest", "sedamnaest", "osamnaest", "devetnaest")
_TENS = ("", "", "dvadeset", "trideset", "četrdeset", "pedeset", "šezdeset", "sedamdeset", "osamdeset", "devedeset")
_HUNDREDS = ("", "sto", "dvjesto", "tristo", "četiristo", "petsto", "šesto", "sedamsto", "osamsto", "devetsto")

_DECIMAL_RE = r"(?P<dec_a>\d+)[,.](?P<dec_b>\d{1,2})(?!\d)"
_PERCENT_RE = r"(?P<pct>\d+) ?%"
_PLAIN_RE = r"(?<!\d)(?P<num>\d{1,9})(?!\d)"
_PATTERN = re.compile(f"(?:{_DECIMAL_RE})|(?:{_PERCENT_RE})|(?:{_PLAIN_RE})")


def _hr_below_1000(n: int) -> str:
    if n == 0:
        return "nula"
    parts = []
    h = n // 100
    if h:
        parts.append(_HUNDREDS[h])
    r = n % 100
    if r:
        if r < 10:
            parts.append(_UNITS[r])
        elif r < 20:
            parts.append(_TEENS[r - 10])
        else:
            t = r // 10
            u = r % 10
            parts.append(_TENS[t])
            if u:
                parts.append(_UNITS[u])
    return " ".join(parts)


def _hr(n: int) -> str:
    if n == 0:
        return "nula"

    parts = []

    millions = n // 1_000_000
    if millions:
        parts.append(_hr_below_1000(millions))
        last2 = millions % 100
        if 11 <= last2 <= 14:
            parts.append("milijuna")
        elif millions % 10 == 1:
            parts.append("milijun")
        else:
            parts.append("milijuna")

    remainder = n % 1_000_000
    thousands = remainder // 1000
    if thousands:
        if thousands == 1:
            parts.append("tisuću")
        else:
            words = _hr_below_1000(thousands).split()
            if words[-1] == "jedan":
                words[-1] = "jedna"
            elif words[-1] == "dva":
                words[-1] = "dvije"
            parts.append(" ".join(words))
            last2 = thousands % 100
            if 11 <= last2 <= 14:
                parts.append("tisuća")
            else:
                last = thousands % 10
                if last == 1:
                    parts.append("tisuća")
                elif last in (2, 3, 4):
                    parts.append("tisuće")
                else:
                    parts.append("tisuća")

    remainder %= 1000
    if remainder:
        parts.append(_hr_below_1000(remainder))

    return " ".join(parts)


# Greek: neuter by default (years, counts: "δύο χιλιάδες είκοσι τέσσερα"); feminine before χιλιάδες.
_EL_UNITS = ("μηδέν", "ένα", "δύο", "τρία", "τέσσερα", "πέντε", "έξι", "επτά", "οκτώ", "εννέα")
_EL_TEENS = ("δέκα", "έντεκα", "δώδεκα", "δεκατρία", "δεκατέσσερα", "δεκαπέντε", "δεκαέξι", "δεκαεπτά",
             "δεκαοκτώ", "δεκαεννέα")
_EL_TENS = ("", "", "είκοσι", "τριάντα", "σαράντα", "πενήντα", "εξήντα", "εβδομήντα", "ογδόντα", "ενενήντα")
_EL_HUNDREDS = ("", "εκατό", "διακόσια", "τριακόσια", "τετρακόσια", "πεντακόσια", "εξακόσια", "επτακόσια",
                "οκτακόσια", "εννιακόσια")
_EL_FEM = {"ένα": "μία", "τρία": "τρεις", "τέσσερα": "τέσσερις", "δεκατρία": "δεκατρείς",
           "δεκατέσσερα": "δεκατέσσερις"}


def _el_below_1000(n: int, fem: bool = False) -> str:
    h, r = divmod(n, 100)
    words = []
    if h:
        w = "εκατόν" if h == 1 and r else _EL_HUNDREDS[h]
        words.append(w[:-1] + "ες" if fem and h > 1 else w)
    if r:
        if r < 10:
            words.append(_EL_UNITS[r])
        elif r < 20:
            words.append(_EL_TEENS[r - 10])
        else:
            words.append(_EL_TENS[r // 10])
            if r % 10:
                words.append(_EL_UNITS[r % 10])
        if fem:
            words[-1] = _EL_FEM.get(words[-1], words[-1])
    return " ".join(words)


def _el(n: int) -> str:
    if n == 0:
        return _EL_UNITS[0]
    parts = []
    m, rest = divmod(n, 1_000_000)
    if m:
        parts.append("ένα εκατομμύριο" if m == 1 else _el_below_1000(m) + " εκατομμύρια")
    t, rest = divmod(rest, 1000)
    if t:
        parts.append("χίλια" if t == 1 else _el_below_1000(t, fem=True) + " χιλιάδες")
    if rest:
        parts.append(_el_below_1000(rest))
    return " ".join(parts)


# spoken words for "," and "%" when a pronunciation file turns numbers on for another language
_OTHER = {"en": (" point ", " percent"), "es": (" coma ", " por ciento"), "pt": (" vírgula ", " por cento"),
          "de": (" Komma ", " Prozent"), "fr": (" virgule ", " pour cent"), "it": (" virgola ", " per cento"),
          "nl": (" komma ", " procent"), "ru": (" запятая ", " процентов"), "pl": (" przecinek ", " procent")}


def _strip_thousands(text: str, iso: str) -> str:
    """1.000.000 (or 1,000,000 in English) -> 1000000, so groups are not read as separate numbers."""
    sep = "," if iso == "en" else r"[.   ]"
    return re.sub(r"(?<![\d.,])\d{1,3}(?:%s\d{3})+(?![\d]|[.,]\d)" % sep,
                  lambda m: re.sub(r"\D", "", m.group(0)), text)


def spell_numbers(text: str, iso: str) -> str:
    """Digits -> words. Czech, Croatian and Greek always; other languages when their pronunciation
    file says numbers = words (buzz_pronounce decides whether to call this)."""
    if iso == "el":
        text = _strip_thousands(text, iso)
        word, decimal_sep, percent_suffix = _el, " κόμμα ", " τοις εκατό"
    elif iso not in ("cs", "hr"):
        try:
            from num2words import num2words
            num2words(1, lang=iso)
        except (ImportError, NotImplementedError):
            return text
        text = _strip_thousands(text, iso)
        decimal_sep, percent_suffix = _OTHER.get(iso, (" , ", " %"))

        def word(n: int) -> str:
            return num2words(n, lang=iso)
    elif iso == "cs":
        from num2words import num2words

        def word(n: int) -> str:
            return num2words(n, lang="cs")

        decimal_sep = " celá "
        percent_suffix = " procent"
    else:
        def word(n: int) -> str:
            return _hr(n)

        decimal_sep = " zarez "
        percent_suffix = " posto"

    def repl(m: re.Match) -> str:
        after = m.string[m.end():m.end() + 1]
        if iso not in ("cs", "hr") and after.isalpha():
            return m.group(0)                  # ordinal like 19ος / 1st: spelling "19" alone gives "δεκαεννέαος"
        if m.group("dec_a") is not None:
            b = m.group("dec_b")               # 3,05 -> "three point zero five", not "point five"
            frac = (word(0) + " " if b.startswith("0") and len(b) > 1 else "") + word(int(b))
            return word(int(m.group("dec_a"))) + decimal_sep + frac
        if m.group("pct") is not None:
            return word(int(m.group("pct"))) + percent_suffix
        return word(int(m.group("num")))

    return _PATTERN.sub(repl, text)


if __name__ == "__main__":
    print(spell_numbers("1989", "hr"))
    print(spell_numbers("2008", "hr"))
    print(spell_numbers("366 dana", "hr"))
    print(spell_numbers("22000", "hr"))
    print(spell_numbers("21000", "hr"))
    print(spell_numbers("3,5", "hr"))
    print(spell_numbers("50 %", "hr"))
    print(spell_numbers("1000000", "hr"))
    print(spell_numbers("50", "cs"))
    print(spell_numbers("2008", "cs"))
    print(spell_numbers("3,5", "cs"))
    print(spell_numbers("10%", "cs"))
