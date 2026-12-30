---
name: calligraphy-skill
description: Turn scans of historical Chinese calligraphy (碑帖, 墓誌, 拓本, 墨跡, 法帖) into printable practice sheets, one clean black character per square, with a side-by-side study PDF and a book of characters grouped by radical. Covers finding and comparing the best scan of a work, cleaning rubbings and ink, cutting columns into characters, telling dots from dirt, exporting, reporting which common radicals and shapes a work lacks, and putting chosen characters from one or several works into a PDF of their own. Use it whenever someone wants 字帖, copybooks, tracing or practice sheets (臨帖, 描紅, 集字) from an old work, wants a rubbing or ink scan cleaned or its characters extracted, asks where to find a good scan of a stele, epitaph or model letter, wants versions of a work compared character by character, or asks whether a work has enough usable characters or which 部首 it is missing, even if they only name the work, such as "do 張黑女墓誌 next".
compatibility: Linux with Python 3, a C compiler, a Vulkan graphics card and Noto Serif CJK. macOS is untested.
license: MIT
---

# Calligraphy practice sheets

From a scan of an old work to an A4 PDF at 600 dpi: the whole text first, then every character large in a 田 square. The method below
was worked out on nineteen works, from a Han stele in clerical script to a tenth-century letter, 63 to 2,629 characters each. Most of the
effort goes into two places that no script can take over: choosing the scan, and looking at every character.

What good sheets look like: thin turns, open gaps, pointed brush tips. What was rejected: "muddied and bubbly" strokes, that is,
thick, rounded or lumpy edges.

## What decides the result

1. **The scan decides.** No processing rescued a poor one. The work that took the most effort of all came from a small, grainy scan,
   and the original was still easier to read than the cleaned version; a better scan with almost no processing fixed it at once.
   Spend the time on finding the scan.
2. **Use the least processing that works.** A cleaned character must never be harder to read than the photograph. If the light
   settings do not look right, look for another scan before adding processing.
3. **Clean before enlarging.** The upscaler turns stone grain into sharp specks. Cleaning first left about 1,300 specks to review
   where the other order gave 6,505.
4. **Know the text first.** Columns can be cut into characters reliably only because the number of characters is known.
5. **Look at every character.** Rules cannot tell a dot from dirt (之 玄 灬 氵 辶). They do most of the work; the rest is read by eye.

## Setup

`scripts/setup.sh`, once per computer: Python packages, the upscaler and one small C library, all in `~/.cache/calligraphy-skill`.

Work in a folder of the person's own, never inside the skill. `run.sh` (full path: `<this skill>/scripts/run.sh`) is the only command:

```
workspace/
  jobs/<job>/     settings, typed text, corrections; build/ holds everything in between (1-3 GB)
  works/<work>/   source/ = the scans; the PDFs and images come out here
  chars/          finished characters, a few MB a work
```

Name the folders in `works/` in Chinese, by the work itself: easier to scan than pinyin.

## The work, step by step

Copy this list and tick it off. Each "look" is a real check: open the images, all of them.

1. **Find the scan.** Read [references/finding-scans.md](references/finding-scans.md). If the work is in
   [references/known-works.md](references/known-works.md), the search is already done: start from the scan and settings there.
   Otherwise find all editions, download two to four, and put the *same* characters side by side at one size with `run.sh scans`.
2. **Start the job.** `run.sh new <job>`, scans into `works/<work>/source/`, then fill in `job.py`. Every setting is explained in
   `scripts/common.py`; name only what differs from the defaults. If the scan is one whole ruled sheet, as epitaphs often are, level it first
   with `run.sh jobs/<job> straighten` (`scripts/straighten.py`): across a whole sheet the rows drift by up to half a square.
3. **Find the panels.** `run.sh jobs/<job> panels view`. Look at `view*.png`: is every page there, in reading order?
4. **Try the settings on a few panels first.** Leave only those in `SRC`, run `panels clean upscale` (no text needed yet) and look at
   `build/upscaled/`: one dense character, one faint, one with dots, one large. Only then list all scans.
