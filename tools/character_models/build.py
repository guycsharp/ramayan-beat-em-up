"""Build characters:  python build.py rama ...   (no names = all)"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MODELS_OUT") or os.path.normpath(os.path.join(HERE, "..", "..", "assets", "models"))


def registry():
    import importlib
    import pkgutil
    import characters
    reg = {}
    for m in pkgutil.iter_modules(characters.__path__):
        if m.name.startswith("_"):
            continue
        mod = importlib.import_module("characters." + m.name)
        reg.update({k: v for k, v in vars(mod).items() if hasattr(v, "__code__") and getattr(v, "__module__", "") == mod.__name__ and not k.startswith("_") and v.__code__.co_argcount == 0})
    return reg


def build(name):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from kit.character import export
    t = time.time()
    c, clips, *weights = registry()[name]()
    info = export(c, name, clips, os.path.join(OUT, name + ".glb"), *weights)
    return f"{name}: {info['tris']} triangles, {len(c.rig.names)} bones, {len(clips)} animations, {time.time() - t:.0f}s"


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(registry())
    if len(names) == 1:
        print(build(names[0]))
    else:
        with ProcessPoolExecutor(min(12, len(names))) as ex:
            for r in ex.map(build, names):
                print(r, flush=True)
