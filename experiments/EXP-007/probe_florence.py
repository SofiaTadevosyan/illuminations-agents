"""Probe (dev image only): load microsoft/Florence-2-base on CPU and compare the two grounding tasks
(<CAPTION_TO_PHRASE_GROUNDING> vs <OPEN_VOCABULARY_DETECTION>) on time and raw output.
  uv run --extra vlm python experiments/EXP-007/probe_florence.py data/images/LSU1/LSU1_0130.jpg
"""
import sys, time
from pathlib import Path
from unittest.mock import patch
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MID = "microsoft/Florence-2-base"
assert MID in yaml.safe_load((ROOT / "configs/models.yaml").read_text())["families"]["vlm"]["allowed"]

import torch
from transformers import AutoModelForCausalLM, AutoProcessor
from transformers.dynamic_module_utils import get_imports


def no_flash(f):  # remote code lists flash_attn as an import; it is not used on CPU
    return [i for i in get_imports(f) if i != "flash_attn"]


t0 = time.perf_counter()
with patch("transformers.dynamic_module_utils.get_imports", no_flash):
    model = AutoModelForCausalLM.from_pretrained(MID, trust_remote_code=True, torch_dtype=torch.float32,
                                                 attn_implementation="eager").eval()
proc = AutoProcessor.from_pretrained(MID, trust_remote_code=True)
print(f"load {time.perf_counter()-t0:.1f}s")
img = Image.open(ROOT / sys.argv[1]).convert("RGB")


def run(task, text, beams=3):
    t = time.perf_counter()
    inp = proc(text=task + text, images=img, return_tensors="pt")
    with torch.inference_mode():
        ids = model.generate(input_ids=inp["input_ids"], pixel_values=inp["pixel_values"],
                             max_new_tokens=256, num_beams=beams, do_sample=False)
    raw = proc.batch_decode(ids, skip_special_tokens=False)[0]
    out = proc.post_process_generation(raw, task=task, image_size=img.size)
    print(f"beams={beams} {task} {text!r} {time.perf_counter()-t:.1f}s -> {out}")


CAP = "donkey. horse. bird. animal. tree. plant. flower. building. column. arch. architecture."
for b in (1, 3):
    run("<CAPTION_TO_PHRASE_GROUNDING>", CAP, b)
t = time.perf_counter()
with torch.inference_mode():
    model._encode_image(proc(text="<OD>", images=img, return_tensors="pt")["pixel_values"])
print(f"vision encoder only {time.perf_counter()-t:.1f}s")
