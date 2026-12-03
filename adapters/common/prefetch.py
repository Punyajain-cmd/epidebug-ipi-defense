"""Download the public MiniLM encoder (used by the model and the v16 layer) into the local HF cache.

Run once with network access:  python -m adapters.common.prefetch
Afterwards everything runs offline (HF_HUB_OFFLINE=1). No account or token is needed.
"""
import os

os.environ["HF_HUB_OFFLINE"] = "0"
from transformers import AutoModel, AutoTokenizer  # noqa: E402

NAME = "sentence-transformers/all-MiniLM-L6-v2"
if __name__ == "__main__":
    AutoTokenizer.from_pretrained(NAME)
    AutoModel.from_pretrained(NAME)
    print("cached", NAME)
