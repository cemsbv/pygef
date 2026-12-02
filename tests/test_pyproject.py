import tomllib
from pathlib import Path

from packaging.requirements import Requirement
from packaging.version import Version

PYPROJECT = Path(__file__).parents[1] / "pyproject.toml"


def _polars(requirements: list[str]) -> Requirement:
    (req,) = [r for r in map(Requirement, requirements) if r.name == "polars"]
    return req


def test_polars_min_group_pins_lower_bound():
    """CI tests the polars lower bound via group `polars-min`; keep both in sync."""
    config = tomllib.loads(PYPROJECT.read_text())
    dep = _polars(config["project"]["dependencies"])
    pin = _polars(config["dependency-groups"]["polars-min"])
    (lower,) = [s.version for s in dep.specifier if s.operator == ">="]
    (pinned,) = [s.version for s in pin.specifier if s.operator == "=="]
    # Version compares "1" equal to "1.0.0"
    assert Version(pinned) == Version(lower)
