"""Record two offline examples using Week 4's local Pythia checkpoint."""
import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

root = Path(__file__).resolve().parent
folder = root.parents[1] / "week4/day2/01_transformers_and_inference/models/pythia-14m"
tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True)
examples = []
with torch.inference_mode():
    for prompt in ["I am interested in machine", "I am repairing the machine"]:
        # The last position supplies one score for each possible next token.
        inputs = tokenizer(prompt, return_tensors="pt")
        scores = model(**inputs).logits[0, -1]
        chances, ids = scores.softmax(dim=0).topk(5)
        examples.append(dict(prompt=prompt, ids=inputs.input_ids[0].tolist(),
                             tokens=[tokenizer.decode([index]) for index in ids.tolist()],
                             probabilities=chances.tolist()))
(root / "pythia.js").write_text("const pythia = " + json.dumps(examples) + "\n", encoding="utf-8")
