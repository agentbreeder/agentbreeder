"""CI's console-ui jobs together run every UI test exactly once."""

from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from ui import conftest as ui_conftest
from ui.shard import select_shard

CI = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci.yml"


def console_ui_job() -> dict:
    return yaml.safe_load(CI.read_text())["jobs"]["console-ui"]


@pytest.mark.parametrize("count", [0, 1, 3, 4, 10, 471])
def test_the_ci_shards_hold_every_test_exactly_once(count, monkeypatch):
    """Through the hook that pytest calls, with the shard names in ci.yml."""
    tests = [f"test-{n}" for n in range(count)]
    ran = []
    for name in console_ui_job()["strategy"]["matrix"]["shard"]:
        monkeypatch.setenv("AGENTBREEDER_UI_SHARD", name)
        items, deselected = list(tests), []
        hook = SimpleNamespace(pytest_deselected=lambda items, out=deselected: out.extend(items))
        ui_conftest.pytest_collection_modifyitems(SimpleNamespace(hook=hook), items)
        assert sorted(items + deselected) == sorted(tests)
        ran += items
    assert sorted(ran) == sorted(tests)


def test_each_ci_job_passes_its_shard_to_pytest():
    (step,) = [s for s in console_ui_job()["steps"] if "pytest tests/ui" in s.get("run", "")]
    assert step["env"]["AGENTBREEDER_UI_SHARD"] == "${{ matrix.shard }}"


def test_without_a_shard_every_test_runs(monkeypatch):
    monkeypatch.delenv("AGENTBREEDER_UI_SHARD", raising=False)
    items = ["a", "b"]
    ui_conftest.pytest_collection_modifyitems(None, items)
    assert items == ["a", "b"]


@pytest.mark.parametrize("bad", ["", "0/4", "5/4", "1", "1/0", "a/b", "1/4 ", "-1/4"])
def test_a_bad_shard_is_refused(bad):
    with pytest.raises(ValueError, match="AGENTBREEDER_UI_SHARD"):
        select_shard([1, 2], bad)
