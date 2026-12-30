# Finding and choosing a scan

The scan decides the result, so this is where time is best spent. Everything here was checked in December 2026.

## How to choose

1. List every edition you can find: different rubbings (拓本) of the stone, recuts (翻刻), ink originals (墨跡), later copies (臨本).
2. Download two to four candidates, and find the same few characters in each: one dense, one faint, one with dots.
3. Compare them **at equal character size**: `run.sh scans out.png a.jpg:x0,y0,x1,y1 b.jpg:x0,y0,x1,y1`. At a glance the best rubbing of
   崔敬邕墓誌 was judged "harsher and streakier" and turned down; at equal size it was clearly better.
4. Prefer, in this order: strokes with sharp tips and a smooth ground; larger characters; less damage.

What to know:

- **A bigger file is not a better one.** A 6,000 px 樂毅論 was grainier than the 1,800 px one. What counts is the height of a character
  in px: about 60 is the least that works (the upscaler then partly guesses fine tips), 130-190 is good.
- **An older rubbing is not always better for this purpose.** For 禮器碑 a 20th-century rubbing with twice the detail beat scans of
  Ming and "Song" ones. The older ones are still useful for checking what a damaged character was.
- Check that it is not a recut, unless you want that: a recut stone is another hand's work.
- Retouched pictures (common in articles) are good for reading the text, not for shapes.
- A rubbing recoloured as ink on paper is set up as ink. It cleans well, but its edges are smoother than a stone's.
- Printed halftones work if they are large: `shrink` averages the printing dots away.
- Sites number pages wrongly and repeat them. Follow the text, not the file names.

## Where to look

| Source | Verdict |
|---|---|
| [書法道 shufadao.com](https://www.shufadao.com/) | **First.** Several editions of a work side by side, also inside the 叢帖 collections. Page images 1,600 px high are in the page itself. robots.txt excludes `/search/`, `/download/` and `/api/`, so browse by calligrapher (`/artists/wang-xi-zhi/`) and work (`/artworks/.../editions/`). |
| [書法空間 9610.com](https://9610.com/) | **Second.** Plain old site, often large files, usually `001.jpg`, `002.jpg`. Pages are in GB18030, so convert before reading. Index pages: `/weijin/1.htm`, `/zhongyou/1.htm`, `/wangxizhi/1.htm`, `/yns/1.htm`. |
| [Harvard LibraryCloud](https://api.lib.harvard.edu/v2/items.json) | **Best quality when it has the work.** Whole-sheet rubbings up to 10,000 px and more, open to download; strong in 墓誌 from 洛陽 (about 245). `run.sh harvard` lists all of it with Chinese titles. How to get the full-size image is at the top of `scripts/harvard.py`. |
| [Kyoto University, 石刻拓本資料](http://kanji.zinbun.kyoto-u.ac.jp/db-machine/imgsrv/takuhon/) | **For epitaphs that are nowhere else.** Whole-sheet rubbings from Han to Qing, listed by dynasty (`type_a/menu/3.html` = 南北朝) with dates, in the old encoding `iso2022_jp`. Search the list by date and title as well as by name, because variant characters are common: 元珍 is under 元珎, 元颺 under 元｛風易｝. The full image is `../djvu/bei/nan0147x.djvu` for record NAN0147X, 3,000-4,500 px high; `ddjvu -format=ppm` (package djvulibre-bin) opens it. Black and white in effect, characters about 95 px. Protected by Japanese copyright, says the site: for practice at home, not for publishing. |
| [Metropolitan Museum](https://www.metmuseum.org/art/collection) | Few works, but ink originals in the public domain with original-size images linked from the page. |
| [Vincent Poon](https://vincentpoon.com/zhong-yao-exemplary-works.html) | Large 宣示表 with the text; for checking a reading. |
| [古籍迷 gujimi.com](https://www.gujimi.com/a/228mosk/4534p.html) | **Text**, not pictures: 漢魏南北朝墓誌彙編 with the line breaks of the stone. |
| [集古作網 jiguzuo.com](https://www.jiguzuo.com/), yamoke.com | Previews only, 800-1,440 px. |
| Wikimedia Commons, archive.org, general image search | Little or nothing usable for these works. |
| Sohu and similar articles | Full text and pictures, but the pictures are retouched. For checking the text. |
| 中華珍寶館 ltfc.net | Full size is for members only. |
| 故宮 digitalarchive.npm.gov.tw | Refuses automated access. Worth opening by hand in a browser. |

## What to respect

Follow each site's robots.txt, fetch one image at a time with a pause, and do not work around logins or blocks. Where a site
refuses scripts, tell the person which pages to save by hand. Send no personal details, such as an email address in the
User-Agent. The works are centuries old, but a photograph may have its own terms: for printing at home that rarely matters; before
publishing sheets, check the terms of the site the scan came from.
