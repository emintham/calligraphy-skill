"""Chosen characters from finished works in a PDF of their own, as large practice squares. Reads chars/. Three ways to choose:

pick OUT.pdf STEM=字字字 STEM=字字 ...         by hand: these characters, in this order
pick OUT.pdf 字字字字 --from STEM STEM ...     a phrase (集字): each character from the first of these works that has it
pick OUT.pdf --fill STEM --from STEM ...       the best complements: what STEM lacks (see coverage), from these works, a heading per
                                               component. Everyday characters come first, then the works in the order given (so name
                                               the one closest in style first), then the cleanest
Options:
  --each N       with --fill: this many characters for a component (4, one row)
  --skip 字字 STEM=字2 ...   with --fill: leave these out, others take their place
  --also STEM=字字 ...       with --fill: these by name as well, beyond --each, for a work of which only a few characters are wanted
  --copies N     otherwise: this many copies of each character, if the work has them (1)
  --title TEXT   printed at the top of every page

Of several copies in a work the cleanest is taken; 字2 means the second undamaged one in the order of the text. "Cleanest" is a rough
guess (faded() below), and only lost shapes are marked damaged, not ugly ones. So look at every page (preview), then name another copy or
skip the character.
Also check that the component is really there: --fill goes by the typed standard form, and a stone may write another one. 元暉墓誌 has 機 樞 杖 with
扌 and 職 with 身. Such characters teach the wrong component; skip them.
A character asked for by hand that is there only damaged is printed with *; --fill never takes a damaged one.
"""
import argparse
import re

import cv2
import numpy as np

import page
import store
from coverage import COMMON, FORMS, TABLE, THIN, by_use, characters, components

SECTION = {'左': '左旁', '右': '右旁', '上': '字頭', '下': '字底', '外': '包圍'}


def short(stems):
    """{stem: name under a square}: 元懷墓誌-新 -> 元懷. The one-character `label` of a work needs the radical book's index to be understood."""
    names = {stem: re.sub('(墓誌銘?)?(-.*)?$', '', stem) or stem for stem in stems}
    return {stem: name if list(names.values()).count(name) == 1 else stem for stem, name in names.items()}


def copies(stem):
    """{character: places of its copies in the work}, undamaged ones first; and the damaged places."""
    found, damaged = {}, set()
    for i, (ch, bad) in enumerate(store.labels(stem)):
        found.setdefault(ch, []).append(i)
        if bad:
            damaged.add(i)
    return {ch: sorted(places, key=lambda i: (i in damaged, i)) for ch, places in found.items()}, damaged


def look_up(work, ch):
    """Places of a character, also if it was typed in another regional form (為 for 爲)."""
    return work.get(ch) or next((places for other, places in work.items() if other.translate(FORMS) == ch.translate(FORMS)), [])


def load(stem, places):
    """Into LOADED, copied: a slice would keep the whole work in memory, 1 GB for a long one."""
    if places:
        everything = store.read(stem)[1]
        for i in places:
            LOADED[stem, i] = everything[i]._replace(canvas=everything[i].canvas.copy())


