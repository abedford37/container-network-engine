import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from container_engine.nodes import DEFAULT_FORWARD
from container_engine.assign_home import assign_home

def test_small_parcel_goes_to_A():
    assert assign_home({"size": "small", "parcel": True}, DEFAULT_FORWARD) == "FWD-A"

def test_large_nonparcel_goes_to_B():
    assert assign_home({"size": "large", "parcel": False}, DEFAULT_FORWARD) == "FWD-B"
