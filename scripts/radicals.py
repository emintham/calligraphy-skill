"""radicals OUT.pdf STEM STEM ...: the characters of several works in one book, grouped by the component you see (groups.py).

The works appear in the order given; keep other scripts (隸書 among 楷書) last, so that they close each character's row. Of two
versions of one work give only the better one. Each work's `label` is printed under its squares and its `note` goes on the index
page; both come from job.py by way of chars/. Damaged characters are left out.
"""
import sys

import page
import store
from groups import GROUPS
from page import font, mm

if len(sys.argv) < 3:
    sys.exit(__doc__)
out, *stems = sys.argv[1:]
COPIES = 2           # of one character from one work, so that 之 or 太 does not swamp its group

pool, seen, labels, notes = {}, set(), [], []
for stem in stems:
    names, characters = store.read(stem)
    label = names['label'] or stem[0]
    if label in labels:
        sys.exit(f'{stem}: the label {label} is already used by another work')
    labels.append(label)
    notes.append(f'{label}＝{names["note"] or names["title"] or stem}')
    for c in characters:
        if c.ch not in '〻□':      # a repeat mark; writing that could not be read
            seen.add(c.ch)
            if not c.bad:
                pool.setdefault(c.ch, []).append((label, c))

grouped = set(''.join(g[3] for g in GROUPS))
rest = ''.join(sorted(seen - grouped))
groups = [(section.split(' ')[0], part, note.split(' ')[0], characters) for section, part, note, characters in GROUPS]
if rest:             # shown, not dropped: nobody would notice a character that is simply missing
    print(f'no group in groups.py yet, shown at the end: {rest}')
    groups.append(('未分', '？', '尚未歸類', rest))

groups_shown = []
for section, part, note, characters in groups:
    items = []
    for ch in dict.fromkeys(characters):
        for label in labels:
            items += [(c.canvas, c.crop, f'{page.show(ch)}  {label}') for used, c in pool.get(ch, []) if used == label][:COPIES]
    if items:
        groups_shown.append((part, note, section, items))

pages, starts = page.grouped(groups_shown, 6, 29.5, 5.5, 3.2, 16, lambda d, number, total: d.text(
    (page.WIDTH // 2, mm(287)), str(number + 1), font=font(3.2), fill=120, anchor='mm'))
contents = [(section, part, note, start) for (part, note, section, _), start in zip(groups_shown, starts)]
WIDE = 2 * mm(29.5)         # a column of the index: two squares of the pages after it
LEFT = (page.WIDTH - 3 * WIDE) // 2


def index_pages():
    """As many as needed: which work each label stands for, then every group with its page, three columns a page."""
    _, d = page.new()
    lines = ['']
    for note in notes:
        longer = lines[-1] + ('　　' if lines[-1] else '') + note
        if d.textlength(longer, font=font(3.6)) > 3 * WIDE and lines[-1]:
            lines.append(note)
        else:
            lines[-1] = longer
    start = mm(25.5 + 4.5 * len(lines) + 2)
    layout, column, y, last = [[]], 0, start, None
    for section, part, note, at in contents:
        if y > mm(278):
            column, y = column + 1, start
        if column == 3:
            layout.append([])
            column, last = 0, None
        if section != last:
            layout[-1].append(('section', column, y + mm(1), section))
            y += mm(6)
            last = section
        layout[-1].append(('group', column, y, part, note, at))
        y += mm(4.5)

    def draw_index(entries):
        sheet, d = page.new()
        d.text((LEFT, mm(20)), '偏旁部首', font=font(8, page.BOLD), fill=0, anchor='ls')
        for i, line in enumerate(lines):
            d.text((LEFT, mm(25.5 + 4.5 * i)), line, font=font(3.6), fill=70, anchor='ls')
        for kind, column, y, *what in entries:
            x = LEFT + column * WIDE
            if kind == 'section':
                d.text((x, y), what[0], font=font(3.8, page.BOLD), fill=0, anchor='ls')
            else:
                d.text((x, y), what[0], font=font(4.2), fill=0, anchor='ls')
                d.text((x + mm(17), y), what[1], font=font(3), fill=90, anchor='ls')
                d.text((x + WIDE - mm(6), y), str(what[2]), font=font(3.4), fill=0, anchor='rs')
        return sheet
    return [lambda e=entries: draw_index(e) for entries in layout]


lost = ''.join(sorted(seen - set(pool)))
print(sum(len(items) for *_, items in groups_shown), 'squares. Only damaged copies, not shown:', lost or 'none')
page.save(index_pages() + pages, out)
