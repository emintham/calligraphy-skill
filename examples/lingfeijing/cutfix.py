# Corrections of the automatic cuts; how to write them: assets/job/cutfix.py.
COLUMNS = {}
FIX = {
    (8, 2): {'y': (8, 513)},          # a speck far below the last character
    (7, 1): {'cut': {12: 915}},       # the cut took a stroke from the next character
}
