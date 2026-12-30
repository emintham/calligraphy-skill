# Corrections of the automatic cuts. All numbers are read off the rulers of cut*.png: px of that panel drawn 1300 high.

# {panel: [centre of each column, right to left]}, where the automatic columns fail
COLUMNS = {}

# {(panel, column): {...}} with any of
#   'y': (top, bottom)            where the writing of this column begins and ends
#   'cut': {5: 420, 6: 510}       the cut above character 5 (counted from 0) is at 420
#   'gap': (300, 480)             the blank stretch at the / in the text
FIX = {}
