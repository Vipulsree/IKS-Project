"""Put the package on sys.path for the standalone experiment scripts."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
FIG = os.path.join(ROOT, "outputs", "figures")
AUD = os.path.join(ROOT, "outputs", "audio")
DAT = os.path.join(ROOT, "outputs", "data")
for _d in (FIG, AUD, DAT):
    os.makedirs(_d, exist_ok=True)
