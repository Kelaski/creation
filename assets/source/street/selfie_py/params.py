# The figure's numbers. Pixel pairs are in the reference camera's picture (cam.py); lengths in meters,
# angles in degrees; R and L are the figure's own right and left.
# --- body and pose (body.py)
HEIGHT = 1.83
MACRO = {'gender': 1.0, 'age': 0.42, 'muscle': 0.5, 'weight': 0.36, 'proportions': 0.5, 'height': 0.6, 'cupsize': 0.5, 'firmness': 0.5, 'race': {'asian': 0.0, 'caucasian': 1.0, 'african': 0.0}}
TARGETS = {'arms/measure-upperarm-length-incr': 0.45, 'arms/measure-lowerarm-length-incr': 0.35}
HIP = (0.012, 0.0, 0.022)
ANK_Z = 0.104
TOE = {'R': -38, 'L': 40}
WR_R = (361, 386, -0.275)
EL_R = (305, 437, -0.06)
WR_L = (546, 574, -0.105)
EL_L = (562, 500, 0.05)
CLAV = {'R': 0, 'L': 0}
HAND_R = (0.56, 0.01, 0.83)
HAND_L = (-0.3, -0.1, -1)
FING_L = [(1, (0, 8, 8), 0), (2, (8, 12, 8), 0), (3, (16, 20, 12), 0), (4, (22, 26, 14), 0), (5, (28, 28, 16), 0)]
KNEE = {'R': 0.12, 'L': -0.05}
EXTRA = {'mouth/mouth-upperlip-volume-decr': 0.7, 'mouth/mouth-lowerlip-volume-decr': 0.5, 'eyes/*eye-height2-decr': 0.35}
SCALE = 1.0337688
PHONE_C = (407, 315)
PHONE_D = 1.156
PHONE_W = 0.08
PHONE_H = 0.16
PHONE_T = 0.013
PHONE_ROLL = 0
TIPS = [(2, (416, 293), 0.007, {}), (3, (434, 308), 0.007, {}), (4, (435, 324), 0.007, {}), (5, (434, 340), 0.006, {}), (1, (380, 315), -0.012, {'sp': (-60, 60), 'fl': (-40, 60)})]
THUMB_BOW = (-1, -0.2, 0.5)
HAND_LA = (-0.85, -0.5, 0.1)
# --- cap, eyes, slides, shirt print and lettering
CAP = {'tilt': 7, 'rim': 0.036, 'gx': 0.008, 'gy': 0.013, 'gz': -0.012, 'bw': 1.12, 'bl': 0.07, 'droop': 0.03, 'pitch': 0.34}
EYE = {'r': 0.013, 'R': (383, 483), 'L': (588, 489)}
SL = {'v0': 0.5, 'v1': 0.75, 'midR': 0.42, 'midL': 0.58, 'tw': 0.1, 'th': 0.0125, 'ty': 0.01, 'nh': 0.022}
PRINT = [(668, 338), (835, 345), (803, 606), (658, 600)]
LET = {'x': (588, 834), 'bot': (658, 652, 670), 'top': (626, 578, 634)}
FONTB = ROOT + "assets/fonts/BarlowCondensed-Bold.ttf"
FONTM = ROOT + "assets/fonts/BarlowCondensed-SemiBold.ttf"
