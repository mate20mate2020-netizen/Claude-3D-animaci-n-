"""classroom_festival: the classroom with "FESTIVAL ¿QUIÉN CANTA?" on the board (seats as in classroom)."""
import importlib.util
import os

import sets_school as K

_sp = importlib.util.spec_from_file_location("setlib_classroom_base", os.path.join(os.path.dirname(os.path.abspath(__file__)), "classroom.py"))
_c = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_c)


def build(rng, lk):
    old = K.text
    K.text = lambda body, *a, **k: old("FESTIVAL" if body == "EXAMEN FINAL" else body, *a, **k)
    try:
        _c.build(rng, lk)
    finally:
        K.text = old
