import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from container_engine.demand import required_coverage

def test_median_equals_mean():
    assert abs(required_coverage(50, 15, 0.50) - 50) < 1e-6

def test_higher_service_level_requires_more():
    assert required_coverage(50, 15, 0.99) > required_coverage(50, 15, 0.90)

def test_never_negative():
    assert required_coverage(1, 100, 0.01) >= 0.0
