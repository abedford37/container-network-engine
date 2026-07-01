import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from container_engine import generate, evaluate
from container_engine.demand import required_table
from container_engine.optimize import schedule

def test_partition_no_duplicates():
    d = generate()
    req = required_table(d["demand"])
    r = schedule(d, req, "greedy")
    assigned = {a["container"] for a in r.assignments}
    deferred = {x["container"] for x in r.deferred}
    total = set(d["containers"].container_id)
    assert assigned.isdisjoint(deferred)
    assert assigned | deferred == total

def test_daily_capacity_respected():
    d = generate()
    req = required_table(d["demand"])
    r = schedule(d, req, "greedy")
    per_day = {}
    for a in r.assignments:
        per_day[a["day"]] = per_day.get(a["day"], 0) + 1
    assert all(v <= d["capacity"] for v in per_day.values())

def test_eta_respected():
    d = generate()
    req = required_table(d["demand"])
    eta = dict(zip(d["containers"].container_id, d["containers"].eta_day))
    r = schedule(d, req, "greedy")
    assert all(a["day"] >= eta[a["container"]] for a in r.assignments)

def test_coverage_never_exceeds_required():
    d = generate()
    req = required_table(d["demand"])
    r = schedule(d, req, "greedy")
    assert all(v >= -1e-9 for v in r.remaining.values())

def test_greedy_beats_or_matches_fifo():
    d = generate()
    comp = evaluate(d)
    assert comp.loc["greedy", "coverage_rate"] >= comp.loc["fifo", "coverage_rate"]

def test_never_unload_after_deadline():
    d = generate()
    req = required_table(d["demand"])
    dl = dict(zip(d["containers"].container_id, d["containers"].deadline))
    r = schedule(d, req, "greedy")
    assert all(a["day"] <= dl[a["container"]] for a in r.assignments)

def test_greedy_meets_deadlines_when_feasible():
    # first-come achieves zero violations on the demo, so the instance is feasible;
    # the EDF layer must let greedy meet every deadline too.
    d = generate()
    req = required_table(d["demand"])
    assert len(schedule(d, req, "greedy").violations) == 0

def test_demurrage_nonnegative_and_tracked():
    d = generate()
    req = required_table(d["demand"])
    r = schedule(d, req, "greedy")
    assert r.demurrage_cost >= 0
    assert all("demurrage" in a for a in r.assignments)
