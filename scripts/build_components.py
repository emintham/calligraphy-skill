"""build_components: make components.txt, the table coverage.py reads. Only needed to update it; run from anywhere with plain Python 3.

    python3 build_components.py Unihan_DictionaryLikeData.txt IDS.TXT > components.txt

Unihan_DictionaryLikeData.txt is in https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip (Unicode licence, see assets/unicode-license.txt):
its field kGradeLevel gives the primary school year in which a character is taught in Hong Kong, in traditional forms. It stands in for a
frequency list here, because the known frequency lists may not be passed on.
IDS.TXT is https://www.babelstone.co.uk/CJK/IDS.TXT by Andrew West: how each character is built (河 = ⿰氵可), free for any use.

A character counts for the component at its left, right, top, bottom or outside. If that component is itself built the same way, its own
outermost part counts too: 靈 = ⿱霝巫 and 霝 = ⿱雨..., so 靈 has 雨 at the top.
"""
import re
import sys

LEFT_RIGHT, TOP_BOTTOM, AROUND = '⿰⿲', '⿱⿳', '⿴⿵⿶⿷⿸⿹⿺⿼⿽'
ARITY = {**dict.fromkeys('⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻⿼⿽㇯', 2), **dict.fromkeys('⿲⿳', 3), **dict.fromkeys('〾⿾⿿', 1)}
# The same component under two codes, or in a form that only its place changes.
SAME = {'⺼': '月', '⺝': '月', '⺩': '王', '𤣩': '王', '⺮': '𥫗', '竹': '𥫗', '龵': '手', '⺶': '羊', '⺷': '羊', '𦍌': '羊', '⻗': '雨', '𧾷': '足', '⻊': '足',
        '飠': '食', '𩙿': '食', '釒': '金', '糹': '糸', '訁': '言', '牜': '牛', '⺧': '牛', '㣺': '心', '氺': '水', '⺌': '小', '⺍': '𭕄', '⺗': '心',
        '爫': '爪', '⺥': '爪', '覀': '西', '襾': '西', '⻖': '阝', '⻏': '阝', '⺡': '氵', '⺘': '扌', '⺖': '忄', '⻌': '辶', '⻍': '辶', '⻎': '辶',
        '⺾': '艹', '艸': '艹', '䒑': '艹', '⺀': '冫', '礻': '示', '衤': '衣', '⺬': '示', '𤴔': '疋', '𧘇': '衣', '户': '戶'}


def parse(ids):
    """'⿰氵可' -> ('⿰', '氵', '可'), nested."""
    tokens = re.findall(r'\{\d+\}|.', ids)

    def take():
        t = tokens.pop(0)
        return (t, *[take() for _ in range(ARITY[t])]) if t in ARITY else t
    return take()


def main(grades_file, ids_file):
    grades, tree = {}, {}
    for line in open(grades_file, encoding='utf-8'):
        if '\tkGradeLevel\t' in line:
            code, _, grade = line.split('\t')
            grades.setdefault(int(grade), []).append(chr(int(code[2:], 16)))
    for line in open(ids_file, encoding='utf-8-sig'):
        if not line.startswith('#') and line.strip():
            _, ch, *forms = line.rstrip('\r\n').split('\t')
            forms = [f for f in forms if f.startswith('^')]
            taiwan = [f for f in forms if re.search(r'\$\([^)]*[TH]', f)]      # traditional forms where regions differ
            if forms:
                tree[ch] = parse(re.match(r'\^(.*?)\$', (taiwan or forms)[0])[1])

    def opened(node):
        while isinstance(node, tuple) and node[0] == '〾':
            node = node[1]
        if isinstance(node, str) and isinstance(tree.get(node), tuple):
            return opened(tree[node]) if tree[node][0] == '〾' else tree[node]
        return node

    def chain(node, operators, side):
        """The part at one side, then the part at that side of it, and so on."""
        out = []
        while True:
            inner = opened(node)
            if not (isinstance(inner, tuple) and inner[0] in operators):
                return out
            node = inner[side]
            if isinstance(node, str):
                out.append(SAME.get(node, node))

    table = {}
    for ch in tree:
        if not '\u4e00' <= ch <= '\u9fff':
            continue
        node = opened(ch)
        operator = node[0] if isinstance(node, tuple) else ''
        if operator in LEFT_RIGHT and operator:
            found = [('左', c) for c in chain(ch, LEFT_RIGHT, 1)] + [('右', c) for c in chain(ch, LEFT_RIGHT, -1)]
        elif operator in TOP_BOTTOM and operator:
            found = [('上', c) for c in chain(ch, TOP_BOTTOM, 1)] + [('下', c) for c in chain(ch, TOP_BOTTOM, -1)]
        elif operator in AROUND and operator:
            found = [('外', c) for c in chain(ch, AROUND, 1)] or [('外', '其他')]
        else:
            found = [('獨', '獨')]
        for key in dict.fromkeys(found):
            table.setdefault(key, []).append(ch)
    # A component of a single character is no component worth a line, but the character still counts for its structure.
    for (place, component), characters in list(table.items()):
        if len(characters) == 1 and component != '其他':
            del table[place, component]
            table[place, '其他'] = list(dict.fromkeys(table.get((place, '其他'), []) + characters))
    print('# Made by build_components.py. taught = Hong Kong primary school year (Unihan kGradeLevel, © Unicode, Inc.); the other lines: place and')
    print('# component, then the characters U+4E00-9FFF built so (from the IDS data of Andrew West). 其他 = components that occur in one character only.')
    for grade in sorted(grades):
        print(f'taught {grade}', ''.join(grades[grade]), sep='\t')
    for (place, component), characters in sorted(table.items(), key=lambda i: ('左右上下外獨'.index(i[0][0]), -len(i[1]))):
        print(f'{place} {component}', ''.join(characters), sep='\t')


if __name__ == '__main__':
    main(*sys.argv[1:]) if len(sys.argv) == 3 else sys.exit(__doc__)
