"""harvard OUT.csv: list Harvard's Chinese rubbings and calligraphy, with Chinese titles, from the public LibraryCloud API.

About 5 minutes the first time; about 7,000 rubbings and 3,400 other records (December 2026). Finished pages are kept in
.harvard-cache/ in the workspace, so a broken run continues where it stopped; delete that folder to fetch everything afresh.

HOW TO GET AN IMAGE. Open the record's image link (image_links); the number in the address it leads to is the ID.
    https://ids.lib.harvard.edu/ids/iiif/ID/info.json                    size of the full scan
    https://ids.lib.harvard.edu/ids/iiif/ID/full/full/0/default.jpg      the whole sheet, at most 5,000 px
    https://ids.lib.harvard.edu/ids/iiif/ID/x,y,w,h/3600,/0/default.jpg  a part (x,y,w,h in px of the full scan): sharper
Records marked "restricted" need a Harvard login.

HOW IT FITS TOGETHER. The image records (source MH:VIA) hold the pictures but have pinyin titles. Most cite a HOLLIS number, and the
library's own record for that number has title, date and script in Chinese. This script joins the two. A title without a Chinese
record is left blank, not guessed from pinyin: many names share one spelling (two "Yuan Hui" here are not 元暉). One exception, marked
推定 in 題名依據: the very same pinyin title stands on another sheet that does have exactly one Chinese title.
About 1,000 library records are not in this API. Their titles can be read by opening the `catalogue` link in a browser. The data behind
those pages is closed to automated clients by robots.txt, so do not script it.

API TRAPS. A phrase in quotes finds nothing. At most 10,000 records a query, so split by genre. A HOLLIS number must be padded to
9 digits to be found.
"""
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

API = 'https://api.lib.harvard.edu/v2/items.json'
AGENT = {'User-Agent': 'Mozilla/5.0 (compatible; image-research/1.0)'}
CACHE = os.environ['CALLIGRAPHY_WORKSPACE'] + '/.harvard-cache'
AT_ONCE = 5          # requests at a time: be polite
PAGE = 250

as_list = lambda v: [] if v is None else v if isinstance(v, list) else [v]
unique = lambda values: list(dict.fromkeys(v for v in values if v))
chinese = lambda s: re.search('[\u3400-\u9fff\U00020000-\U0003ffff]', s)


def text(v):
    """The API gives a field as a string, or as an object with the string in #text."""
    return v.strip() if isinstance(v, str) else str(v.get('#text', '')).strip() if isinstance(v, dict) else ''


def get(**query):
    url = API + '?' + urllib.parse.urlencode(query)
    file = f'{CACHE}/{hashlib.sha1(url.encode()).hexdigest()}.json'
    if os.path.exists(file):
        return json.load(open(file))
    for attempt in range(4):
        try:
            data = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=90))
            break
        except Exception:
            if attempt == 3:
                raise
            time.sleep(4 * (attempt + 1))
    json.dump(data, open(file + '.part', 'w'))
    os.replace(file + '.part', file)
    return data


def records(data):
    return as_list((data.get('items') or {}).get('mods'))


def every(**query):
    total = get(**query, limit=1)['pagination']['numFound']
    page = lambda start: get(**query, limit=PAGE, start=start, sort='recordIdentifier')
    with ThreadPoolExecutor(AT_ONCE) as threads:
        found = [m for data in threads.map(page, range(0, total, PAGE)) for m in records(data)]
    print(query, 'catalogue says', total, 'received', len(found), flush=True)
    return found


def identifier(m):
    return next((text(i) for r in as_list(m.get('recordInfo')) for i in as_list(r.get('recordIdentifier')) if text(i)), '')


def library_number(m):
    i = identifier(m)      # library records are filed as 99 + HOLLIS number + 0203941
    return i[2:11] if len(i) == 18 and i.startswith('99') else i


def cited_number(m):
    s = json.dumps(m)
    found = re.search(r'aleph/0*(\d{6,9})', s) or re.search(r'HOLLIS number:? *0*(\d{6,9})', s, re.I)
    return found[1].zfill(9) if found else ''


def titles(m):
    parts = ('nonSort', 'title', 'partNumber', 'partName')
    return [' '.join(filter(None, (text(t.get(p)) for p in parts))) for t in as_list(m.get('titleInfo')) if isinstance(t, dict)]


def notes(m):
    return [text(v) for v in as_list(m.get('abstract')) + as_list(m.get('note'))]


def dates(origins, kinds):
    return [text(d) for o in origins for k in kinds for d in as_list(o.get(k))]


