"""Regenerate every figure and number in docs/writeup.md (about 2 minutes).

    pip install numpy matplotlib
    python3 sim/make_figures.py
"""
import os, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for name in ("round1", "round2", "round3", "round4", "round5"):
    print(f"== {name}")
    runpy.run_path(os.path.join(HERE, name + ".py"), run_name="__main__")
