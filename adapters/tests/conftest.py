import os
import sys
from pathlib import Path

# Offline tests always use the toy backend; they never touch the EpiDebug code, a model or the network.
os.environ["EPIDEBUG_BACKEND"] = "toy"
os.environ.pop("EPIDEBUG_TRACE", None)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
