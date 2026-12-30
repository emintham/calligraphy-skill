# 字帖 · Calligraphy practice sheets from old rubbings and ink

A [Claude skill](https://code.claude.com/docs/en/skills) that turns scans of historical Chinese calligraphy into printable practice
sheets: one clean black character per square, at 600 dpi.

一個 [Claude skill](https://code.claude.com/docs/en/skills)，把古代中國書法的掃描圖變成可打印的字帖：每格一個清理乾淨的黑字，600 dpi。

![Photographs of ink characters from 738 and the cleaned characters below them / 七三八年墨跡照片，下方為清理後的字](assets/before-after.png)

*靈飛經, attributed to 鍾紹京, about 738. Top: photograph (Metropolitan Museum of Art, public domain). Bottom: the result.*

*《靈飛經》，傳為鍾紹京所書，約七三八年。上：照片（Metropolitan Museum of Art，公有領域）。下：清理後的結果。*

Much old calligraphy reaches us as **rubbings** (拓本) rather than ink on paper: paper pressed onto the stone and inked, so the
characters come out **white on a black ground**, carrying the stone's grain and damage. Inverting them and cleaning them into the
same black-on-white sheets is the other main reason this skill exists.

不少古代書法是以**拓本**而非墨跡的形式流傳下來的：紙覆於石面、拓打上墨，字因此呈**黑底白字**，並帶有石面的顆粒與殘損。把拓本反轉、清理成同樣的黑字白底字帖，是這個 skill 存在的另一個主要原因。

![Rubbings of 雁塔聖教序 and 禮器碑, with the cleaned characters below them / 雁塔聖教序與禮器碑的拓本，下方為清理後的字](assets/rubbing-before-after.png)

*Top two rows: 雁塔聖教序 (褚遂良, 653), a Song rubbing — rubbing above, result below. Bottom two rows: 禮器碑 (156), clerical script.*

*上兩行：《雁塔聖教序》（褚遂良，六五三年），宋拓本——上為拓本，下為結果。下兩行：《禮器碑》（一五六年），隸書。*

From one work you get:

從一件作品，你可以得到：

- **a PDF to print**: the whole text as it stands in the original, then every character large in a 田 square
  - **可打印的 PDF**：先是原文全文，然後每個字放大放在田字格裡
- **a PDF to study**: photograph beside result, to check a doubtful stroke
  - **研讀用的 PDF**：照片與結果並排，用來核對拿不準的筆畫
- every character and column as an image
  - 每個字、每一列都另存為圖片
- with several works, **one book of all characters by component** (偏旁部首), and **comparisons** of versions character by character
  - 有多件作品時，彙成**一部按偏旁部首歸類的字書**，還能**逐字比較**不同版本
- **what the work cannot teach you**: which common components and structures it lacks, and which other work has them
  - **這件作品教不了你的部分**：它缺哪些常見偏旁與結構，以及哪件別的作品有
- **a sheet of chosen characters**: those that fill the gaps, a phrase of your own (集字), or any you name
  - **自選字的字帖**：用來補齊缺漏的字、你自己組的詞句（集字），或任何你點名的字

![Four pages: the whole text, practice squares, photographs beside results, and the book by component / 四頁：全文、田字格、照片與結果並列、按偏旁歸類的字書](assets/pages.png)

The skill holds what was learned from nineteen works, from 禮器碑 (156) to 韭花帖 (tenth century): where good scans are, which scan of each
work won and which lost, how to clean without spoiling the strokes, how to check, and what not to try again.

這個 skill 收錄了十九件作品積累的經驗——從《禮器碑》（一五六年）到《韭花帖》（十世紀）：好掃描本去哪找、每件作品哪個版本勝出、如何清理而不傷筆畫、如何檢查，以及哪些方法不要再試。

## Install · 安裝

```sh
cp -r calligraphy-skill ~/.claude/skills/       # keep the folder's name 保持文件夾名不變
~/.claude/skills/calligraphy-skill/scripts/setup.sh
```

Needed: Linux, Python 3 with venv, curl, a C compiler, a graphics card with a Vulkan driver, and the font Noto Serif CJK
(Debian and Ubuntu: `fonts-noto-cjk`). `setup.sh` fetches the rest, about 280 MB, into `~/.cache/calligraphy-skill`. macOS is prepared
for but untested.

需要：Linux、帶 venv 的 Python 3、curl、C 編譯器、帶 Vulkan 驅動的顯示卡，以及 Noto Serif CJK 字體（Debian、Ubuntu：`fonts-noto-cjk`）。
`setup.sh` 會把其餘約 280 MB 下載到 `~/.cache/calligraphy-skill`。macOS 已先作準備，但尚未測試。

Then ask Claude, in a folder of your own:

然後在你自己的文件夾裡，這樣問 Claude：

> Make practice sheets of 張黑女墓誌.
> 給《張黑女墓誌》做字帖。
>
> Here is a scan of 曹全碑. Is it good enough, or is there a better one?
> 這是《曹全碑》的掃描圖。夠不夠清晰，還是有更好的版本？
>
> Which radicals does it lack? Make me a sheet of the best characters for them from my other works.
> 它缺哪些偏旁部首？從我的其他作品裡選最好的字，給我做一張字帖。

Finding a scan, typing the text and looking at every character take the time; expect to be asked, or to look yourself, where the stone
is damaged.

花時間的是找掃描本、錄入文字、逐字查看；遇到石面殘損之處，要有被詢問的準備，或自己過去看。

## Try it by hand · 親手試一下

A finished job is included. It downloads nine photographs from the museum and makes everything from them:

裡面附有一個做好的 job。它會從博物館下載九張照片，並由這些照片生成一切：

```sh
RUN=~/.claude/skills/calligraphy-skill/scripts/run.sh
mkdir -p ~/calligraphy/jobs && cd ~/calligraphy
cp -r ~/.claude/skills/calligraphy-skill/examples/lingfeijing jobs/
jobs/lingfeijing/fetch.sh
$RUN jobs/lingfeijing all                                  # about 10 minutes; ends with "685 characters, 5 damaged"　約十分鐘，以「685 characters, 5 damaged」結尾
$RUN radicals radicals.pdf 靈飛經-墨跡                      # the same characters by component　同樣的字，按偏旁歸類
```

`run.sh` without arguments explains itself.

不帶參數執行 `run.sh`，它會自己說明用法。

## What is inside · 裡面有什麼

| | |
|---|---|
| [SKILL.md](SKILL.md) | the method, step by step · 方法，逐步說明 |
| [references/finding-scans.md](references/finding-scans.md) | where to look, how to choose, what to respect · 去哪找、怎麼選、有什麼要尊重的 |
| [references/known-works.md](references/known-works.md) | the works done so far: best scan, rejected scans, settings · 目前做過的作品：最佳掃描本、棄用的掃描本、參數 |
| [references/reviewing.md](references/reviewing.md) | reading the check sheets, correcting, which setting causes what · 怎麼看檢查圖、怎麼修正、哪個參數造成什麼結果 |
| `scripts/` | the pipeline; each script explains itself at the top, all settings are in `common.py` · 流水線；每個腳本開頭自帶說明，所有參數集中在 `common.py` |
| `examples/`, `assets/job/` | a finished job, and the template for new ones · 一個做好的 job，以及新 job 的模板 |

## Credits and licence · 版權與許可

Released under the [MIT License](LICENSE). Third-party data and tools keep their own licences:

以 [MIT License](LICENSE) 發布。第三方數據與工具各自保留自己的許可：

Upscaling by [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) (BSD-3-Clause), downloaded by `setup.sh`, not included here. Example
photographs: [Classic of Spiritual Flight](https://www.metmuseum.org/art/collection/search/36439), The Metropolitan Museum of Art, Purchase,
The Dillon Fund Gift, 1989, public domain. Scans of other works are not included; their sites are named in `references/`.

放大由 [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) 完成（BSD-3-Clause），由 `setup.sh` 下載，此處不含。示例照片：
[Classic of Spiritual Flight](https://www.metmuseum.org/art/collection/search/36439)，The Metropolitan Museum of Art，Purchase,
The Dillon Fund Gift, 1989，公有領域。其他作品的掃描本不包含在內；它們的網站列在 `references/`。

`scripts/components.txt` is made from two sources: the characters taught in each primary school year, from the Unicode Han Database
([Unihan](https://www.unicode.org/charts/unihan.html), © Unicode, Inc., licence in [assets/unicode-license.txt](assets/unicode-license.txt)),
and how characters are built, from Andrew West's [IDS data](https://www.babelstone.co.uk/CJK/IDS.HTML), free for any use.

`scripts/components.txt` 由兩個來源製成：各小學年級教授的字，來自 Unicode 漢字資料庫（[Unihan](https://www.unicode.org/charts/unihan.html)，
© Unicode, Inc.，許可見 [assets/unicode-license.txt](assets/unicode-license.txt)）；以及字的構形方式，來自 Andrew West 的
[IDS data](https://www.babelstone.co.uk/CJK/IDS.HTML)，可自由使用。