def faded(one):
    """Share of the ink that is neither black nor white, at one size: thin, broken and smudged strokes all raise it.

    Only for choosing between characters of one work. Tried on 45 characters of 元暉墓誌 sorted by eye into rough and clean: a rough one scored
    worse in 91% of the pairs; the number of gaps in the strokes told nothing (50%), and bumpiness of the outline less (82%). It favours
    broad strokes, so it says nothing between two works.
    """
    canvas = LOADED[one].canvas
    ys, xs = np.nonzero(canvas < 128)
    scale = 300 / max(np.ptp(xs), np.ptp(ys), 1)
    ink = cv2.resize(canvas[ys.min():ys.max() + 1, xs.min():xs.max() + 1], None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return ((ink > 60) & (ink < 200)).sum() / (ink < 128).sum()


def best(stem, places):
    """Undamaged copies first, then the cleanest."""
    return sorted(places, key=lambda i: (i in WORKS[stem][1], faded((stem, i)), i))


def split(text):
    """'構2樓' -> [('構', 2), ('樓', None)]"""
    return [(ch, int(n) if n else None) for ch, n in re.findall(r'([^\d\s])(\d*)', text)]


def by_hand(wanted, sources, count):
    """[(stem, place)] for STEM=字字 and for a phrase with --from."""
    found, absent = [], []
    for word in wanted:
        stem, given, text = word.partition('=')
        stems = [stem] if given else sources
        if not stems:
            raise SystemExit(f'{word}: write STEM={word}, or name the works with --from')
        for ch, n in split(text if given else word):
            # A whole copy in a later work is better than a damaged one in the first.
            having = sorted((s for s in stems if look_up(WORKS[s][0], ch)), key=lambda s: look_up(WORKS[s][0], ch)[0] in WORKS[s][1])
            if not having:
                absent.append(ch)
                continue
            places = look_up(WORKS[having[0]][0], ch)
            if n is not None and not 1 <= n <= len(places):
                raise SystemExit(f'{ch}{n}: {having[0]} has {len(places)} of them')
            found.append((having[0], places[n - 1:n] if n else places))
    for ch in dict.fromkeys(absent):
        have = [s for s in store.finished() if ch.translate(FORMS) in characters(s)[0]]
        print(f'{ch}: not there. Finished works that have it: {" ".join(have) or "none"}')
    for stem in WORKS:
        load(stem, {i for s, places in found if s == stem for i in places})
    return [(stem, i) for stem, places in found for i in best(stem, places)[:count]]


def placed_in(key, parts):
    """Characters that really have the component in that place, if the table knows any."""
    return TABLE.get(key) or parts[key][2]


def complements(base, sources, each, skipped, named):
    """[(component, note, section, [(stem, place)])] for everything that is missing or thin in base."""
    skip = {(stem if given else None, ch.translate(FORMS), n) for word in skipped
            for stem, given, text in [word.partition('=')] for ch, n in split(text if given else stem)}
    usable, parts = characters(base)[0], components()
    order = by_use(parts)
    gaps = [key for key in order if len(usable & parts[key][2]) <= THIN]
    useful = set().union(*(parts[key][2] for key in gaps)) - usable
    offers = {}         # character: (number of the work, stem, places of its undamaged copies)
    for turn, stem in enumerate(sources):
        work, damaged = WORKS[stem]
        for ch, places in work.items():
            folded = ch.translate(FORMS)
            whole = [i for n, i in enumerate((i for i in places if i not in damaged), 1)
                     if not any((s, folded, k) in skip for s in (stem, None) for k in (n, None))]
            if whole and folded in useful and folded not in named:
                offers.setdefault(folded, (turn, stem, whole))
        load(stem, {i for _, s, places in offers.values() if s == stem for i in places})
    chosen = {ch: (stem, best(stem, places)[0]) for ch, (_, stem, places) in offers.items()}
    softness = {ch: faded(one) for ch, one in chosen.items()}
    # A named character goes where the fewest others are to be had: 根 under 艮, not among the many with 木.
    home = {}
    for ch in named:
        fits = [key for key in gaps if ch in placed_in(key, parts)] or [key for key in order if ch in placed_in(key, parts)]
        if fits:
            home[ch] = min(fits, key=lambda key: len((usable | set(offers)) & placed_in(key, parts)))
        else:
            print(f'{ch}: has none of the components counted here; left out')
    groups, shown, empty = [], [], []
    for key in [key for key in order if key in gaps or key in home.values()]:
        component, note, members = parts[key]
        here = ''.join(sorted(usable & members))
        # Only what has the component in just that place: the hand-made groups also hold look-alikes (昔 with 日 on top, 系 with 糸 at the
        # left), which are good to have in the radical book but do not teach the component.
        placed = placed_in(key, parts)
        before = ''.join(ch for ch in shown if ch in placed)      # chosen for an earlier component and good for this one too
        rank = lambda ch: (ch not in COMMON, offers[ch][0], softness[ch])
        new = sorted((ch for ch in chosen if ch in placed and ch not in shown), key=rank)[:max(each - len(before), 0)] if key in gaps else []
        new += [ch for ch in named if home.get(ch) == key]
        before += ''.join(ch for ch in home if ch in placed and ch not in new and ch not in before)
        name = f'{key[0]} {component}'
        if not new and not before:
            empty.append(name)
            continue
        shown += new
        one_of = {**chosen, **named}
        by_work = [f'{SHORT[s]} {"".join(ch for ch in new if one_of[ch][0] == s)}' for s in WORKS if any(one_of[ch][0] == s for ch in new)]
        print('; '.join([f'{name}  has {here or "none"}'] + by_work + ([f'elsewhere {before}'] if before else [])))
        about = '　'.join([note] * bool(note) + [f'{SHORT[base]}有 {here}' if here else f'{SHORT[base]}無'] + [f'另見 {before}'] * bool(before))
        groups.append((component, about, SECTION[key[0]], [one_of[ch] for ch in new]))
    count = lambda have: sum(len(have & members) > THIN for *_, members in parts.values())
    print(f'\n{len(shown)} characters. Components with {THIN + 1} or more characters: {count(usable)} of {len(parts)} before, {count(usable | set(shown))} with these.')
    if empty:
        print('Not in these works:', '、'.join(empty))
    return groups


parser = argparse.ArgumentParser(usage=__doc__, add_help=False)
parser.add_argument('out')
parser.add_argument('wanted', nargs='*')
parser.add_argument('--from', nargs='+', default=[], dest='sources')
parser.add_argument('--fill')
parser.add_argument('--each', type=int, default=4)
parser.add_argument('--skip', nargs='+', default=[])
parser.add_argument('--also', nargs='+', default=[])
parser.add_argument('--copies', type=int, default=1)
parser.add_argument('--title', default='')
a = parser.parse_args()
if not a.out.endswith('.pdf') or bool(a.wanted) == bool(a.fill) or a.fill and not a.sources:
    parser.error('give OUT.pdf, then either characters or --fill STEM --from STEM ...')

if a.also and not a.fill or any('=' not in w for w in a.also):
    parser.error('--also goes with --fill and takes STEM=字字')

stems = list(dict.fromkeys([w.partition('=')[0] for w in a.wanted if '=' in w] + a.sources + [w.partition('=')[0] for w in a.also]))
WORKS, LOADED = {stem: copies(stem) for stem in stems}, {}
SHORT = short(list(dict.fromkeys(stems + ([a.fill] if a.fill else []))))
named = {LOADED[one].ch.translate(FORMS): one for one in by_hand(a.also, [], 1)}
groups = complements(a.fill, a.sources, a.each, a.skip, named) if a.fill else []
chosen = [one for *_, items in groups for one in items] if a.fill else by_hand(a.wanted, a.sources, a.copies)
if not chosen:
    raise SystemExit('nothing to print')

drawn = {}
for stem, i in chosen:
    c = LOADED[stem, i]
    drawn[stem, i] = (c.canvas, c.crop, f'{page.show(c.ch)}{" *" if c.bad else ""}  {SHORT[stem]}')
unknown = page.missing(''.join(caption for *_, caption in drawn.values()))
if unknown:
    print(f'the label font cannot draw {unknown}; add them to SHOW in page.py')

used = [SHORT[s] for s in stems if any(s == stem for stem, _ in chosen)]
title = a.title or (f'{SHORT[a.fill]}補字（{"、".join(used)}）' if a.fill else f'選字（{"、".join(used)}）')
head = lambda number, total: f'{title}　{number + 1} / {total}'
if a.fill:
    pages, _ = page.grouped([(*about, [drawn[one] for one in items]) for *about, items in groups if items], 4, 43, 7, 4, 25,
                            lambda d, number, total: page.heading(d, (page.WIDTH + 4 * page.PRACTICE_SQUARE) // 2, head(number, total)), halves=True)
else:
    total = -(-len(chosen) // page.PRACTICE)
    pages = [lambda n=n: page.practice([drawn[one] for one in chosen[n * page.PRACTICE:(n + 1) * page.PRACTICE]], head(n, total)) for n in range(total)]
page.save(pages, a.out)
