"""Shadow cast check: SET=gym python bounce/run.py bounce/scenes/sombratest.py --sheet-only"""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa


def build():
    S = anim.Scene("sombratest", duration=2 / 24, set_name=os.environ.get("SET", "gym"))
    for i, (n, f) in enumerate((("pacu", "happy"), ("pacu_sombra", "joy"), ("remy", "smug"), ("remy_sombra", "cry"),
                                ("remy_sombra_mini", "sob"), ("gary_sombra", "smug"))):
        a = S.actor(n, avatar=n, x=-7.5 + 3.0 * i, y=2.0, yaw=0)
        a.set_face(0.0, f) if hasattr(a, "set_face") else None
    box = dict(pos=(0.0, 2.0, 0.0), size=(17.0, 3.0, 5.5))
    C.shot(S, 0.0, box, size="medium", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, box, size="medium", height="chest", az=25, move="hold")
    return S
