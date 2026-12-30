"""Rebuild the browser model in PyTorch and verify every learned weight."""
import json
from pathlib import Path
import subprocess

import torch
import torch.nn.functional as F


def predict(weights, config, ids):
    """Read a ticket and return one score for each possible food or name."""
    width = config["width"]
    heads = config["heads"]
    head_width = width // heads

    def attend(rows, source, name, causal):
        """Compare each query with visible keys and mix their values."""
        # First give each head a separate slice of each token's numbers.
        def split(table):
            """Move the head number to the first axis for parallel calculations."""
            return table.reshape(len(table), heads, head_width).transpose(0, 1)

        query = split(rows @ weights[name + " WQ"])
        key = split(source @ weights[name + " WK"])
        value = split(source @ weights[name + " WV"])
        scores = query @ key.transpose(1, 2) / head_width**0.5
        if causal:
            # Positions above the diagonal are in the future. Their share becomes zero.
            future = torch.ones_like(scores, dtype=torch.bool).triu(1)
            scores = scores.masked_fill(future, -torch.inf)
        shares = torch.softmax(scores, dim=-1)
        mixed = shares @ value
        joined = mixed.transpose(0, 1).reshape(len(rows), width)
        return joined @ weights[name + " WO"]

    def stack(side, tokens, memory=None):
        """Pass each embedding through the attention and feed-forward blocks."""
        rows = weights["Word"][tokens] + weights["Position"][:len(tokens)]
        for index in range(1, config["layers"] + 1):
            block = side + str(index)
            for kind in ["Self", "Cross", "Network"]:
                if kind == "Cross" and memory is None:
                    continue
                inputs = F.layer_norm(rows, (width,)) if config["pre"] else rows
                if kind == "Network":
                    # Apply the same two tables independently to every position.
                    wide = inputs @ weights[block + " Expand"]
                    output = torch.relu(wide) @ weights[block + " Compress"]
                else:
                    source = memory if kind == "Cross" else inputs
                    causal = side == "D" and kind == "Self"
                    output = attend(inputs, source, block + " " + kind, causal)
                rows = rows + output
                if not config["pre"]:
                    rows = F.layer_norm(rows, (width,))
        return rows

    if config["type"] == "Both":
        memory = stack("E", ids[:4])
        result = stack("D", ids[4:], memory)
    else:
        result = stack(config["type"][0], ids)
    return result[-1] @ weights["Output"]


def check(case):
    """Compare forward probabilities, loss, gradients and two optimizer updates."""
    def tensor(numbers):
        """Use the same double precision as JavaScript numbers."""
        return torch.tensor(numbers, dtype=torch.float64)

    weights = {key: tensor(rows).requires_grad_() for key, rows in case["weights"].items()}
    optimizer = getattr(torch.optim, case["optimizer"])(weights.values(), lr=0.003)
    for step in case["steps"]:
        optimizer.zero_grad()
        scores = predict(weights, case["config"], step["ids"])
        probabilities = scores.softmax(dim=0)
        loss = -probabilities[step["target"]].log()
        torch.testing.assert_close(probabilities, tensor(step["probabilities"]))
        torch.testing.assert_close(loss, tensor(step["loss"]))
        loss.backward()
        for key, weight in weights.items():
            torch.testing.assert_close(weight.grad, tensor(step["gradients"][key]))
        optimizer.step()
        for key, weight in weights.items():
            torch.testing.assert_close(weight, tensor(step["updated"][key]))


if __name__ == "__main__":
    torch.set_num_threads(1)
    output = subprocess.check_output(["node", "reference.cjs"], cwd=Path(__file__).parent)
    for example in json.loads(output):
        check(example)
        print(example["config"]["type"], example["optimizer"], "passed")
