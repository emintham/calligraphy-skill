"""coverage STEM ...            what a finished work (or several together) lacks for practice, from chars/<STEM>.npz
coverage --text FILE ...     the same for a text alone, any file with the characters in it: to judge a work before spending days on it

Says how many different characters are usable (not damaged), which components and structures common in everyday characters are missing
or nearly missing, which of them are there but only damaged, and which other finished works in chars/ would fill the gaps.

"Common" means the 2,600 or so characters taught in Hong Kong primary schools, in traditional forms; "first" those of the first two years.
A component is listed if at least 8 of them share it. Components have the names and places of groups.py, so the report and the radical
book use the same words; components.txt (made by build_components.py) sorts the common characters into them.

It goes by the typed standard form. A stone may write a character differently (異體, 碑別字: 峯 for 峰, 扵 for 於), so a component reported
as present may look different there, or be missing: look at the characters named before telling anyone to rely on them.
"""
import os
import re
import sys

import store
from build_components import SAME
from groups import GROUPS

COMMON_FROM = 8      # common characters that must share a component before its absence is worth reporting
THIN = 2             # this many usable characters or fewer: hardly enough to learn a component from
PLACES = {'左旁': '左', '右旁': '右', '字頭': '上', '字底': '下', '包圍': '外'}
ENGLISH = {'左': 'left', '右': 'right', '上': 'top', '下': 'bottom', '外': 'around'}
STRUCTURES = {'左右': 'side by side', '上下': 'above and below', '外': 'enclosed', '獨': 'whole'}
# One character in two regional forms, of which the grade list has one and the works usually the other (it even has 咊 for 和).
FORMS = str.maketrans('咊衞温户羣恆峯悦税溼敍啟歎塡污着床綫裡麵爲説脱閲鋭', '和衛溫戶群恒峰悅稅濕敘啓嘆填汙著牀線裏麪為說脫閱銳')


def read_table():
    """The school years, and {(place, component): characters}."""
    years, table = {}, {}
    for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'components.txt'), encoding='utf-8'):
        if not line.startswith('#'):
            key, characters = line.rstrip('\n').split('\t')
            place, component = key.split(' ')
            if place == 'taught':
                years[int(component)] = characters.translate(FORMS)
            else:
                table[place, component] = set(characters.translate(FORMS))
    return years, table


YEARS, TABLE = read_table()
TAUGHT = {c: i for i, c in reversed(list(enumerate(''.join(YEARS[y] for y in sorted(YEARS)))))}     # character: when, for sorting
COMMON = set(TAUGHT)
FIRST = set(YEARS[1] + YEARS[2])


def names(parts, note):
    """A note for each part of a merged group: 車 馬, 車／馬旁 -> 車旁, 馬旁."""
    split = note.split('／')
    if len(split) != len(parts):
        return [note] * len(parts) if len(parts) == 1 else [''] * len(parts)
    ending = re.search('字?[旁頭底框部]$', note)
    return [n if not ending or n[-1] in '旁頭底框部蓋八' else n + ending[0] for n in split]


def components():
    """{(place, component): (note, characters)}, first those of groups.py, then other shapes that many common characters share."""
    out = {}
    for section, parts, note, characters in GROUPS:
        place = PLACES.get(section.split(' ')[0])
        parts = parts.split(' ')
        for part, called in zip(parts, names(parts, note.split(' ')[0])) if place else []:
            key = (place, SAME.get(part, part))
            found = set(TABLE.get(key, ()))
            if len(parts) == 1:      # sorted by hand, so it also has the characters whose structure the table sees differently
                found |= set(characters.translate(FORMS))
            out[key] = (part, called, found | out.get(key, ('', '', set()))[2])
    for key, characters in TABLE.items():
        single_stroke = re.match(r'[㇀-㇣一丨丶丿亅乚乙{]', key[1])
        if key not in out and key[0] in ENGLISH and key[1] != '其他' and not single_stroke:
            out[key] = (key[1], '', characters)
    return {key: value for key, value in out.items() if len(value[2] & COMMON) >= COMMON_FROM}


def characters(stem):
    """The different characters of a finished work in the forms used here: (usable, there only damaged)."""
    usable, damaged = set(), set()
    for c, bad in store.labels(stem):
        if c not in '〻□':      # a repeat mark; writing that could not be read
            (damaged if bad else usable).add(c.translate(FORMS))
    return usable, damaged - usable


