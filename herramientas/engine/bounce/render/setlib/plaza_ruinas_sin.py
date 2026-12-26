"""plaza_ruinas con la casa amarilla sacada: la pone el tramo, rompiéndose."""
import importlib.util
import os

import pueblo_kit as PK


def build(rng, lk):
    sp = importlib.util.spec_from_file_location("setlib_ruinas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "plaza_ruinas.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    PK.CASA_SANA = "sin"
    m.build(rng, lk)