5. **Type the text** into `texts.py` from `view*.png`. A published text helps, but copies differ, so follow the picture.
6. **Clean, enlarge, cut.** `run.sh jobs/<job> clean upscale cut`. Look at `cut*.png`: the typed character is printed in each box, so
   compare it with what is in the box. Correct in `cutfix.py` and repeat `cut` until every box is right. `upscale` is the slow step,
   6-20 s a panel on a 2016 graphics card; later runs only redo panels that changed.
7. **Remove dirt, keep strokes.** `run.sh jobs/<job> chars auto pieces edge beside`. Look at every `auto*.png`, then `pieces*.png`, then
   `edge*.png`, for dirt; then at every `beside*.png` for strokes that are *missing*. The other sheets do not show those: 歲 that has become 六
   looks clean there. If many characters lost strokes, change the settings and start this step again; it is not something to repair by hand.
   Correct as described in [references/reviewing.md](references/reviewing.md), run `auto pieces edge beside` again, and look again.
8. **Mark the damaged ones.** Characters whose shape is lost go into `bad.txt`. They stay in the work, marked `*`, and stay out of
   the radical book, so nobody learns a wrong shape. If another rubbing of the same stone has them whole, use `swap`.
9. **Export.** `run.sh jobs/<job> export save`, then look at every page of the clean PDF with `run.sh preview`. Two seal edges and a
   frame line were found only there.
10. **Compress for sharing (optional).** Study PDFs embed 600 dpi 8-bit rubbings and often run 30–95 MB. When the person wants a smaller
    file (for example under 25 MB for mail or chat), run `run.sh compress works/<work>/<work>_study_side_by_side.pdf` (default `--under 25`,
    writes `*_share.pdf` beside the original). Keep the untouched original in `works/`: `swap` reads photographs back from it, and it stays
    the print master. Rounding to 32 grey levels with PNG RLE keeps full 600 dpi and sharp stroke edges (pixel difference ≤ 4/255) while
    cutting study PDFs roughly in half; if still over the limit, `compress` steps down levels or dpi automatically.
11. **Say what the work lacks.** `run.sh coverage <work>`, then summarise it for the person, as described below.
12. **Write down what was learned** in the workspace: which scan was used, which were compared and why they lost. The next person to
    look for this work, likely you, will otherwise compare them all again.

Say plainly in the end what is left out or uncertain: missing columns, characters marked `*` or taken from another version, a rubbing
whose origin is not certain.

## What a work lacks

A short or damaged text cannot teach every shape: 韭花帖 has 57 different characters and nothing with 氵, 扌 or 木 at the left. `coverage`
compares the usable characters of a work with the 2,600 or so taught first in schools, and lists the components (部首, 偏旁) and structures
that are missing, thin (one or two characters), or there only in damaged form, most useful first, with the finished works that would
fill the gaps. Run it after `save` for every finished work. `coverage --text FILE` does the same for a text alone, so run that *before*
starting when the person has not settled on a work, or when a scan is so damaged that few characters may be left.

The output is long; do not paste it. Tell the person in a few sentences:

- how many different characters are usable, and whether that is much or little (table in [known-works.md](references/known-works.md))
- the five or so most useful components that are missing, each with a few everyday characters it is needed for
- a structure that is clearly rarer than in common characters, if there is one
- one or two works to practise beside it and what they add. Style comes before the count: an epitaph of the same years that fills 30 gaps
  is a better companion than a Tang stele that fills 32
- whether damage is to blame at all: if nothing is damaged, the text itself lacks them, and no better scan will help
- anything there only in damaged form, because another rubbing of the same stone may have it whole

It goes by standard forms, but stones have their own: 元懷墓誌 writes 侵 with 彳 instead of 亻. Look at a character before naming it as an example.

