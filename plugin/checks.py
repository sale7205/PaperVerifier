from pathlib import Path
import pytest
from engine import compute_metrics, verify_claims, main

SAMPLE = {"pairs": [[1, 2], [2, 4], [3, 6]]}
SECOND = {"observed": {"slope": 2}, "claims": {"slope": {"value": 2, "tolerance": 0}}}
EX = Path(__file__).resolve().parents[1] / "examples"


def benchmark():
    result = main([EX / "quartet.csv", EX / "plan.json"])
    assert result["verified"]
    metrics = {
        k: {
            key: round(r["metrics"][key], 6)
            for key in ["slope", "intercept", "r_squared"]
        }
        for k, r in result["runs"].items()
    }
    checks = sum(len(r["checks"]) for r in result["runs"].values())
    assert checks == 24
    negative = verify_claims(
        result["runs"]["1"]["metrics"], {"slope": {"value": 0.75, "tolerance": 0.001}}
    )
    assert not negative["verified"]
    return dict(
        matches=checks,
        coefficients=metrics,
        altered_claim_rejected=True,
        sha256=result["sha256"],
    )


def test_boundary():
    assert verify_claims({"x": 1.25}, {"x": {"value": 1, "tolerance": 0.25}})[
        "verified"
    ]


def test_missing():
    assert not verify_claims({}, SECOND["claims"])["verified"]


def test_predictions():
    r = compute_metrics([[1, 2], [2, 1]], "prediction")
    assert r == dict(n=2, mae=1, rmse=1, bias=0)


def test_invalid():
    for data in ([[1, 1], [1, 2], [1, 3]], [[1, 2], [2, 3], [3, float("nan")]]):
        with pytest.raises(ValueError):
            compute_metrics(data)


def test_digest(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("x,y\n1,2")
    with pytest.raises(ValueError, match="digest"):
        main([f, EX / "plan.json"])


def test_reported_ols_against_exact_line():
    result = compute_metrics([[0, 3], [1, 5], [2, 7], [3, 9]])
    assert (
        result["slope"] == 2 and result["intercept"] == 3 and result["r_squared"] == 1
    )
