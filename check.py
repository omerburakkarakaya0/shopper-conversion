import json
import pandas as pd
from analyze import ROOT, prepare, scores

x, y, tr, va, te = prepare()
assert "Revenue" not in x and "PageValues" not in x
assert len(set(tr) | set(va) | set(te)) == len(y)
report = json.loads((ROOT/"results.json").read_text(encoding="utf8"))
grid = pd.read_csv(ROOT/"validation.csv")
assert len(grid) == 99
assert grid.loc[grid.f1.idxmax(), "threshold"] == report["test"]["threshold"]
assert (grid.tp + grid.fp).is_monotonic_decreasing
for key in ("test", "default"):
    r = report[key]
    assert r["tp"] + r["fn"] == y.iloc[te].sum()
    assert r["tn"] + r["fp"] == len(te) - y.iloc[te].sum()
    assert abs(r["f1"] - 2*r["tp"]/(2*r["tp"]+r["fp"]+r["fn"])) < 1e-9
assert scores(y.iloc[te], y.iloc[te], .5)["f1"] == 1
print("OK")
