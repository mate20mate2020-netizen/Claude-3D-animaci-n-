"""gym_pueblo: el gimnasio de la escuela con el cartel que dice GIMNASIO."""
import importlib.util
import os

import sets_school as K

_s = importlib.util.spec_from_file_location("gym", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gym.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def build(rng, lk):
    t = K.text
    K.text = lambda s, *a, **k: t("GIMNASIO" if s == "FESTIVAL" else s, *a, **k)
    try:
        _m.build(rng, lk)
    finally:
        K.text = t
