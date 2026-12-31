# Calligraphy practice sheets from old rubbings and ink

中文版：[README.md](README.md)

A [Claude skill](https://code.claude.com/docs/en/skills) that turns scans of historical Chinese calligraphy into printable practice
sheets: one clean black character per square, at 600 dpi.

![Photographs of ink characters from 738 and the cleaned characters below them](assets/before-after.png)

*靈飛經, attributed to 鍾紹京, about 738. Top: photograph (Metropolitan Museum of Art, public domain). Bottom: the result.*

Much old calligraphy reaches us as **rubbings** (拓本) rather than ink on paper: paper pressed onto the stone and inked, so the
characters come out **white on a black ground**, carrying the stone's grain and damage. Inverting them and cleaning them into the
same black-on-white sheets is the other main reason this skill exists.

![Rubbings of 雁塔聖教序 and 禮器碑, with the cleaned characters below them](assets/rubbing-before-after.png)

*Top two rows: 雁塔聖教序 (褚遂良, 653), a Song rubbing — rubbing above, result below. Bottom two rows: 禮器碑 (156), clerical script.*

From one work you get:

- **a PDF to print**: the whole text as it stands in the original, then every character large in a 田 square
- **a PDF to study**: photograph beside result, to check a doubtful stroke
- every character and column as an image
- with several works, **one book of all characters by component** (偏旁部首), and **comparisons** of versions character by character
- **what the work cannot teach you**: which common components and structures it lacks, and which other work has them
- **a sheet of chosen characters**: those that fill the gaps, a phrase of your own (集字), or any you name

![Four pages: the whole text, practice squares, photographs beside results, and the book by component](assets/pages.png)

The skill holds what was learned from nineteen works, from 禮器碑 (156) to 韭花帖 (tenth century): where good scans are, which scan of each
work won and which lost, how to clean without spoiling the strokes, how to check, and what not to try again.

## Install

```sh
cp -r calligraphy-skill ~/.claude/skills/       # keep the folder's name
~/.claude/skills/calligraphy-skill/scripts/setup.sh
```

Needed: Linux, Python 3 with venv, curl, a C compiler, a graphics card with a Vulkan driver, and the font Noto Serif CJK
(Debian and Ubuntu: `fonts-noto-cjk`). `setup.sh` fetches the rest, about 280 MB, into `~/.cache/calligraphy-skill`. macOS is prepared
for but untested.

Then ask Claude, in a folder of your own:

> Make practice sheets of 張黑女墓誌.
>
> Here is a scan of 曹全碑. Is it good enough, or is there a better one?
>
> Which radicals does it lack? Make me a sheet of the best characters for them from my other works.

Finding a scan, typing the text and looking at every character take the time; expect to be asked, or to look yourself, where the stone
is damaged.

## Try it by hand

A finished job is included. It downloads nine photographs from the museum and makes everything from them:

```sh
RUN=~/.claude/skills/calligraphy-skill/scripts/run.sh
mkdir -p ~/calligraphy/jobs && cd ~/calligraphy
cp -r ~/.claude/skills/calligraphy-skill/examples/lingfeijing jobs/
jobs/lingfeijing/fetch.sh
$RUN jobs/lingfeijing all                                  # about 10 minutes; ends with "685 characters, 5 damaged"
$RUN radicals radicals.pdf 靈飛經-墨跡                      # the same characters by component
```

`run.sh` without arguments explains itself.

## What is inside

| | |
|---|---|
| [SKILL.md](SKILL.md) | the method, step by step |
| [references/finding-scans.md](references/finding-scans.md) | where to look, how to choose, what to respect |
| [references/known-works.md](references/known-works.md) | the works done so far: best scan, rejected scans, settings |
| [references/reviewing.md](references/reviewing.md) | reading the check sheets, correcting, which setting causes what |
| `scripts/` | the pipeline; each script explains itself at the top, all settings are in `common.py` |
| `examples/`, `assets/job/` | a finished job, and the template for new ones |

## Credits and licence

Released under the [MIT License](LICENSE). Third-party data and tools keep their own licences:

Upscaling by [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) (BSD-3-Clause), downloaded by `setup.sh`, not included here. Example
photographs: [Classic of Spiritual Flight](https://www.metmuseum.org/art/collection/search/36439), The Metropolitan Museum of Art, Purchase,
The Dillon Fund Gift, 1989, public domain. Scans of other works are not included; their sites are named in `references/`.

`scripts/components.txt` is made from two sources: the characters taught in each primary school year, from the Unicode Han Database
([Unihan](https://www.unicode.org/charts/unihan.html), © Unicode, Inc., licence in [assets/unicode-license.txt](assets/unicode-license.txt)),
and how characters are built, from Andrew West's [IDS data](https://www.babelstone.co.uk/CJK/IDS.HTML), free for any use.
