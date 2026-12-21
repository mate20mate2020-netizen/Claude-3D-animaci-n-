"""El Largo check: python bounce/run.py bounce/scenes/lgtest.py --fps 24 --sheet-only
One still per pose (POSES env: comma list, default all) next to a kid. SET=bedroom LOOK=room_night by default."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa

YAW = float(os.environ.get("YAW", -20))
POSES = os.environ.get("POSES", "walk,stand,reach,scream,happy,hug,sit:shake,lie").split(",")


def build():
    n = len(POSES)
    S = anim.Scene("lgtest", duration=n / 24, set_name=os.environ.get("SET", "bedroom"))
    S.look = os.environ.get("LOOK", "room_night")
    kid = S.actor("pacu", avatar="pacu", x=float(os.environ.get("KX", -4.5)), y=float(os.environ.get("KY", 2.0)), yaw=float(os.environ.get("KYAW", 20)))
    for k, pose in enumerate(POSES):
        t0, t1 = k / 24, (k + 1) / 24 - 1e-3
        vis = [[0.0, k == 0]] + ([[t0, True]] if k else []) + [[t1 + 1e-4, False]]
        keys = [(0.0, 1.5, 0.0, YAW, 0.0, 0.0), (S.duration + 0.1, 1.5, 0.0, YAW, 0.0, 0.0)]
        S.props.append(dict(kind="turkey", pos=(1.5, 0.0, 0.0), yaw=YAW, scale=1.0, path=keys, style="largo:" + pose,
                            vis=vis))
    box = dict(pos=(0.0, 0.5, 0.0), size=(8.0, 4.0, 10.5))
    for k in range(n):
        C.shot(S, k / 24, box, size="medium", height="chest", az=0, move="hold")
    return S
