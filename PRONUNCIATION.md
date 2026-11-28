# Tuning the host voice: pronunciation lists, test words and the voice report

A trained host voice learns from the real host reading the questions on your disc. It says words
well when the host said them (or words like them) often, and has to guess the rest from spelling.
Three tools let you find the words it gets wrong and fix them, mostly without training again.

| Tool | What it's for | Retrain needed? |
|---|---|---|
| **Voice report** | Shows what the voice learned from and where it is thin | No |
| **Pronunciation list** | Changes what the voice is given to read: words, letters, numbers | No (optional `--retext`) |
| **`say`** | Plays a word as the voice says it, next to the real host saying it | No |

Commands below are run from the toolkit folder. On an AMD PC use `tools\clone_venv_amd` instead
of `tools\clone_venv`.

## 1. Read the voice report

In Buzz Pack Studio, press **Voice report** next to a trained voice. It also runs at the end of
every training run. From a command prompt:

    tools\clone_venv\Scripts\python.exe -m voice_trainer.report --voice GRC

It is saved as `voice_models\<voice>\VOICE_REPORT.txt` and contains no audio. The sections:

- **Training:** how many real host clips and hours the voice learned from, and the training steps
  compared with the `standard` and `best` presets. Only question lines (with their exact text)
  teach pronunciation.
- **Scores:** two numbers from 12 questions that training never saw.
  - *Sounds like the host*: 100% is as alike as two real host recordings.
  - *Words misheard*: how many words speech recognition gets wrong.

  Speech recognition hears words, not stress, so an accent on the wrong syllable still counts as
  right. Use your ears and the next two sections for that.
- **Letters with accents or marks:** for each accented letter in the training text or your packs,
  how many training lines contain it. **thin** (under 20) or **NEVER HEARD** means the voice has
  few or no examples of that sound. Example words show where the host did say it.
- **Words in your packs the host never said:** every word in your Studio projects of that
  language that never appears in a training line, most used first. Words marked `*` contain an
  accented letter. Listen to these first.
- **Numbers and your pronunciation list:** whether numbers are spelled out, how many lines contain
  numbers, any problem lines in your list, and whether the training text is up to date with it.
- **Where to improve:** concrete next steps, based on everything above.

## 2. Listen to a word: `say`

    tools\clone_venv\Scripts\python.exe -m voice_trainer.say --lang GRC "Αθήνα" "2024" --real

- Writes `voice_models\<voice>\say\<word>\take1.wav`, `take2.wav`, `take3.wav` and opens the folder.
  Take 1 is the version a pack gets first. If the takes differ a lot, the voice is unsure of the
  word, and a pronunciation-list entry will steady it.
- `--real` also copies up to three clips of the **real host** saying the word, from your own
  training folder, with their text in `real.txt`. For a single letter (`--real "ë"`) it finds lines
  containing that letter. If the host never said the word, it says so.
- `--show` only prints the text the voice is given after your pronunciation list. It is instant,
  so use it to check an edit before listening.
- `--file my_words.txt` reads one word or line per line. Keep a test list of the words that gave you
  trouble and re-run it after every change.

## 3. Fix it: the pronunciation list

In the Studio, press **Pronunciation** next to the voice. The first time, this creates
`pronunciation\<LANG>.txt` (e.g. `GRC.txt`) from the example and opens it in your text editor.
Save it as UTF-8, which Notepad does by default.

```
# notes start with #
numbers = words

[words]
2024 = δύο χιλιάδες είκοσι τέσσερα
Mallorca = Majorka
2008. = dvije tisuće osme

[letters]
ë = e
```

- **`[words]`**: a whole word or phrase = what to read instead. Capitals don't matter, and a
  capital first letter is kept. Use it to:
  - move the accent mark to the syllable you want stressed;
  - spell a foreign name the way it sounds in your language;
  - write a number out exactly, e.g. a Croatian ordinal year like `2008.`.
- **`[letters]`**: a letter or group = a replacement everywhere inside words. Use it only when a
  letter is wrong in every word; a `[words]` line is safer.
- **`numbers = words`** spells digits out before reading (`2024` becomes words), and
  **`numbers = digits`** leaves them as digits.
  - Words are the default for Greek, Czech and Croatian, the languages where digits came out wrong.
  - For other languages, turn it on if numbers sound wrong.
  - A `[words]` line for a specific number always wins.
  - Ordinals are not spelled out. A number joined to letters (Greek `19ος`, `2η`) is left as
    written, and Croatian `2008.` is read as a plain number, so give the ones you use a `[words]`
    line.

Rules apply in this order: words, numbers, letters, then (Czech and Croatian only) the respelling
for the Polish voice. A change applies to the next line generated; restarting isn't needed. After
editing, press **Generate** again on your pack.

Toolkit updates never overwrite your `pronunciation\<LANG>.txt`; only `_EXAMPLE.txt` is shipped.
Back the file up with your projects. It is plain text, so you can share it with other people
voicing the same language.

## 4. Optional: teach it to the training as well

Your list already applies every time a pack is voiced. If you also want the voice **trained** on
the corrected text (for example after turning on `numbers = words`, or after many entries), run
your usual training command again with `--retext`:

    tools\clone_venv\Scripts\python.exe -m voice_trainer.run --disc "..." --work "..." --lang GRC --retext

This redoes the training text with your current list (minutes, not hours). Then it retrains only
the delivery part (t3), which is the part that reads text. The voice itself (s3gen) is kept. The
voice report says when this is worth doing ("Training text: made with older rules").

## Good to know

- The voice report and `say --real` only work on the PC that holds the voice's training folder.
- What the voice is given to read is the same text everywhere: packs, `say`, the preview and
  training. If `say --show` prints it right, a pack gets the same text.
- When a pack is generated, each line is checked by speech recognition against your original text.
  Moving an accent mark doesn't affect that check. A phonetic respelling (`Mallorca = Majorka`) can
  make it try a short line again, up to four times, and the best take is kept.
- **Consistency:** each line is generated with a fixed seed. Training again changes every line,
  including ones that were fine. Keep a `--file` test list so you can check them all in one go.
