# Works already done: which scan won, and its settings

Checked in December 2026. "Size" is the height of a character in px on the scan. Settings are those that differ from the defaults in
`scripts/common.py`; the names of the work are left out. Use them as a starting point if you take the same scan.

- [How much each work covers](#how-much-each-work-covers)
- [Ink on paper](#ink-on-paper): 靈飛經 · 韭花帖
- [Model letters in 小楷](#model-letters-in-小楷): 宣示表 · 薦季直表 · 黃庭經 · 樂毅論
- [Northern Wei and Sui epitaphs](#northern-wei-and-sui-epitaphs): 元懷 · 元孟輝 · 元暉 · 元倪 · 元顯儁 · 元珍 · 元颺 · 張玄（張黑女） · 崔敬邕 · 董美人
- [Steles](#steles): 禮器碑 · 雁塔聖教序
- [The rubbings and copies of 崔敬邕墓誌](#the-rubbings-and-copies-of-崔敬邕墓誌)

## How much each work covers

From `run.sh coverage`: different usable characters; how many of the 2,630 common ones are among them; and of the 103 components that common
characters share, how many are well covered (three characters or more), thin, and missing.

| Work | Characters | Different, usable | Common | Well / thin / missing |
|---|---|---|---|---|
| 雁塔聖教序 | 1,463 | 608 | 490 | 65 / 31 / 7 |
| 元暉墓誌 | 906 | 538 | 399 | 65 / 23 / 15 |
| 靈飛經, whole text | 2,629 | 544 | 436 | 63 / 30 / 10 |
| 黃庭經 | 1,223 | 429 | 368 | 58 / 35 / 10 |
| 崔敬邕墓誌 | 754 | 459 | 357 | 54 / 35 / 14 |
| 董美人墓誌 | 441 | 316 | 234 | 39 / 45 / 19 |
| 靈飛經, ink | 685 | 347 | 290 | 38 / 48 / 17 |
| 禮器碑, front | 542 | 298 | 228 | 38 / 48 / 17 |
| 元孟輝墓誌 | 421 | 284 | 222 | 38 / 36 / 29 |
| 元珍墓誌 | 647 | 374 | 271 | 52 / 32 / 19 |
| 元颺墓誌 | 600 | 361 | 276 | 46 / 37 / 20 |
| 張玄墓誌 | 367 | 284 | 220 | 37 / 43 / 23 |
| 元懷墓誌 | 296 | 231 | 183 | 35 / 36 / 32 |
| 元顯儁墓誌 | 357 | 250 | 183 | 31 / 40 / 32 |
| 元倪墓誌 | 379 | 247 | 194 | 29 / 43 / 31 |
| 樂毅論 | 350 | 176 | 152 | 24 / 36 / 43 |
| 宣示表 | 299 | 170 | 146 | 20 / 48 / 35 |
| 薦季直表 | 223 | 170 | 146 | 20 / 49 / 34 |
| 韭花帖 | 63 | 57 | 45 | 5 / 35 / 63 |

All nineteen together: 1,943 different characters, 1,306 of the common ones, and every component but 舟 at the left. A text of about 300
characters covers a third of the components well, and even the longest here only about 60%, so pair works rather than look for a complete one.

## Ink on paper

**靈飛經**, attributed to 鍾紹京, 738

- Ink, 43 columns, 685 characters: [Metropolitan Museum 1989.141.1](https://www.metmuseum.org/art/collection/search/36439), nine leaves,
  public domain, size 190. The complete job is `examples/lingfeijing`. 書法道 edition 79 is the same leaves, smaller.
- Whole text, 2,629 characters: [書法道 滋蕙堂本](https://www.shufadao.com/artworks/ling-fei-jing-YEK/editions/115/), 23 pages, a rubbing recoloured
  as ink on paper. `ink=True, whole=True, bg=61, smooth=.6, grain=12, canvas=1.2, small=150, ask=900, crop=430`. Leave out the talismans,
  the publisher's title and the date and names at the end (40 px, too small). Lost: 渤海藏真本, 39 pages, grainy, half the detail.
  Harvard's 初拓靈飛經 was not looked at.

**韭花帖**, 楊凝式, 63 characters: [9610](https://9610.com/yns/jiuhua.htm) `jiuhua.jpg` (羅振玉藏本; 書法道 calls it the genuine one of three).
`ink=True, whole=True, shrink=.6, smooth=.9, grain=24, small=260, cols=7, crop=430`. Lost: `jiuhua2.jpg`, 清內府 copy (softer).

## Model letters in 小楷

**宣示表**, 鍾繇, 299 characters: [書法道 宋拓絳帖本](https://www.shufadao.com/artworks/xuan-shi-biao-Dkx/editions/), 4 pages: smooth ground, good brush
tips, some scratches. `whole=True, bg=61, smooth=.7, grain=22, canvas=1.12, cols=9`. One column is torn away; its 19 characters, and 佐 武 者 未,
were taken from the second best, [9610](https://9610.com/zhongyou/xuanshibiao.htm) `xuanshibiao/1-5.jpg` (故宮 Song rubbing). 可 in the last column is under
a paper patch. 書法道 edition 546 (淳化閣帖) is an ink copy by hand, not a rubbing.

**薦季直表**, 鍾繇, 223 characters: [書法道 拓本一](https://www.shufadao.com/artworks/jian-ji-zhi-biao-Dkx/editions/392/). `whole=True, bg=61, smooth=.6, grain=16,
small=200, ask=900, cols=9`. Lost: yamoke.com (small and grainy; unusable), 9610, 三希堂, 鬱岡齋, 玉煙堂, 拓本二.

**黃庭經**, 王羲之, 1,223 characters: [書法道 天津藝術博物館藏宋刻本](https://www.shufadao.com/artworks/huang-ting-jing-1wR/editions/), pages 2-15, 17, 18 (16 repeats
15; the rest is cover and colophons). `paper=5, bg=61, smooth=.6, grain=16, canvas=1.5, edge=1.2, small=430, ask=1500, cols=10, crop=430`. Size only 57,
so fine tips are partly guessed by the upscaler. Lost: [9610](https://9610.com/wangxizhi/12.htm) (grainier). 故宮 lists a Song rubbing (pid 21575), not seen.

**樂毅論**, 王羲之, 350 characters: [9610](https://9610.com/wangxizhi/lyl.htm) `leyi/01-03.jpg` (安思遠藏本). `paper=7, bg=61, smooth=.6, grain=22, streaky=True, cols=10,
crop=400`. Torn at the end; after 此至德 only parts survive. Lost: 9610's larger sets (6,000 px, but grainier), 書法道's scan of the same copy.

## Northern Wei and Sui epitaphs

To practise beside 元懷, 元倪 (closest), 元暉 and 崔敬邕 (heavier strokes) were judged near enough in style; 張玄 and 董美人
were not. 元孟輝 is close too, but its 餘 and 罰, the two that would fill gaps, are smudged.

**元懷墓誌**, 517, 296 characters: [9610](https://9610.com/weijin/yuanhuai/1.htm), 001-020. `whole=True, shrink=.5, bg=181, canvas=.52, grid=(3, 5), margin=150, stamp=(130, 45)`. 侵 is written
with 彳.

**元孟輝墓誌**, 520, 421 characters: [Harvard](https://nrs.harvard.edu/urn-3:FHCL:3203721), one sheet, 53 x 54 cm; box only the ruled area.
`grid=(22, 21), loss=26, canvas=.8, cols=11`.

**元暉墓誌**, 520, 906 characters: [9610](https://9610.com/weijin/yuanhui/1.htm), 01-12. `grid=(7, 11), loss=26, canvas=.85, shade=True, margin=150, stamp=(182, 33), small=170,
ask=700`. Harvard's two "Yuan Hui" are other people. The stone has 機 樞 杖 with 扌 and
職 with 身: poor examples of 木 and 耳.

**元倪墓誌**, 523, 379 characters: [9610](https://9610.com/weijin/yuanni/), 01-15. `grid=(4, 7), loss=26, canvas=.68`.

**元顯儁墓誌**, 513, 357 characters, of which 2 damaged: Harvard image 5239414 (17,632 x 9,533 px, open), the part `12600,2700,4600,4600` (x, y, width, height)
at full size. Size 150, very clean; of the epitaphs here the sharpest. `STRAIGHTEN`: `grid=(19, 21), size=196, corners=((3990, 485), (465, 435), (335, 4315), (3900, 4410))`.
`whole=True, grid=(19, 21), line=8, loss=40, bg=0, grain=100, strict=(.5, .8, .32), canvas=.68, cols=12`. Lost: Harvard 11505994 (creases of the fold, more
grain), 9610 `yuanxianjun1.jpg` (one detail only), Kyoto NAN0136X (smaller).

**元珍墓誌**, 514, 647 characters, of which 104 damaged: [Kyoto](http://kanji.zinbun.kyoto-u.ac.jp/db-machine/imgsrv/takuhon/) NAN0147X, listed as 元珎, 3,208 x 3,590 px,
size 95. `STRAIGHTEN`: `grid=(25, 27), size=116, corners=((2965, 240), (265, 250), (262, 3230), (2965, 3230))`. `whole=True, grid=(25, 27), line=5, loss=30, bg=0,
strict=(.55, .85, .35), canvas=1.05, cols=12`. In column 17 the published text has 寢疾, but the stone has another character with 疒, smudged. No other scan
found (none at Harvard); 書法道 `yuan-zhen-mu-zhi` is 元楨. Printed: 安徽美術出版社 2022.

**元颺墓誌**, 514, 600 characters, of which 106 damaged: Kyoto NAN0148X, listed as 元｛風易｝, 3,232 x 3,848 px, size 95, weathered. `STRAIGHTEN`: `grid=(24, 26), size=120,
corners=((2975, 259), (303, 259), (282, 3246), (2950, 3220))`. `whole=True, grid=(24, 26), line=2, loss=24, bg=0, grain=50, strict=(.45, .75, .3), even=1.4, canvas=1.05,
cols=12`; the stricter settings of 元珍 rubbed out thin strokes. Lost: yac8.com (small, with watermark), doudier.com (420 x 690, but an earlier rubbing at
上海圖書館 with more characters whole: good for reading). 元飃 on other sites is another person.

Kyoto's pictures are under Japanese copyright, so sheets made from them are for practice at home. In style 元顯儁 and 元珍 look like one hand: heavier,
denser and with sharper corners than 元懷. 元颺 is rounder and blunter.

**張玄墓誌**（張黑女）, 531, 367 characters: [9610](https://9610.com/weijin/zhangheinv/), 001-012 (何紹基's copy, the only original rubbing; the others, Harvard's
too, are recuts). Size 150. Done twice from this scan. The second time, with `bg=121, grain=40, canvas=.7` and `boost` for 18 faint
characters, gained little, so redo it only if a sharper scan turns up. Lost: a 1923 book on Wikimedia Commons, Sohu;
[書法道](https://www.shufadao.com/artworks/zhang-hei-nyu-mu-zhi-k55/editions/394/) has the same photographs, smaller.

**崔敬邕墓誌**, 517, 754 characters: [書法道](https://www.shufadao.com/artworks/cui-jing-yong-mu-zhi-35z1/editions/), 95 enlarged pages, a printed halftone, 2 columns of 4.
`grid=(2, 4), shrink=.65, strict=(.42, .7, .2), even=1.8, bg=121, loss=32, canvas=.67`, and `bg=201, loss=48` on the pages with the
heaviest characters (3, 8, 9, 21, 22, 32, 46, 53, 67, 75, counted from 0).
Second: [9610](https://9610.com/weijin/cuijingyong.htm), 01-18 (費念慈舊藏本), size 130, thin strokes broke up; its pages 7-9 come before 4.
19 characters damaged in the first are whole in the second (`swap`).

**董美人墓誌**, 597, 441 characters: [書法道 北京大學藏拓本](https://www.shufadao.com/artworks/dong-mei-ren-mu-zhi-lO5/editions/), 14 pages, size 185. `grid=(4, 8), loss=26,
strict=(.65, .95, .42), canvas=.8`. Lost: 林白水／北京圖書館本 (70 px), 吳湖帆本 (even grey mottling), 三井本 and 徐渭仁本 (smaller or grainy).

## Steles

**禮器碑**, 156, clerical script, front with the donors there, 542 characters: [Harvard](https://nrs.harvard.edu/urn-3:FHCL:8065792) image 42652990, one uncut
sheet, 7,842 x 17,448 px, used at half size. A late rubbing (1912-49), but with more than twice the detail of any other scan. Cut it with
`strips` (columns of 36), then `whole=True, grid=(1, 36), line=0, frame=False, shrink=.62, loss=24, strict=(.5, .8, .25), canvas=.85, cols=8`.
About 66 characters are damaged. Back: 42652989, sides: 42652987 and 42652988, not done. Lost, all about 130 px and softer: 書法道
[明拓](https://www.shufadao.com/artworks/li-qi-bei-pv7/editions/), [古鑑閣藏本](https://www.shufadao.com/artworks/li-qi-bei-pv7/editions/853/) (called Song; the best for checking
damaged characters), [清拓](https://www.shufadao.com/artworks/li-qi-bei-pv7/editions/854/) (with back and sides). Harvard's 縮本 is a small replica.

**雁塔聖教序**, 褚遂良, 653, 序 and 記, 1,463 characters: [書法道 宋拓](https://www.shufadao.com/artworks/yan-ta-sheng-jiao-xu-jR/editions/) (東京國立博物館), 38 pages, size 150: smooth
ground, sharp tips. Not ruled, but mounted in strips of 5, 8 to a page, so `grid` fits: `whole=True, grid=(8, 5), strict=(.5, .8, .25), loss=34, canvas=.72,
pages={23: dict(loss=60)}`. Page 38 is 1.2 times larger than the rest. Pages 23-33 (two right-hand columns) and the end are worn. Lost:
Harvard 42653017/8 and 14169416/7, twice as large but much grainier and more worn; 書法道 edition 565, photographs of a printed book, 序 only.

## The rubbings and copies of 崔敬邕墓誌

The stone is lost; five old rubbings are known.

| Rubbing | Scan |
|---|---|
| 費念慈, 朵雲軒 | 9610, above |
| 劉鐵雲（劉鶚）, 嘉樹堂 | one overview at [Sotheby's 2015, lot 1145](https://www.sothebys.com/zh/auctions/ecatalogue/2015/classical-chinese-paintings-hk0588/lot.1145.html), 50 px a character. Printed: 上海人民出版社 2021 |
| 端方合璧, 上海圖書館 | a few [page photographs](https://www.sohu.com/a/113380015_488238). Printed: 上海古籍出版社 2017 |
| 潘寧跋, 南京博物院 | nothing found under this name |
| 莫枚, 書道博物院 (Japan) | nothing found under this name |

書法道 does not say which one its pages show. A collector's seal stands where 賢 (儒賢代舉) should be, which rules out the first two, and it
lacks the losses and change of ink of 端方. That leaves the last two; not settled.

Copies (臨本): 李瑞清, 74 characters, a [Sina blog](https://blog.sina.com.cn/s/blog_4a40a8120102xjqh.html) with photographs of a stone rubbing sold as made from his copy
(`orignal` for `mw690` in the image address; `strip=True, bg=0, smooth=1., grain=200, strict=(.5, .8, .28), small=500, ask=1200, canvas=.46, crop=460`).
沈尹默, 43 pages at [文箋雅韻](https://findingmore.cn/calligrapher/CL70BF643E), whose robots.txt forbids scripts: save them by hand. Printed: 浙江人民美術出版社 2011.
李鴻裔: no copy found; he is known as an owner of the 費念慈 rubbing.
