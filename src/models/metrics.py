import numpy as np
from sklearn.metrics import (roc_auc_score, average_precision_score,
                             brier_score_loss, log_loss)


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def ece(y, p, bins=10):
    """Expected calibration error: average gap between predicted and actual rates."""
    y, p = np.asarray(y), np.asarray(p)
    idx = np.digitize(p, np.linspace(0, 1, bins + 1)[1:-1])
    total = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(y[m].mean() - p[m].mean())
    return total


def report(name, y, p):
    return {"model": name,
            "roc_auc": roc_auc_score(y, p),
            "pr_auc_churn": average_precision_score(y, p),
            "pr_auc_retained": average_precision_score(1 - y, 1 - p),
            "brier": brier_score_loss(y, p),
            "log_loss": log_loss(y, p),
            "ece": ece(y, p)}