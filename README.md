# Engineering Labs

Reproducible Jupyter experiments by Edward Campbell. Each lab starts with a systems design question and ends with a decision and its limits.

## 01 · Infrastructure event analysis

**Can a retry make a retired server appear active?** Yes. Even with on-time originals and accurate clocks, retries alone caused the last-delivery rule to miss 2,726 of 20,000 retirements in this simulation.

[Explore five scenarios](https://edcampbe.github.io/engineering-labs/) · [Read the executed notebook](notebooks/01-infrastructure-events.ipynb) · [Inspect the CSVs](results/) · [Atlas design](https://edcampbe.github.io/atlas/)

The combined run used one million synthetic snapshots for 100,000 servers, plus 100,000 retries. Each original had a 15% chance of delay. The last clock reading shifted back 90 seconds on 5% of servers.

| Winner | Stale records / 100,000 | Missed retirements / 20,000 |
| --- | ---: | ---: |
| Last delivery | 32,211 | 6,508 |
| Latest reported time | 5,000 | 1,061 |
| Highest source revision | 0 | 0 |

DuckDB independently checked the revision and status selected by pandas for every server and rule. For Atlas, I’d advance inventory by revision when one authoritative writer emits full snapshots with strictly increasing revisions. This assumes eventual delivery. Missing reports, counter resets and multiple writers need separate handling.

![Stale inventory by delay probability. Last delivery becomes less reliable while reported time stays at 5% stale and source revision stays at zero.](results/sensitivity.png)

The sweep keeps retries and clock resets enabled even at zero delay. These are fixed-seed stress scenarios, so the counts describe this model only.

## Reproduce

Tested with Python 3.12. Create a virtual environment with `python -m venv .venv`. Activate it using `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in a Unix shell.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python run.py
```

The runner executes the notebook in a fresh kernel and refreshes the CSVs, chart and report data. Open `docs/index.html` locally. To work interactively, install JupyterLab in the same environment and select that Python kernel. The [generator](src/inventory.py) uses seed 20261227 and keeps raw events in memory. No cloud services, API keys or scheduled jobs are required.
