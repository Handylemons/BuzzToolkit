# Buzz Toolkit 0.1.6-beta.3

Make your own quiz packs for **Buzz! Quiz World** (PS3, BCES00645) and host your own Buzz! online
server, for playing on RPCS3 or a modded PS3.

Two halves, one app (**Buzz Pack Studio**):

* **Pack generator (offline).** Add questions and pictures, choose the rounds and language, switch the
  host's voice on or off, press **Generate**, get a `.pkg`. Packs install like real DLC and play
  with no network at all.
* **Online server (self-hosted).** Your own replacement for the old Buzz! servers: MyBuzz online
  quizzes, leaderboards and buddies for you and your friends. Publish any pack's questions to it
  as online quizzes.

The toolkit ships **no game files**. Everything it needs from the game (the key packs are encrypted
with, the server's signing value, the round plans, the host's voice) is read from **your own
copy** during setup.

## What you need

* A Windows 10 or 11 PC
* **RPCS3** with Buzz! Quiz World (BCES00645) set up in it. The game's **update 01.02** is
  needed too; the app checks for it and can download it from Sony for you (step 5).
* About 1 GB of free disk space (about 8 GB more for the optional host voice)
* For the host voice (optional): an NVIDIA graphics card is strongly recommended. Without one the
  voice runs on the processor instead: about 35 seconds per spoken line, and training a voice takes
  about 15 hours. AMD Radeon RX 7000/9000 cards can be tried as a beta (see *Training without an
  NVIDIA card*).

## Getting started

You only do this once.

### 1. Install Python 3.11

