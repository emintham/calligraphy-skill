# 靈飛經 (attributed to 鍾紹京, 738), the 43 surviving columns in ink, Metropolitan Museum of Art 1989.141.1. A complete, finished job.
# The photographs are public domain; fetch.sh downloads them. Characters are about 190 px high there. What each setting means: common.py.
#
# Boxes by hand: the leaves without their mounts, collectors' seals and the ruled lines at top and bottom.
S = '靈飛經-墨跡/source/'
SRC = [('m', S + '01_DP154062.jpg', (148, 327, 1648, 3618)),
       ('m', S + '02_DP154063.jpg', (179, 315, 1588, 3622)),
       ('m', S + '03_DP154064.jpg', (206, 335, 1623, 3620)),
       ('m', S + '04_DP154067.jpg', (248, 381, 1583, 3570)),
       ('m', S + '05_DP154069.jpg', (218, 335, 1595, 3620)),
       ('m', S + '06_DP154070.jpg', (250, 345, 1675, 3640)),
       ('m', S + '07_DP154058.jpg', (220, 372, 1651, 3608)),
       ('m', S + '08_DP154061.jpg', (231, 382, 1592, 3610)),
       ('m', S + '09_DP154071.jpg', (680, 270, 1539, 3694))]

WORKS = {
    'm': dict(
        title='靈飛經（墨跡本）', stem='靈飛經-墨跡', label='飛', note='靈飛經墨跡本，四十三行（傳鍾紹京，七三八年）',
        ink=True, whole=True, shrink=.62, canvas=.87, grain=30, cols=10,
        pages={     # faded ink: 行 at the head of the first column, and four more
            0: dict(boost=[(765, 25, 915, 165, 2.6), (575, 30, 724, 157, 1.6)]),
            1: dict(boost=[(30, 15, 190, 260, 1.5)]),
            7: dict(boost=[(662, 30, 844, 131, 1.4)])}),
}