Then offer to print what fills the gaps:

## Chosen characters in a PDF of their own

```
run.sh pick OUT.pdf --fill 元懷墓誌 --from 元倪墓誌 元暉墓誌      what the first work lacks, from the others, under a heading per component
run.sh pick OUT.pdf 元暉墓誌=構相棟 元倪墓誌=妃姚                exactly these, in this order
run.sh pick OUT.pdf 清風明月 --from 元懷墓誌 元倪墓誌             a phrase (集字), each character from the first work that has it
```

After `--from`, name the work closest in style first, and only works of one style: a sheet that mixes hands is no model. The same years are not
enough. Put characters of the works side by side, and let the person decide which belong together before filling gaps from them. Put the result in `works/<work>-補字/`. With `--fill` the first run is a draft: look at every page
with `run.sh preview` and run it again with `--skip`, which lets others take the place of

- characters that are broken, faint or have dirt beside them. Only lost shapes are marked damaged, so rough ones do get in
- characters that the stone writes with another component than the heading. 元暉墓誌 has 機 樞 杖 with 扌 instead of 木, and 職 with 身 instead of 耳

`--skip 元倪墓誌=直原2` leaves out 直 from that work only, and only the second copy of 原. `--also 崔敬邕墓誌=酸趙` adds single characters from a work
that is not worth using as a whole. Tell the person which gaps are still open afterwards.

## Beyond one work

| Wanted | Command |
|---|---|
| One book of all characters by component | `run.sh radicals radicals.pdf <work> <work> ...` |
| Two rubbings, or a rubbing and later copies (臨), side by side | `run.sh compare OUT.pdf TITLE <work>=label ... --copy <work>=label` |
| The whole text in light grey on one page, to write over | `run.sh trace <work> COLUMNS ROWS` (prototype) |
| Which common components are missing, from one work or several together | `run.sh coverage <work> ...` |
| Chosen characters, a phrase, or the best complements to a work | `run.sh pick`, see above |
| A smaller copy of any generated PDF for sharing (default under 25 MB) | `run.sh compress IN.pdf [OUT.pdf] [--under MB]` |
| What Harvard holds, with Chinese titles, as a spreadsheet | `run.sh harvard harvard.csv` |

A second attempt at a work goes into its own folder (`<work>-新`) beside the first, and `compare` shows whether it is better. Once it
was not, and the first one stayed.

## Already tried, do not repeat

- **Thresholding or smoothing the outline** of the enlarged scan: bubbly.
- **Blurring to hide grain:** fattens thin strokes.
- **Filling grain along the strokes, with local contrast:** crisp but invented. This was the version found unusable.
- **Strong or repeated smoothing along the stroke:** rounds off the brush tips.
- **Deleting specks by size alone:** removes real dots.
- **Masking the edge of the paper:** cut parts off characters.
- **JPEG or plain lossless PNG recompression for sharing PDFs:** plain zlib level 9 saves only ~3–5% on rubbing grain, while JPEG at the
  same size rings around cleaned strokes (up to 8× worse max pixel error than 32-level 600 dpi PNG RLE).
- **A small neural network to tell strokes from dirt,** trained on the hand-corrected characters: fewer corrections on three works it had
  not seen, more on six others, because it took real dots for dirt. The first test alone looked like a clear win. Anyone trying again
  should hold out whole works, and keep rubbings and copies of one text together.

## Files

- [references/finding-scans.md](references/finding-scans.md): sites, how to compare, what to respect. Read before searching.
- [references/known-works.md](references/known-works.md): for each finished work the scan that won, those that lost, and its settings.
- [references/reviewing.md](references/reviewing.md): how to read each check sheet and correct; symptoms and the setting behind each.
- `scripts/`: how a step works, and what breaks it, is in the comment at the top of its script. Read that before changing one.
- `examples/lingfeijing/`: a complete job with public domain photographs. The best way to see what a finished one looks like.