Download **Python 3.11** from
[python.org/downloads/release/python-3119](https://www.python.org/downloads/release/python-3119/)
(scroll down to *Files* and pick **Windows installer (64-bit)**). Run it and, on the first
screen, tick **Add python.exe to PATH**, then click **Install Now**.

Use 3.11 even if you already have a newer Python: the host voice only works on 3.11. The two can
sit side by side.

### 2. Unzip the toolkit

Unzip `BuzzToolkit-0.1.1.zip` somewhere with space, for example `C:\BuzzToolkit`. Avoid putting it
inside a OneDrive or other synced folder.

### 3. Run Install.bat

Double-click **Install.bat** in the toolkit folder. It:

* sets up the app in its own folder (`tools\venv`), so it doesn't touch anything else on your PC
* downloads **ffmpeg** (a free audio/video tool the app uses)
* asks whether to install the **host voice**. Answer **Y** for the voice (about 6 GB, takes a while)
  or **N** to skip it; you can run Install.bat again later to add it.

If Windows shows "Windows protected your PC", click **More info → Run anyway**.

### 4. Find your game's EBOOT and decrypt it

The app reads the keys it needs from your own copy of the game, from a file called `EBOOT.BIN`.

1. **If your game is an `.iso` file, extract it first.** Install [7-Zip](https://www.7-zip.org/)
   (free), right-click the `.iso` → **7-Zip → Extract to "Buzz Quiz World\"**. You get a normal
   folder. (If your game is already a folder, skip this.)
2. **Open the game folder, then `PS3_GAME`, then `USRDIR`.** `EBOOT.BIN` is in there.
3. **Decrypt it:** in RPCS3 open **Utilities → Decrypt PS3 Binaries**, pick that `EBOOT.BIN` and
   let it finish. A new file, `EBOOT.elf`, appears in the same `USRDIR` folder.
4. **Copy the folder's path:** in the `USRDIR` window, click the address bar at the top (the path
   turns blue) and press **Ctrl+C**. It looks like
   `L:\Games\Buzz Quiz World\PS3_GAME\USRDIR`. You'll paste it in the next step, as it is, with
   no quotes.

### 5. Open the app and finish setup

Double-click **Start Buzz Pack Studio.bat**. The app opens in your web browser at
`http://127.0.0.1:8765`. Keep the black window open while you use the app; closing it stops the
app.

In the app's **Setup** box (left-hand side):

1. **RPCS3 folder:** open the folder that has `rpcs3.exe` in it, click its address bar, press
   **Ctrl+C**, paste it into the box (**Ctrl+V**) and press **Save folder**.
2. **Game update 01.02:** the toolkit is built on this official update. A green **Game update
   01.02 installed** label means you already have it. If not:
   1. Press **Download update from Sony**. The app fetches the official update (22 MB) straight
      from Sony's PS3 update server and checks it. The toolkit never includes Sony's files.
   2. Close RPCS3, then press **Install update into RPCS3**. RPCS3 opens and installs it.
   3. Press **Save folder** again to re-check; the label turns green.

   (Or install it yourself: RPCS3 → **File → Install Packages/Raps/Edats** and pick the file in the
   toolkit's `tools\downloads` folder.)
3. **Your decrypted EBOOT:** paste the `USRDIR` path from step 4 and press **Read game keys**.
   A green **Game keys read from your EBOOT** label confirms it.
4. Optional: **Turn on custom running orders**, so each pack plays its own rounds in the game's
   *Pack Game* menu. It changes one game script and keeps a backup.

You're ready to make packs. From now on, just double-click **Start Buzz Pack Studio.bat**.

## Make a pack

1. **Create** a pack (name on the left).
2. **Pack**: channel, language, "made by", pack number, host voice on/off.
3. **Questions**: drop in files (CSV, text, Moodle XML, Buzz online XML, JSON), pull from
   Open Trivia DB / OpenTriviaQA / The Trivia API, or write your own (picture questions and
   Point Stealer picture answers included). The app checks the game's limits
   (93 characters per question, 30 per answer).
4. **Rounds**: the running order: fixed rounds or random picks, as many as you like, then the
   Final Countdown. The **Question coverage** box underneath is only a check: it shows how many
   of your questions each round can use. You don't set those numbers; the game picks questions
   for each round itself. If a round shows *repeats* or *none*, add more questions of that kind.
5. **Generate**: builds the pack and a `.pkg`. Install it in RPCS3 with
   **File → Install Packages/Raps/Edats** (or press *Copy straight into RPCS3*).

### Pack numbers

Every pack has a number (1 to 999), and **no two packs can share one**. The game keeps each pack in
a folder named after its number, so installing a pack **replaces any other pack with the same
number**, including official DLC. That happens whether you use *Copy straight into RPCS3* or
RPCS3's *File → Install Packages*.

The app protects you from this:

* A new pack gets a free number automatically, skipping numbers already installed in RPCS3 or used
  by your other packs. **Set your RPCS3 folder first**, so it can see what's installed.
* You can change the number in step 1. Numbers that are already taken are refused, and the app
  suggests a free one.
* **Generate** and **Copy straight into RPCS3** refuse to go ahead if a *different* pack with that
  number is installed. Rebuilding and reinstalling the *same* pack is fine; the app recognises it.

If you install a PKG by hand, check its number first. The file name ends in it, for example
`PubQuiz_GBR_PACK0096.pkg` is pack 96.

Example question files are in `examples/`. A `.buzz.txt` file is the easiest way to share a pack
as plain text (see `examples/pub_quiz.buzz.txt`).

### Installing on a real PS3 (untested)

Packs are confirmed on RPCS3 only. They are built the same way as community-made DLC for modified
consoles, so they should install on a PS3 running **HEN** or **custom firmware (CFW)**. They
**cannot** install on an unmodified PS3: it only accepts packages signed by Sony.

You need the disc the pack was made for. Discs that share a download folder can share packs:

| Disc | Pack languages | Download folder on the PS3 |
|---|---|---|
| BCES00644 | GBR, FRA, DEU, ITA, NLD | `/dev_hdd0/game/BCES00098` |
| BCES00645 | GBR, ESP, PRT | `/dev_hdd0/game/BCES00098` |
| BCES00647 | RUS, POL, GRC, CRO, CZE | `/dev_hdd0/game/BCES00195` |

1. **Make the pack in the language your game is showing.** The game only lists a pack that has a
   file for the language it is running in. (In RPCS3, BCES00647 always runs in Russian; how it
   chooses its language on a console has not been confirmed. If a Polish, Greek, Croatian or Czech
   pack doesn't appear, note which language the game's menus are in.)
2. **Check the pack number** isn't one of your official packs (see Pack numbers above). The app
   can only see what is installed in RPCS3, not on your console.
3. Copy the `.pkg` from the pack's `output` folder to the **root of a FAT32 USB stick**.
4. On HEN, **enable HEN first** (every time the console starts). Then install it from the XMB
   under **Game → Package Manager → Install Package Files** (on CFW: **Game → Install Package
   Files**).
5. Start the game and open the pack list.

The game patches in this toolkit (60 FPS, online) are for RPCS3 only. Packs don't need them.

#### Troubleshooting on a console

Nobody has tried this on a real console yet, so this is a list of what *could* go wrong, from
the most likely to the least.

**Where's my pack?** Each pack ends up as one file:
`<download folder>/USRDIR/PACKnnnn/<LANG>PACKnnnn.EDAT`, for example
`/dev_hdd0/game/BCES00195/USRDIR/PACK0097/CZEPACK0097.EDAT`. Checking whether that file exists
(webMAN MOD's file manager, or FTP) tells you which half failed: the install, or the game loading
the pack.

| What you see | Likely cause | What to try |
|---|---|---|
| The `.pkg` isn't offered for install | Unmodified firmware; HEN not enabled since the console started; the USB stick isn't FAT32; the file isn't in the stick's root | Enable HEN, or use a CFW console. Reformat the stick as FAT32 and put the `.pkg` in its root. |
| The install stops with an error | The console's installer rejects the package. Our packages copy the layout of Sony's own Buzz packs but can't carry Sony's signature, so on a console this is the part most likely to fail. | Skip the package and copy the `.EDAT` by FTP (see below). |
| It installs, but the pack isn't in the game's list | The language doesn't match: the pack has a file for one language and the game runs in another | Make the pack in the language the game's menus are in (step 1). |
| | Wrong disc: the pack went into the other download folder (`BCES00098` holds packs for 644/645, `BCES00195` for 647) | Check the table above, then rebuild the pack in a language from your disc. |
| | The `.EDAT` was renamed, or copied into the wrong `PACKnnnn` folder | Use the exact file name and folder from the `output` folder. Its encryption is tied to the name. |
| | The console rejects the pack file itself. Toolkit packs use the "free" licence type, which needs no licence file. Their signatures are placeholders, as with other community-made packs. RPCS3 accepts them; a console might not. | Report it (see below). Nothing on the console side fixes this. |
| An official pack disappeared, or shows our questions | Same pack number as an official pack: installing replaced it | Give the pack another number and reinstall the official pack. |
| The pack plays, but the host is silent | Built without a voice for that language (Generate says *built without audio*). Not a console problem. | Make a voice for that language (see Host voice) and generate again. |

**Copying the `.EDAT` by FTP instead of installing the `.pkg`:** with webMAN MOD or multiMAN
running, connect an FTP client to the console and copy the `.EDAT` from the pack's `output`
folder into `<download folder>/USRDIR/PACKnnnn/`. Create the `PACKnnnn` folder if needed, and
don't rename the file. The download folder itself must already exist with its `PARAM.SFO`. It
does if you have ever installed an official pack, or this pack's `.pkg`. Otherwise the game
can't find any packs there.

Please report what you see: console model, firmware with HEN or CFW name and version, disc ID, the
game's language, the step that failed, and any error code shown (for example `8002xxxx`).

## Rounds and running orders

Every pack can have its own running order for the game's **Pack Game** menu: any of the game's
rounds, in any order, with optional random picks, ending with the Final Countdown. It needs the
one-time **Turn on custom running orders** step in the app's Setup box.

## Host voice

With the voice switched on, the host reads every question. Voices are made from your own game,
once per language; after that, voicing a pack takes minutes. Both commands below are typed in a
Command Prompt opened in the toolkit folder (type `cmd` in the folder's address bar and press Enter).

* **Quick (a few minutes, any language on your disc):** clones the host from a short sample.
  `tools\venv\Scripts\python make_host_reference.py <disc>/PS3_GAME/USRDIR/PACK0100/ESPPACK0100.PAK --out voice_models/buzz_host_ESP/reference.wav --lang ESP`
* **Trained (about 1 hour, runs unattended):** learns the host's voice and delivery from every
  line on your disc. Much closer to the real host.
  `tools\clone_venv\Scripts\python -m voice_trainer.run --disc "<extracted game folder>" --work <scratch folder> --name buzz_host`
  Add `--preview` first to hear samples and get a time estimate for your PC (see below).
  Add `--preset best` for a longer run (about 1 h 40 min); in our tests it sounded no better than
  the default. For another language, add `--lang` with the disc's code and name the voice after
  it, e.g. `--lang CZE --name buzz_host_CZE` (codes: ESP, PRT, FRA, DEU, ITA, NLD, POL, RUS, GRC,
  CZE, CRO). Use a separate scratch folder per language.

**Languages.** Every pack language on the three discs can be voiced: English, Spanish,
Portuguese, French, German, Italian, Dutch, Polish, Russian and Greek directly, plus Czech and
Croatian (below). Each language needs its own voice, made from that language's host on your disc.
A language with no voice on your PC builds without audio, and Generate says so.

**Czech and Croatian** are not among the voice engine's own languages. The toolkit speaks them
through its Polish voice, after respelling the text the way a Polish reader would pronounce it
and writing numbers out as Czech or Croatian words. With only the quick sample this sounds
foreign, so **train these two voices**. Training uses 1,500 delivery steps for them
automatically, so it takes about 2 hours rather than 1.

Times measured on an RTX 3060 (12 GB). Faster cards are quicker. Without an NVIDIA card, see below.

**After training**, check and fix individual words with the voice report, `say` and the
pronunciation list: see [Improving how the voice says words](#improving-how-the-voice-says-words).

### Try it first: `--preview`
Add `--preview` to the training command before the real run. It prepares about 500 disc lines,
trains briefly and writes `<scratch folder>\preview\samples\`: five questions the trainer never
saw, each as the **real host**, the **untrained** voice and the voice **after the preview**, plus
`REPORT.txt` with similarity and misheard-word scores and **the time a full run will take on your
PC**, from speeds measured there (a rough guide). On an RTX 3060 the preview takes about 6 minutes;
on a processor just under an hour.
Then run the same command without `--preview`: the lines it prepared are reused.

**Stopping and carrying on.** Training saves every 15 minutes. Close the window or press Ctrl+C
whenever you like; running the same command again carries on from the last save. Progress lines
show the time left. Voices trained with 0.1.5 or 0.1.6-beta.1 are recognised and skipped. If one of
those runs was stopped part-way, add `--retrain-s3gen` (voice) or `--retrain-t3` (delivery) to
train that stage again.

### Training without an NVIDIA card (beta)
* **Any PC:** with no working GPU the trainer uses the processor. It works but is slow. Measured
  on a desktop processor, for about 5,800 disc lines: `--preset standard` about 15 hours,
  `--preset best` about 29 hours. Use `standard`, and run `--preview` first for your PC's own
  estimate. `--device cpu` or `--device cuda` forces a choice.
* **Processors with bfloat16 maths** (Ryzen 7000/9000 and some Intel Xeons; beta): add
  `--precision bf16` to a second preview and compare its speed and samples with the first.
  `tools\clone_venv\Scripts\python -m voice_trainer.gpu_check --cpu` times both in a few minutes.
* **AMD Radeon RX 7000/9000 (experimental, untested):** AMD's own PyTorch for Windows lists the
  RX 9070/9060 XT, RX 7900 XTX and RX 7700/7800 family. AMD does not officially support training on
  Windows, so the setup ends with a check of every kind of GPU work the trainer does. You need
  **Python 3.12** (python.org, with the *py launcher*) and AMD driver **Adrenalin 26.2.2 or newer**.
  In the toolkit folder run `powershell -ExecutionPolicy Bypass -File tools\setup_amd.ps1`
  (downloads several GB). It creates `tools\clone_venv_amd` and prints PASS or FAIL. On PASS, use
  `tools\clone_venv_amd\Scripts\python -m voice_trainer.run ... --preview`, then the full run. If it
  says PASS only without MIOpen, add `--no-miopen` to every training command. On FAIL, use the
  processor route above. RX 6000 and older Radeon cards: processor only.

### How accurate is it?

Every generated line is checked with speech recognition, which compares what it hears against the
question text. A line with too many wrong words is made again, up to four times, and the best take
is kept. Czech and Croatian lines often use all four takes, so voicing those packs takes longer.

Our measurements, on disc questions the voices never trained on (12 per language, 24 for English). *Similarity* is how close the
voice sounds to the real host (1.0 = identical). *Misheard* is the share of words the recogniser
got wrong, which is a rough measure of pronunciation. Even the real host isn't at 0%.

| Language | Similarity, trained (real host) | Misheard, quick sample | Misheard, trained | Misheard, real host |
|---|---|---|---|---|
| English | 0.964 (not measured) | 13.9% | 13.5% | not measured |
| Czech | 0.982 (0.983) | 55.4% | 27.3% | 15.5% |
| Croatian | 0.980 (0.987) | 46.8% | 19.6% | 20.5% |

A trained Croatian voice is about as clear as the real host. A trained Czech voice sounds very like
the host, but a native speaker will still notice some words. Other languages use the engine's own
pronunciation and haven't been measured yet.

### Improving how the voice says words

A trained voice learned from the real host reading the questions on your disc. Words the host said
often come out well. Words he never said, and letters with accents he rarely read (`ê`, `ë`, `è`,
Greek stress marks and so on), have to be guessed from spelling, and that is where most mistakes
come from. The toolkit has three tools for finding and fixing them. **None of them needs you to
train again**, and none of them sends anything off your PC.

| Tool | What it does | Where |
|---|---|---|
| **Voice report** | Shows what the voice learned from and where it is weak | Studio button, or a command |
| **`say`** | Plays a word as the voice says it, next to the real host | A command |
| **Pronunciation list** | A text file that changes what the voice reads | Studio button opens it |

The usual routine: read the report, listen to the words it points at, fix the wrong ones in the
list, listen again, then generate your pack.

**Before you start.** The commands below are typed in a Command Prompt opened in the toolkit folder:
click the folder's address bar, type `cmd` and press Enter. On an AMD PC, type `tools\clone_venv_amd`
wherever it says `tools\clone_venv`. Replace `GRC` with your pack language code: `GBR` English, `ESP`
Spanish, `PRT` Portuguese, `FRA` French, `DEU` German, `ITA` Italian, `NLD` Dutch, `POL` Polish,
`RUS` Russian, `GRC` Greek, `CZE` Czech, `CRO` Croatian.

#### Step 1: Read the voice report

In Buzz Pack Studio, the host voice box lists your voices. Press **Voice report** next to a trained
voice and the report opens in your text editor. It is also made at the end of every training run.
From a Command Prompt:

    tools\clone_venv\Scripts\python.exe -m voice_trainer.report --voice GRC

The report is saved as `voice_models\<voice>\VOICE_REPORT.txt`. It is plain text with no audio, so
it is safe to send to someone helping you. A shortened example from an English voice:

```
TRAINING
  Real host clips learned from     9645  (10.8 h of speech; 3664 other clips filtered out)
  ...with exact text               6887  (questions: the only lines that teach pronunciation)

SCORES  (12 held-out questions the training never saw)
  Sounds like the host            99.1%  of how alike two real host clips are (untrained 93.9%)
  Words misheard                  11.0%  by speech recognition (untrained 10.9%)

LETTERS WITH ACCENTS OR MARKS  (training lines containing each; thin = under 20)
  è      1 training lines      0 of your pack lines   thin        oxygène
  ê      1 training lines      0 of your pack lines   thin        fête
  ñ      3 training lines      1 of your pack lines   thin        señors, niña, españa

WORDS IN YOUR PACKS THE HOST NEVER SAID  (3 Studio projects in GBR)
  834 of 2145 different words. ...
  nba (8)            sacramento (7)     ny (7)             cincinnati (6)

WHERE TO IMPROVE
  1. Your packs use letters the host rarely or never said in training: á ó ñ. ...
```

What each part tells you:

* **Training:** how much of the real host the voice learned from, and how many training steps it
  had, compared with the `standard` and `best` presets. Only question lines (the ones with their
  exact text on the disc) teach pronunciation. A few thousand of them is normal.
* **Scores**, measured on 12 questions the training never saw:
  * *Sounds like the host*: 100% means as alike as two real host recordings.
  * *Words misheard*: the share of words speech recognition gets wrong. Even the real host isn't
    at 0% (see [How accurate is it?](#how-accurate-is-it)).

  Speech recognition hears words, not stress. A word stressed on the wrong syllable still counts as
  right, so use your ears and the next two sections for that.
* **Letters with accents or marks:** every accented letter in your training text or your packs,
  with the number of training lines that contain it. **thin** (under 20) or **NEVER HEARD** means
  the voice has few or no examples of that sound, so words with it are the first to check. The
  example words on the right show where the host did say it, if you want to hear the real thing.
* **Words in your packs the host never said:** every word in your Studio projects of that language
  that never appears in a training line, the most used first. Words marked `*` contain an accented
  letter. These are the words the voice is most likely to get wrong. Many will be fine, so listen
  before changing anything.
* **Numbers and your pronunciation list:** whether numbers are read as digits or spelled out, how
  many lines contain numbers, how many entries your list has, and any line in it that could not be
  read (`PROBLEM: GRC.txt line 4: ...`).
* **Where to improve:** your next steps, worked out from everything above.

#### Step 2: Listen to a word with `say`

    tools\clone_venv\Scripts\python.exe -m voice_trainer.say --lang GRC "Αθήνα" "2024" --real

After loading the voice (about a minute), it writes one folder per word, then opens them:

    voice_models\buzz_host_GRC\say\αθήνα\take1.wav, take2.wav, take3.wav
                                         real_1.flac ... and real.txt   (with --real)

* **Take 1 is what a pack gets.** Takes 2 and 3 show how steady the voice is. If they sound very
  different, the voice is unsure of the word, and a list entry (step 3) will steady it.
* **`--real`** also copies up to three clips of the **real host** saying that word, from your own
  training folder, with their text in `real.txt`. For a single letter (`--real "ë"`) it finds lines
  that contain the letter. If the host never said the word, it tells you.
* **`--show`** prints only the text the voice will be given after your pronunciation list. It
  doesn't make audio and is instant, so use it to check an edit.
* **`--file my_words.txt`** reads one word or line per line. Keep the words that gave you trouble in
  a file like this and run it after every change, so a fix for one word doesn't quietly break
  another.
* `--takes 1` makes one take instead of three, and `--no-open` doesn't open the folder.

Put words with spaces or accents in quotes, as above.

#### Step 3: Fix it in the pronunciation list

Press **Pronunciation** next to the voice in the Studio. The first time, this creates
`pronunciation\<LANG>.txt` (for example `pronunciation\GRC.txt`) from the example file and opens it.
Without the Studio, copy `pronunciation\_EXAMPLE.txt` and rename the copy to your language code.

Edit it in Notepad and save it as **UTF-8**, which is Notepad's default. A list looks like this:

```
# Anything after # is a note and is ignored.
numbers = words

[words]
2024 = δύο χιλιάδες είκοσι τέσσερα
Mallorca = Majorka
Francia = Fránsia

[letters]
ë = e
```

There are three kinds of line:

* **`[words]`: a word or phrase, `=`, and what the voice should read instead.** This is the one to
  use most.
  * It matches whole words only (`cat` does not change `category`) and phrases as written.
    Capitals don't matter, and a capital first letter is kept.
  * **Wrong stress:** write the word with the accent mark on the syllable you want stressed.
  * **Foreign names:** spell them the way they sound in your language (`Mallorca = Majorka`).
  * **Numbers:** write one out exactly (`2024 = ...`). This always wins over `numbers =`.
  * **Abbreviations:** `km = kilometres`.
  * For Czech and Croatian, write the replacement in Czech or Croatian spelling. The toolkit's
    Polish respelling is applied after your list.
* **`[letters]`: a letter (or group of letters), `=`, and what to use instead, everywhere inside
  words.** For example `ë = e` makes every `ë` read as a plain `e`. It is strong and changes every
  word that contains the letter, so use it only when a letter is wrong in every word. Try a
  `[words]` line first.
* **`numbers = words`** spells digits out before they are read (`2024` becomes words in your
  language, and decimals and percentages get the right words). **`numbers = digits`** leaves them
  as digits. Words are the default for Greek, Czech and Croatian. For other languages, turn it on if
  years or prices sound wrong.

The rules apply in this order: `[words]` first, then numbers, then `[letters]`. A `[words]` line
therefore sees the text exactly as it appears in the question.

**Check, listen, generate:**
1. Save the file. There is no need to restart anything.
2. Check the text: `tools\clone_venv\Scripts\python.exe -m voice_trainer.say --lang GRC --show "your word"`
3. Listen: the same command without `--show`.
4. In the Studio, press **Generate** on your pack. Only the lines your edit changes are voiced again;
   the rest come from the cache, so this is quick.

**If an edit seems to do nothing:**
* Run `say --show` with the word. If the printed text hasn't changed, the line didn't match: check
  the spelling, and that the line is under `[words]` (not `[letters]`) and contains an `=`.
* Run the voice report and look for `PROBLEM:` lines. `say` prints them too.
* Make sure the file is named with the language code (`GRC.txt`, not `GRC.txt.txt`: switch on
  *File name extensions* in File Explorer's View menu to see the real name) and is in the
  `pronunciation` folder.
* A word containing `#` can't be listed, because `#` starts a note.

**Your list is yours.** Toolkit updates never replace `pronunciation\<LANG>.txt`; only
`_EXAMPLE.txt` is shipped. Back it up with your projects. It is plain text, so you can share it with
other people voicing the same language. They copy it into their own `pronunciation` folder.

#### Step 4 (optional): train on the corrected text

The list already applies every time a pack is voiced, so this step is optional. After many entries,
or after turning `numbers = words` on, you can also train the voice on the corrected text. It then
learns those words, rather than being corrected each time. Run your usual training command, with the
same `--work` folder, and add `--retext`:

    tools\clone_venv\Scripts\python.exe -m voice_trainer.run --disc "<extracted game folder>" --work <same scratch folder> --lang GRC --name buzz_host_GRC --retext

This redoes the training text with your current list (minutes, not hours). Then it retrains only
the delivery part (t3), the part that reads text. The voice itself (s3gen) is kept, so it is much quicker than the first
training. It needs the training folder from the original run.

* With the same `--name`, the new voice replaces the old one, and the old delivery training is kept
  in your scratch folder as `models	3_lora.prev`.
* To keep the old voice and compare the two, give a new `--name` (as in
  [Training a voice further](#training-a-voice-further)). The voice report tells you when this is worth doing: its
*Training text* line says "made with older rules" once your list has changed since training.

#### Fixes for one pack only

To fix a word in **one pack only**, add the fix to that pack's `pack.json` (in
`content\projects\<pack>\`), inside `"voice"`. Close the app before editing it.

```json
"voice": {
  "pronounce": {"Shakespeare": "Šejkspír", "USA": "ú es á"},
  "say": {"KDO NAPSAL HAMLETA?": "Kdo napsal Hamleta?"}
}
```

* `pronounce` swaps single words for a spelling that sounds right, in the **pack's own language**.
  For Czech and Croatian, write it in Czech or Croatian spelling, not Polish; the respelling is
  applied afterwards.
* `say` replaces the spoken text of a whole question. The key must match the question exactly as it
  appears on screen, in capitals.
* Only lines whose text changed are made again on the next Generate. The rest come from the cache.

#### Things the voice reads as written

These apply in every language. Fix them in the question, or with a `[words]` line:
* **Abbreviations** (`e.g.`, `km`, `např.`, `tzv.`) are not expanded.
* **Ordinals and Roman numerals** (`1.`, `19ος`, `Karel IV.`, `Henry VIII`) are read as plain
  numbers or letters, or left as written. Write them as words (`Karel Čtvrtý`).
* **Plain numbers** are fine. Greek, Czech and Croatian numbers, decimals (`3,5`) and percentages
  are written out for you, and other languages can turn this on with `numbers = words`.
* **Consistency:** each line is made the same way every time it is generated. Training again changes
  every line, including ones that were fine, so after a retrain, run your `say --file` test list
  again.

The full guide, with more detail on each tool, is [PRONUNCIATION.md](PRONUNCIATION.md).

### Training a voice further

Training runs in stages and skips any stage that has already finished, so running the same command
again does nothing new. To train the delivery longer while reusing the decoded disc lines and the
trained voice, add `--retrain-t3` and a step count:

`tools\clone_venv\Scripts\python -m voice_trainer.run --disc "<extracted game folder>" --work <same scratch folder> --lang CZE --name buzz_host_CZE_long --retrain-t3 --t3-steps 3000`

* **Use a new `--name`** so your current voice stays as it is. The run ends by printing similarity
  and misheard figures. Compare them with the previous run, then pick the voice that sounds better.
* The previous delivery training is kept in your scratch folder as `models\t3_lora.prev`.
* **Expect small gains.** In our tests Czech stopped improving after about 1,000 steps, and
  Croatian after about 1,500. More steps mostly cost time. A wrong word is usually quicker to fix
  with the pronunciation list than with more training.
* After a run that changed the training text (`--retext`, see
  [Step 4](#step-4-optional-train-on-the-corrected-text)), run your `say --file` test list again.
* To start completely afresh, delete the scratch folder.

## Online server

**The server is optional.** Your packs play offline without it. If you've run *Set up this PC for
online play* and the server isn't running, the game shows a "can't connect" message when it
starts; press the button to close it and carry on playing offline. Start the server only when
you want MyBuzz online quizzes.

Open **Online server** in the app.

1. **Start server** (first time: give it your `EBOOT.elf` if you haven't already).
2. **Set up this PC for online play**: applies the login fix to your game scripts, enables the RPCS3
   patch the server needs and sets RPCS3's network options. The host uses `127.0.0.1`.
3. **Friends**: each friend installs the toolkit, does the one-time setup, and runs
   *Set up this PC for online play* with **your** IP address (shown on the page). Over the internet,
   forward TCP ports **10060, 10071 and 10075** to the host and use its public IP.
   Everyone needs a free **RPCN** account (RPCS3 → Configuration → RPCN).
4. **Publish to MyBuzz** on any pack puts its questions on your server as online quizzes.

The RPCS3 patches that *Set up this PC for online play* adds are also in the toolkit as a file of
their own, `rpcs3_patches\buzz_toolkit_patches.yml`, if you'd rather add them yourself: open RPCS3's
**Manage → Game Patches** window, drag the file onto it, choose **Import**, then tick the patches
for Buzz! Quiz World. They contain only our
own changes to the game code, no game data:

* **Online: logged in when connected to the server**: lets the menus go online with the toolkit's
  server, and lets the game carry on offline when the server isn't running.
* **60 FPS**: runs the game at 60 frames per second instead of 30 (optional).

What works online today: the MyBuzz menus (online quizzes, leaderboards, buddies). Live online
matches against remote players are not supported yet (see the roadmap).

## Big Button buzzers

You can play with **Xbox 360 Big Button pads** (the wireless controllers from *Scene It?*)
instead of Buzz! buzzers or a keyboard. Each pad has the same five buttons as a buzzer. Up to four
pads work, one per player.

### What you need

* **The Big Button IR receiver**, the small USB receiver the pads came with (USB ID `045E:02A0`),
  plus the pads with batteries. The pads talk to it by infrared, so keep it in view of the players.
* **The WinUSB driver for the receiver.** Windows has no driver of its own for it. Install one
  once with [Zadig](https://zadig.akeo.ie/):
  1. Plug the receiver in and run Zadig.
  2. **Options → List All Devices**, then pick the entry whose USB ID is `045E 02A0`. Don't pick an
     *Xbox 360 Wireless Receiver*, which is a different device.
  3. Choose **WinUSB** as the driver and press **Install Driver** (or **Replace Driver**).

  To undo this later, uninstall the device in Windows Device Manager.
* **Buzz! started once in RPCS3**, so RPCS3 has a controller profile for the game.
* **Run `Install.bat` again** if you updated from an older toolkit. It adds the USB library the
  buzzers need.

### Switching them on

In the app, open **Big Button buzzers** (under *Online server*) and switch **Big Button buzzers
on**. The page checks the receiver, its driver and RPCS3's profile, and tells you what's missing.
Once it's on, every press shows on the page, for example `pad 2 big   down -> Q`. That's a quick
way to check each pad works and which player it is.

Then start (or go back to) the game in RPCS3 and **keep the RPCS3 window in front**. Switch off
on the same page when you're done: that stops the buzzers and puts your previous RPCS3 controller
settings back. **Switch off before closing the app**, or the buzzers keep running in the
background. If that happens, open the page again and switch on and then off: the app takes over
from the leftover buzzers and stops them.

### How a press reaches the game

1. The IR receiver passes every pad's presses to the PC over USB.
2. The toolkit's bridge (`buzz_bigbutton.py`) turns each pad's buttons into key presses. Each pad
   has its own keys:

   | Pad | Big button | X | B | A | Y | Start | Back |
   |---|---|---|---|---|---|---|---|
   | 1 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
   | 2 | Q | W | E | R | T | Y | U |
   | 3 | A | S | D | F | G | H | J |
   | 4 | Z | X | C | V | B | N | M |

   The d-pad is the arrow keys on every pad.
3. When you switch on, the toolkit sets RPCS3 players 1-4 to the keyboard with those keys, in the
   game's own controller profile. It also sets RPCS3's Buzz! emulation to *1 controller* (four
   buzzers). Your previous settings are backed up first.
4. RPCS3 hands players 1-4 to the game as buzzers 1-4:

   | Pad button | Buzzer button |
   |---|---|
   | Big button | Red buzzer |
   | X (blue) | Blue |
   | B (red) | Orange |
   | A (green) | Green |
   | Y (yellow) | Yellow |
   | Start, Back, d-pad | Menus |

The pads only report a button while it's held, never its release, so the bridge counts a button
as released 0.3 s after its last report. A quick tap still registers, but don't expect two
presses within a third of a second to count as two.

### If it doesn't work

| What you see | What to try |
|---|---|
| *Receiver not found* | Plug it in (try another USB port), then wait a few seconds for the page to update. |
| *Needs the WinUSB driver* | Install it with Zadig (above). Pick the `045E 02A0` entry, not another Xbox device. |
| *Can't open the receiver* in the log | Another program is using it. Close other copies of the toolkit or the bridge, switch off and on again, or reinstall the driver. |
| Presses show on the page but nothing happens in the game | Click the RPCS3 game window: RPCS3 only reads the keyboard while it has focus. Also check you're in a part of the game that takes buzzer input. |
| A pad shows up as the wrong player | Each pad reports its own number, and pad N is always player N. Check the number on the page when you press a button. |
| Keys like `1` or `Q` appear in other windows | The buzzers type keys wherever you are. Switch them off before using the PC for anything else. |
| Your normal controller stopped working in RPCS3 | The buzzers are still on. Switching off restores your previous settings. |

## Question sources and licences

* **Open Trivia DB** and **OpenTriviaQA**: CC BY-SA 4.0. The pack's credits page is filled in
  automatically; keep it if you share the pack.
* **The Trivia API** (free tier): CC BY-NC 4.0, **non-commercial use only**.
* Your own questions and pictures: share only what you have the right to share.

## Known issues

* **Real PS3 consoles** (HEN / CFW) are untested; packs are confirmed on RPCS3 (PKG install via
  *File → Install Packages/Raps/Edats* and *Copy straight into RPCS3*). See *Installing on a real
  PS3* for the steps and what to report. Unmodified consoles can't install them.
* **Big Button buzzers** are tested up to RPCS3: receiver, driver check, key presses and the RPCS3
  mapping and restore. A full four-pad game hasn't been played through yet.
* **Online:** live online matches against remote players are not supported (MyBuzz quizzes,
  leaderboards and buddies are).
* **Host voice from the quick sample** is less close to the real host than a trained voice. In
  Czech and Croatian it also has a Polish accent; training reduces it a lot, but some Czech words
  can still sound slightly off (see Host voice).

## Licence

Buzz Toolkit is released under the [MIT licence](LICENSE). The licence covers the toolkit's own code
and documentation only; it grants no rights to Buzz! Quiz World or any other game content, which
belongs to its owners and is not included. Third-party parts keep their own licences; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Disclaimer

**Use at your own risk.** Buzz Toolkit is provided **as is**, without warranty of any kind,
express or implied, including fitness for a particular purpose. You use it entirely at your own
risk. The author is not responsible for any damage, data loss, corrupted saves or game
installs, account problems or any other issue arising from its use or misuse, including errors
in the toolkit itself. The toolkit changes files in your RPCS3 installation and keeps backups
of what it changes, but you should keep your own backups too.

**Fan project.** This is an unofficial, non-commercial fan project. It is not affiliated with,
endorsed, sponsored or approved by Sony Interactive Entertainment, Relentless Software or any
other rights holder. "Buzz!", "PlayStation" and "PS3" are trademarks of their respective owners
and are used here only to describe what the toolkit works with.

**Your own copy only.** You need your own legally obtained copy of Buzz! Quiz World. The toolkit
contains no game files, keys or recordings; it reads what it needs from your copy, on your
machine. The game update is downloaded from Sony's own servers, not from this project. Don't use
the toolkit to share or distribute game content, and only share packs made from questions and
pictures you have the right to share.
