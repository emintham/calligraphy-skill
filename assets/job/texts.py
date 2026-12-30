# One string per panel (the panels listed by the step "panels"), columns from right to left with a space between, exactly as on the scan.
#   〻   repeat mark
#   □    there is a character, but it cannot be read (list it in bad.txt too)
#   　   (full-width space) an empty square of a gridded work
#   /    a gap in a column, blank or with lost characters; its place goes in cutfix.py
# Standard forms (蓋 for 盖): they are the labels, and the key for the radical book. The number of characters must be right, because the
# cutting relies on it. Leave out characters that are gone altogether; damaged ones stay in and are listed in bad.txt.
T = [
]
