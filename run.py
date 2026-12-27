"""Run the entire notebook with this interpreter, from a clean kernel."""
import asyncio
import csv
import json
import os
from pathlib import Path

import nbformat
from nbclient import NotebookClient

if os.name == "nt":
    # ZeroMQ uses add_reader, which Windows' default Proactor loop lacks.
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

root = Path(__file__).resolve().parent
os.chdir(root)
path = root / "notebooks/01-infrastructure-events.ipynb"
nb = nbformat.read(path, as_version=4)
client = NotebookClient(nb, timeout=300, kernel_name="python3", record_timing=False)
client.execute()
nbformat.validate(nb)
nbformat.write(nb, path)
print("Executed and validated", path.name)


with (root / "results/controls.csv").open(newline="") as source:
    rows = list(csv.DictReader(source))
(root / "docs/data.js").write_text(
    "const results = " + json.dumps(rows, indent=2) + ";\n", encoding="utf-8"
)