def by_use(parts):
    """The components, those of most common characters first."""
    return sorted(parts, key=lambda key: -len(parts[key][2] & COMMON))


def structure(place):
    return set().union(*(v for (p, _), v in TABLE.items() if p in place))


def say(name, usable, damaged):
    parts = components()
    weight = lambda key: -len(parts[key][2] & COMMON)
    label = lambda key: f'{key[0]} {parts[key][0]}'
    order = by_use(parts)
    here = {key: usable & parts[key][2] for key in order}
    missing = [key for key in order if not here[key]]
    thin = [key for key in order if 0 < len(here[key]) <= THIN]
    print(f'# {name}\n')
    print(f'{len(usable)} different usable characters' + (f', {len(damaged)} more only damaged' if damaged else '') + '.')
    print(f'Of the {len(COMMON):,} common characters: {len(usable & COMMON)}. Of the {len(FIRST)} taught first: {len(usable & FIRST)}.')
    print(f'Of the {len(parts)} components that {COMMON_FROM} or more common characters share: {len(parts) - len(missing) - len(thin)} well covered '
          f'({THIN + 1} or more characters), {len(thin)} thin, {len(missing)} missing.\n')

    print('## Structure\n')
    for place, english in STRUCTURES.items():
        of = structure(place)
        share = lambda characters: f'{100 * len(characters & of) / max(len(characters), 1):.0f}%'
        print(f'- {place} {english}: {share(usable)} ({len(usable & of)} characters); in common characters {share(COMMON)}')

    print('\n## Missing components, most useful first\n')
    for key in missing:
        examples = ''.join(sorted(parts[key][2] & COMMON, key=TAUGHT.get)[:6])
        broken = ''.join(sorted(damaged & parts[key][2]))
        print(f'- {label(key)} {parts[key][1]} ({ENGLISH[key[0]]}; {-weight(key)} common characters: {examples})' + (f'. Here only damaged: {broken}' if broken else ''))
    if not missing:
        print('none')
    print('\n## Thin, one or two characters each\n')
    print('　'.join(f'{label(key)}: {"".join(sorted(here[key]))}' for key in thin) or 'none')
    return missing, thin, parts, label


def fill(gaps, parts, label, given):
    """Which other finished works have what is missing or thin here."""
    others = {stem: characters(stem)[0] for stem in store.finished() if stem not in given}
    if not others or not gaps:
        return
    print('\n## Other finished works that fill the gaps\n')
    # Shown for every work, not only the best: a work close in style is the better companion, even if another fills a few gaps more.
    alone = {stem: sum(len(have & parts[k][2]) > THIN for k in gaps) for stem, have in others.items()}
    print(f'Alone, of {len(gaps)} missing or thin: ' + ', '.join(f'{stem} {alone[stem]}' for stem in sorted(alone, key=alone.get, reverse=True) if alone[stem]))
    print('\nTogether, each counted for what the ones before it leave open:\n')
    left = list(gaps)
    while left and others:
        filled = {stem: [k for k in left if len(have & parts[k][2]) > THIN] for stem, have in others.items()}
        best = max(filled, key=lambda stem: len(filled[stem]))
        if not filled[best]:
            break
        print(f'- {best}: {len(filled[best])} of {len(left)}: ' + '、'.join(label(k) for k in filled[best]))
        left = [k for k in left if k not in filled[best]]
        del others[best]
    if left:
        print('- in none of them (three characters or more): ' + '、'.join(label(k) for k in left))


if __name__ == '__main__':
    given = [a for a in sys.argv[1:] if a != '--text']
    if not given:
        sys.exit(__doc__)
    usable, damaged = set(), set()
    if '--text' in sys.argv:
        for name in given:
            text = open(name, encoding='utf-8').read()
            text = re.sub('#.*', '', text) if name.endswith('.py') else text      # texts.py of a job
            usable |= {c.translate(FORMS) for c in text if '\u3400' <= c <= '\u9fff' or c > '\U00020000'}
    else:
        for name in given:
            here = characters(name)
            usable |= here[0]
            damaged |= here[1]
        damaged -= usable
    missing, thin, parts, label = say(' + '.join(os.path.basename(n) for n in given), usable, damaged)
    fill(missing + thin, parts, label, given)
    print('\nTo print the characters that fill the gaps: pick OUT.pdf --fill STEM --from STEM ... (pick.py)')
