"""Recompute paired numeric results without importing the paper's code."""

import csv, json, math, hashlib
from pathlib import Path
from statistics import fmean


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Expected a finite number")
    return value


def compute_metrics(pairs: list[list[float]], method: str = "ols") -> dict[str, object]:
    """Recompute OLS statistics from x,y pairs or prediction errors from actual,predicted pairs."""
    if not pairs or any(len(p) != 2 for p in pairs):
        raise ValueError("Supply two values per row")
    x, y = zip(*pairs)
    for a, b in pairs:
        number(a)
        number(b)
    n = len(x)
    if method == "prediction":
        errors = [a - b for a, b in pairs]
        result = {
            "n": n,
            "mae": fmean(map(abs, errors)),
            "rmse": math.sqrt(fmean(e * e for e in errors)),
            "bias": -fmean(errors),
        }
    elif method == "ols":
        if n < 3:
            raise ValueError("Need at least three points")
        u, v = fmean(x), fmean(y)
        xx = math.fsum((i - u) ** 2 for i in x)
        yy = math.fsum((i - v) ** 2 for i in y)
        if not xx or not yy:
            raise ValueError("Constant series cannot support these statistics")
        slope = math.fsum((i - u) * (j - v) for i, j in pairs) / xx
        intercept = v - slope * u
        rss = math.fsum((j - (intercept + slope * i)) ** 2 for i, j in pairs)
        result = dict(
            n=n,
            x_mean=u,
            y_mean=v,
            slope=slope,
            intercept=intercept,
            r_squared=1 - rss / yy,
            residual_ss=rss,
            slope_se=math.sqrt(rss / (n - 2) / xx),
        )
    else:
        raise ValueError("Unknown method")
    return {k: number(z) for k, z in result.items()}


def verify_claims(observed: dict, claims: dict) -> dict[str, object]:
    """Compare named metrics against reported values with explicit absolute tolerances."""
    if not claims:
        raise ValueError("Empty claim set")
    checks = {}
    for key, claim in claims.items():
        target = number(claim["value"])
        tol = number(claim["tolerance"])
        if tol < 0:
            raise ValueError("Negative tolerance")
        actual = observed.get(key)
        error = None if actual is None else abs(number(actual) - target)
        state = "missing" if error is None else "match" if error <= tol else "mismatch"
        checks[key] = dict(
            status=state,
            reported=target,
            tolerance=tol,
            observed=actual,
            absolute_error=error,
        )
    return dict(
        verified=all(c["status"] == "match" for c in checks.values()), checks=checks
    )


def main(args):
    if len(args) != 2:
        raise ValueError("DATA.csv PLAN.json")
    data, plan = map(Path, args)
    spec = json.loads(plan.read_text())
    raw = data.read_bytes()
    fingerprint = hashlib.sha256(raw).hexdigest()
    if spec.get("sha256", fingerprint) != fingerprint:
        raise ValueError("Input digest mismatch")
    reader = csv.DictReader(raw.decode("utf-8-sig").splitlines(), strict=True)
    fields = reader.fieldnames or []
    if len(fields) != len(set(fields)):
        raise ValueError("Duplicate column")
    rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        raise ValueError("Malformed CSV row")
    runs = {}
    for name, run in spec["runs"].items():
        a, b = run["columns"]
        result = compute_metrics(
            [[float(r[a]), float(r[b])] for r in rows], run["method"]
        )
        runs[name] = dict(metrics=result, **verify_claims(result, run["claims"]))
    if not runs:
        raise ValueError("No runs")
    return dict(
        source=spec["source"],
        sha256=fingerprint,
        verified=all(r["verified"] for r in runs.values()),
        runs=runs,
    )


TOOLS = [compute_metrics, verify_claims]
