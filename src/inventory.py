"""Single-source, full-snapshot inventory experiment. No external inputs."""

import numpy as np
import pandas as pd

SEED = 20261227
ASSETS = 100_000
VERSIONS = 10


def generate(n=ASSETS, seed=SEED):
    """Use independent draws so every scenario can reuse the very same population."""
    rng = np.random.default_rng(seed)
    size = n * VERSIONS
    asset = np.repeat(np.arange(n, dtype=np.int32), VERSIONS)
    revision = np.tile(np.arange(1, VERSIONS + 1, dtype=np.int8), n)
    retired = np.zeros(n, dtype=bool)
    retired[rng.choice(n, n // 5, replace=False)] = True
    reset = np.zeros(n, dtype=bool)
    reset[rng.choice(n, n // 20, replace=False)] = True
    sent = 60 * revision.astype(np.int32)
    return pd.DataFrame({
        "asset": asset, "revision": revision,
        "retired": retired[asset] & (revision == VERSIONS),
        "sent": sent,
        "observed": sent - 90 * (reset[asset] & (revision == VERSIONS)),
        "delay_draw": rng.random(size),
        "extra_delay": rng.integers(61, 241, size=size),
        "retry_draw": rng.permutation(size),
        "retry_delay": rng.integers(61, 181, size=size),
    })


def deliver(base, late_pct=15, retry_pct=10, reset=True):
    """Arrival time is transport metadata and is excluded from snapshot identity."""
    if not (0 <= late_pct <= 100 and 0 <= retry_pct <= 100):
        raise ValueError("Percentages must be in [0, 100]")
    frame = base[["asset", "revision", "retired", "observed"]].copy()
    if not reset:
        frame["observed"] = base["sent"]
    frame["arrival"] = base["sent"] + np.where(
        base["delay_draw"] < late_pct / 100, base["extra_delay"], 0
    )
    mask = base["retry_draw"] < len(base) * retry_pct // 100
    retries = frame.loc[mask].copy()
    retries["arrival"] += base.loc[mask, "retry_delay"]
    return pd.concat([frame, retries], ignore_index=True)


def select_latest(events, field):
    """Tie-break using later delivery, then later input row. Output sorted by asset."""
    keys = ["arrival"] if field == "arrival" else [field, "arrival"]
    order = np.lexsort(tuple(events[k].to_numpy() for k in reversed(keys)))
    last = events.iloc[order].drop_duplicates("asset", keep="last")
    return last.set_index("asset").sort_index()


def evaluate(events, truth):
    rows = []
    for method in ("arrival", "observed", "revision"):
        current = select_latest(events, method)
        assert current.index.equals(truth.index)
        stale = current.revision != truth.revision
        missed = truth.retired & ~current.retired
        rows.append({
            "rule": method,
            "stale_assets": int(stale.sum()),
            "missed_retirements": int(missed.sum()),
        })
    return pd.DataFrame(rows).set_index("rule")
