"""living_grande_noche: el living grande de noche, con las luces prendidas."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("living_grande", os.path.join(os.path.dirname(os.path.abspath(__file__)), "living_grande.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def build(rng, lk):
    _m.build(rng, lk, True)
