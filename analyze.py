"""Satın alma sınıflandırması ve karar eşiği deneyi."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score, confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parent
CATS = ["Month", "OperatingSystems", "Browser", "Region", "TrafficType", "VisitorType", "Weekend"]


def prepare():
    data = pd.read_csv(ROOT / "sessions.csv")
    assert data.shape == (12330, 18) and not data.isna().any().any()
    y = data.Revenue.astype(int)
    x = data.drop(columns=["Revenue", "PageValues"])
    groups = pd.util.hash_pandas_object(x, index=False)
    folds = StratifiedGroupKFold(5, shuffle=True, random_state=42)
    parts = [idx for _, idx in folds.split(x, y, groups)]
    train, val, test = np.concatenate(parts[:3]), parts[3], parts[4]
    assert sum(groups.iloc[i].nunique() for i in (train, val, test)) == groups.nunique()
    return x, y, train, val, test


def scores(y, prob, threshold):
    tn, fp, fn, tp = map(int, confusion_matrix(y, prob >= threshold, labels=[0, 1]).ravel())
    return dict(threshold=threshold, tp=tp, fp=fp, fn=fn, tn=tn,
                precision=tp/max(tp+fp, 1), recall=tp/max(tp+fn, 1),
                f1=2*tp/max(2*tp+fp+fn, 1))


def run():
    x, y, tr, va, te = prepare()
    models = {
        "Sabit": DummyClassifier(strategy="prior"),
        "Lojistik": LogisticRegression(max_iter=1000),
        "Karar ağacı": DecisionTreeClassifier(max_depth=5, min_samples_leaf=30, random_state=42),
        "Boosting 7": HistGradientBoostingClassifier(max_leaf_nodes=7, random_state=42),
        "Boosting 15": HistGradientBoostingClassifier(max_leaf_nodes=15, random_state=42),
    }
    results = {}
    for name, model in models.items():
        prep = ColumnTransformer([
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATS),
            ("num", StandardScaler(), x.columns.difference(CATS).tolist())])
        pipe = make_pipeline(prep, model).fit(x.iloc[tr], y.iloc[tr])
        p = pipe.predict_proba(x.iloc[va])[:, 1]
        results[name] = (float(average_precision_score(y.iloc[va], p)), pipe, p)
    winner = max(results, key=lambda k: results[k][0])
    _, pipe, p = results[winner]
    grid = [scores(y.iloc[va], p, i/100) for i in range(1, 100)]
    best = max(grid, key=lambda r: r["f1"])["threshold"]
    imp = permutation_importance(pipe, x.iloc[va], y.iloc[va], scoring="average_precision",
                                 n_repeats=5, random_state=42)
    importance = pd.Series(imp.importances_mean, index=x.columns).nlargest(6)
    # Tüm seçimlerden sonra ayrılmış testi değerlendir.
    prob = pipe.predict_proba(x.iloc[te])[:, 1]
    report = dict(splits=[[len(i), int(y.iloc[i].sum())] for i in (tr, va, te)],
                  validation_ap={k: v[0] for k, v in results.items()}, winner=winner,
                  importance=importance.to_dict(), ap=float(average_precision_score(y.iloc[te], prob)),
                  auc=float(roc_auc_score(y.iloc[te], prob)), test=scores(y.iloc[te], prob, best),
                  default=scores(y.iloc[te], prob, .5))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    (ROOT/"results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    pd.DataFrame(grid).to_csv(ROOT/"validation.csv", index=False)
    template = (ROOT/"template.html").read_text(encoding="utf8")
    (ROOT/"demo.html").write_text(template.replace("GRID_DATA", json.dumps(grid)).replace(
        "BEST_INDEX", str(round(best*100)-1)).replace("MODEL_NAME", winner), encoding="utf8")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), layout="constrained")
    rates = y.iloc[tr].groupby(x.Month.iloc[tr]).mean().reindex(
        ["Feb","Mar","May","June","Jul","Aug","Sep","Oct","Nov","Dec"])
    for ax, series, title in zip(axes, [100*rates, importance.sort_values()],
            ["Eğitim • Aylara göre satın alma (%)", "Doğrulama • Sütun karışınca AP düşüşü"]):
        bars = ax.barh(series.index, series, color="#067c77")
        ax.bar_label(bars, fmt="%.3f" if ax is axes[1] else "%.1f", padding=5)
        ax.margins(x=.2)
        ax.spines[:].set_visible(False)
        ax.set_title(title, loc="left", fontweight="bold", pad=14)
        ax.set_xticks([])
    fig.savefig(ROOT/"analysis.png", dpi=150)


if __name__ == "__main__":
    run()
