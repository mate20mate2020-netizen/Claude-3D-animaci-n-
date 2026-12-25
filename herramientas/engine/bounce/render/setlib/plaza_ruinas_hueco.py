"""plaza_ruinas_vecino después de que Pacu atraviesa la casa."""
import importlib.util
import os


def build(rng, lk):
    sp = importlib.util.spec_from_file_location("setlib_vecino", os.path.join(os.path.dirname(os.path.abspath(__file__)), "plaza_ruinas_vecino.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    m.ROTA = True
    m.build(rng, lk)