def in_chinese(m):
    """What the library's own record says in Chinese."""
    names = [t for t in titles(m) if chinese(t)]
    origins = as_list(m.get('originInfo'))
    remarks = [n for n in notes(m) if chinese(n)]
    scripts = [s for n in remarks for s in re.findall('(?:行草|小楷|八分|行楷|魏碑|正|楷|隸|篆|行|草)書', n)]
    places = [text(p.get('placeTerm')) for o in origins for p in as_list(o.get('place')) if isinstance(p, dict)]
    return dict(title=names[0] if names else '', other=' | '.join(unique(names[1:])),
                date=' '.join(unique(d for d in dates(origins, ('dateIssued', 'dateCreated', 'dateOther')) if chinese(d))),
                script=' '.join(unique(scripts)), place=' '.join(unique(p for p in places if chinese(p))), note=' '.join(remarks)[:300])


def row(m, library):
    everything = json.dumps(m, ensure_ascii=False)
    number = cited_number(m)
    zh = in_chinese(library[number]) if number in library else dict.fromkeys(('title', 'other', 'date', 'script', 'place', 'note'), '')
    names = titles(m)
    own = [t for t in names if chinese(t)]
    title = zh['title'] or (own[0] if own else '')
    remarks = ' '.join(notes(m))
    stone = re.search(r'Stele date: *(.{4,200}?\(\d{2,4}[^)]*\)|.{4,200}?)(?:\.? General note|\.? Historical|\.? Citation|\.? *$)', remarks)
    stone = stone[1] if stone else ''
    year = re.search(r'[\[（(]\D{0,4}(\d{3,4})\D{0,3}[\]）)]', zh['date']) or re.search(r'\((\d{2,4})\)', stone)
    images = sorted(set(re.findall(r'https?://nrs\.harvard\.edu/urn-3:[\w:.\-]+', everything)))
    access = sorted(set(re.findall(r'"@note": "((?:un)?restricted)"', everything)))
    origin = (as_list(m.get('originInfo')) or [{}])[0]
    people = ['; '.join(filter(None, map(text, as_list(n.get('namePart'))))) for n in as_list(m.get('name')) if isinstance(n, dict)]
    return {
        '中文題名': title, '題名依據': '館藏記錄' if title else '', '年': year[1] if year else '',
        '中文別名': zh['other'] or ' | '.join(own[1:]), '年代': zh['date'], '書體': zh['script'], '地點': zh['place'],
        'title': names[0] if names else '', 'other_titles': ' | '.join(t for t in names[1:] if not chinese(t)),
        'genre': '; '.join(unique(map(text, as_list(m.get('genre'))))), 'stone_date': stone,
        'object_date': '; '.join(unique(dates([origin], ('dateOther', 'dateCreated')))),
        'size': '; '.join(unique(text(e) for p in as_list(m.get('physicalDescription')) for e in as_list(p.get('extent')))),
        'names': ' | '.join(people), 'access': '/'.join(access) or 'no image', 'images': len(images), 'image_links': ' '.join(images[:6]),
        'hollis': number, 'catalogue': f'https://id.lib.harvard.edu/alma/99{number}0203941/catalog' if number else '',
        '說明': zh['note'], 'description': remarks[:500]}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    os.makedirs(CACHE, exist_ok=True)
    pictured, library = {}, {}
    for genre in ('rubbings', 'calligraphy'):
        for m in every(source='MH:VIA', genre=genre):
            pictured.setdefault(identifier(m) or json.dumps(m), m)
    for query in (dict(relatedItem='Harvard Yenching Library Chinese rubbings digitization project'),
                  dict(genre='art original', language='Chinese'), dict(source='MH:ALMA', genre='rubbings')):
        for m in every(**query):
            library[library_number(m)] = m
    wanted = sorted({cited_number(m) for m in pictured.values()} - {''} - set(library))
    print(len(pictured), 'image records; looking up', len(wanted), 'more library records')
    batches = [wanted[i:i + 25] for i in range(0, len(wanted), 25)]
    with ThreadPoolExecutor(AT_ONCE) as threads:
        for data in threads.map(lambda b: get(q=' OR '.join(b), limit=100), batches):
            for m in records(data):
                library[library_number(m)] = m

    rows = [row(m, library) for m in pictured.values()]
    same = {}
    for r in rows:
        if r['中文題名']:
            same.setdefault(r['title'].lower(), set()).add(r['中文題名'])
    for r in rows:
        named = same.get(r['title'].lower(), ())
        if not r['中文題名'] and len(named) == 1:
            r['中文題名'], r['題名依據'] = next(iter(named)), '推定（與另一張同名）'
    rows.sort(key=lambda r: ('rubbing' not in r['genre'], not r['中文題名'], r['title'].lower()))
    with open(sys.argv[1], 'w', newline='', encoding='utf-8-sig') as file:     # -sig so that spreadsheets show Chinese correctly
        writer = csv.DictWriter(file, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    rubbings = [r for r in rows if 'rubbing' in r['genre']]
    print(len(rows), 'rows;', len(rubbings), 'rubbings,', sum(bool(r['中文題名']) for r in rubbings), 'of them with a Chinese title')
