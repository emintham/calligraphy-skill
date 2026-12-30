# Looking at the results and correcting them

All check images are in `jobs/<job>/build/`, at most about 1,500 px wide so that they can be judged without being scaled down. Open all of
them. A character is named by its key `panel.column.row`, counted from 0, columns from the right.

## In which order

| Image | Question | Correct in |
|---|---|---|
| `view*.png` | Every page there? In reading order? | `SRC` in `job.py` |
| `cut*.png` | Is the character in the box the one printed in its corner? Is a stroke left on the wrong side of a border? | `cutfix.py`, then `cut` |
| `auto*.png` | Is anything red a real stroke? Is anything black dirt? | below, then `auto` |
| `pieces*.png` | The same, larger and numbered. Pale red = removed | `pieces KEY:NUMBER` |
| `edge*.png` | Red pieces lie outside the overview but would print | `pieces KEY:NUMBER` |
| `beside*.png` | Does the result have every stroke of the photograph next to it, and is it the character of the label? | a few: `pieces KEY:NUMBER`; many: the settings |
| pages of the PDF | Frame lines, seals, characters off centre | `cutout.txt` |

In `cut*.png` a wrong text shows up as a shift: from one place on, every box holds the neighbour of what is printed in it. Look for a
missing or extra character there before moving any cut.

## How to correct

- **Whole pieces:** `run.sh jobs/<job> pieces 23.7.3:4,5 0.0.2:1` switches the numbered pieces between kept and removed. The numbers are only
  valid until the next `auto`, so collect all corrections from the sheets first.
- **Only some pages again:** `run.sh jobs/<job> beside 2 3.7 0.0.2` shows panel 2, column 3.7 and character 0.0.2.
- **In doubt:** `run.sh jobs/<job> zoom 23.7.3 0.0.2` shows the photograph beside the numbered pieces.
- **Dirt that touches a stroke:** read a box off the ruler of `zoom`, write `23.7.3 60 -10 75 20` into `cutout.txt`, run `auto`, zoom again.
- **A shape that is lost:** its key into `bad.txt`.
- **Whole in another rubbing of the same stone:** `run.sh jobs/<job> swap <other work> 23.7.3`, then look at `swap_check.png`.

Dot or dirt? Ask what the character should have there. 氵, 灬, 辶, 之, 玄 have separate dots, and rules and networks alike take them for
dirt. The long top strokes of 霜 and 天 look like an edge line. Dirt sits mostly at the borders of the box, where the ends of
neighbours and ruled lines are. If the photograph does not settle it, look at the same character elsewhere in the work.

If the same fault appears in many characters, it is a setting, not something to correct by hand.

## Which setting is behind it

| What you see | Setting |
|---|---|
| Strokes thick, rounded, lumpy | too much processing, or characters too small in the scan: `smooth` down; look for another scan |
| Middle of heavy characters pale or hollow | `bg` up (201), on those pages only: it also lets in dirt |
| A heavy last stroke gone (之, 太) | `loss` up, on that page (48-60) |
| Whole strokes missing from paler characters | `even=1.8` with a grid, or `boost` for single ones |
| Weathered ruled stone: thin uprights near the borders and pale strokes gone (歲 looks like 六, 機 has no upright) | `line` down to 2, looser `strict` such as `(.45, .75, .3)`, `even=1.4`. This lets in more specks to remove by hand; the strokes are worth it |
| Grey ground texture around the characters | `strict=(.5, .8, .25)`, up to `(.65, .95, .42)` on very clean, sharp scans |
| Small separate strokes missing (鷹 源 榮) | `grain` down |
| Beads along every stroke | a printed halftone: `shrink` to about .65 |
| Characters at one end of a strip vanish; edges faded | `bg=0` |
| Characters clipped left and right in single-column panels | `strip=True` |
| First character of a column erased (gridded, no ruling) | `frame=False` |
| Level strokes near the borders erased (gridded, no ruling) | `line=0` |
| Strokes next to a white margin faded | the margin counts as ground: crop it, `margin=150`, or `backdrop` in `strips` |
| The same beside large white losses in a whole sheet | `bg=0`, if the ground is evenly dark |
| Holes in thick strokes | `paper` is for small characters only: use `loss` |
| Dots removed all over the work | `ask` down |
| A website's address in the corner | `stamp` |
| Characters too small or large in their squares | `canvas` |
| One page scanned larger than the rest | `pages={37: dict(shrink=.83)}` |

Change a setting for a few pages through `pages`, not for the whole work: every page whose cleaned image changes is upscaled again.
