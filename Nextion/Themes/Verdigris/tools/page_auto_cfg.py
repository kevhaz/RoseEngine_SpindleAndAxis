"""Per-page settings for gen_auto.py: picture prefix, title, style and any hand-placed decoration."""
from page_kit import rosette, engraved
from gen_main import BRASS, RIM, ENGRAVE


def deco_rosette(cx, cy, R, **kw):
    return lambda s: rosette(s, cx, cy, R, **kw)


def deco_title(x, y, t, size=22):
    return lambda s: engraved(s, x, y, t, size, 1.5)


RUN, SETUP = 'run', 'setup'
PAGES = {
    'pageRec':        {'prefix': 'recip',   'title': 'Reciprocate', 'style': RUN},
    'pageRose':       {'prefix': 'rose',    'title': 'Rose', 'style': RUN,
                       'decor': [deco_rosette(470, 214, 24, k=7, d_profile=True, twist=0.09)]},
    'pageGrk':        {'prefix': 'greek',   'title': 'Greek Key', 'style': RUN},
    'pageProgram':    {'prefix': 'program', 'title': 'Program', 'style': RUN},
    'pageMore':       {'prefix': 'more',    'title': 'More (preferences)', 'style': SETUP},
    'pageSpindle':    {'prefix': 'spindle', 'title': 'Spindle preferences', 'style': SETUP},
    'pageZ':          {'prefix': 'zaxis',   'title': 'Z axis preferences', 'style': SETUP},
    'pageX':          {'prefix': 'xaxis',   'title': 'X axis preferences', 'style': SETUP},
    'pageAlternateX': {'prefix': 'altx',    'title': 'Alternate X preferences', 'style': SETUP},
    'pageMotor_3':    {'prefix': 'motor3',  'title': 'Motor 3 preferences', 'style': SETUP},
    'pageMotor_4':    {'prefix': 'motor4',  'title': 'Motor 4 preferences', 'style': SETUP},
    'pageLimits':     {'prefix': 'limits',  'title': 'Limits', 'style': SETUP},
    'pageReturns':    {'prefix': 'returns', 'title': 'Returns', 'style': SETUP},
    'pageBE':         {'prefix': 'be',      'title': 'Begin & End (B&E)', 'style': RUN},
    'pageIni':        {'prefix': 'ini',     'title': 'Settings file (Ini)', 'style': SETUP},
    'pageEEPROM':     {'prefix': 'eeprom',  'title': 'EEPROM table', 'style': SETUP},
    'pageFileList':   {'prefix': 'filelist','title': 'File list', 'style': SETUP},
    'pageError':      {'prefix': 'error',   'title': 'Error', 'style': SETUP},
}
