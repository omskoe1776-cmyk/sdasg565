import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib'))
from sedan import *
reset()
M = car_mats(paint=(.62, .028, .012), paint2=(.018, .018, .02))
sedan('car_coupe', M, 'Герой: заднеприводное купе 80-х. База 2.54 м, радиус колеса 0.308 м.')
