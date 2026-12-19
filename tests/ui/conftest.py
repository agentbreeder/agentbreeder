"""Console UI tests (Playwright, #816). Opt-in: AGENTBREEDER_UI_TEST=1 with the `ui` extra
installed and a browser available (`playwright install chromium`, or `--browser-channel chrome`).
CI runs them against the built wheel, split across jobs with AGENTBREEDER_UI_SHARD=K/N."""

from __future__ import annotations

import json
import os
import select
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from .shard import select_shard

if os.environ.get("AGENTBREEDER_UI_TEST") != "1":
    collect_ignore_glob = ["test_*.py"]
else:
    pytest.importorskip("playwright")

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"


def pytest_collection_modifyitems(config, items):
    spec = os.environ.get("AGENTBREEDER_UI_SHARD")
    if spec:
        kept = select_shard(items, spec)
        config.hook.pytest_deselected(items=[item for item in items if item not in kept])
        items[:] = kept


class Console:
    """A running console server (the installed package) driven by the fake CLI."""

    def __init__(self, process: subprocess.Popen, info: dict, state: Path):
        self.process = process
        self.origin = info["origin"]
        self.login = info["login"]
        self.password = info.get("password")  # None for a first-run console
        self.state = state

    def reset_password(self, password: str) -> None:
        """Replace the password from outside the server, as `up --reset-password` does."""
        self.process.stdin.write(f"reset {password}\n")
        self.process.stdin.flush()
        assert json.loads(self.process.stdout.readline()) == {"reset": True}

    def mint(self) -> str:
        """A new one-time sign-in link, as pressing Enter in `up`'s terminal gives."""
        self.process.stdin.write("mint\n")
        self.process.stdin.flush()
        return json.loads(self.process.stdout.readline())["login"]

    def restart(self) -> None:
        """Stop the server and start a new one on the same port: its sessions are gone, as when
        `agentbreeder up` is stopped and started again."""
        self.process.stdin.write("restart\n")
        self.process.stdin.flush()
        ready, _, _ = select.select([self.process.stdout], [], [], 30)
        assert ready, "the console did not restart within 30 seconds"
        assert json.loads(self.process.stdout.readline())["origin"] == self.origin

    def scenario(self, **answers) -> None:
        """Change the fake CLI's answers (before the console first reads them)."""
        (self.state / "scenario.json").write_text(json.dumps(answers))

    def project(self, name: str = "demo", fixture: str = "demo") -> Path:
        """A copy of a fixture project under the test's state directory."""
        target = self.state / "projects" / name
        if not target.exists():
            shutil.copytree(FIXTURES / "projects" / fixture, target)
        return target


@pytest.fixture
def console_env() -> dict[str, str]:
    """Extra environment for the console under test (a test module overrides this fixture),
    such as AGENTBREEDER_REGISTRY_PATH for a shared registry root."""
    return {}


@pytest.fixture
def console_args() -> list[str]:
    """Extra launcher arguments (`--first-run`: no password yet); a test module overrides it."""
    return []


@pytest.fixture
def console(tmp_path, console_env, console_args):
    state = tmp_path / "state"
    state.mkdir(mode=0o700)
    env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": str(tmp_path / "home"),
        "TMPDIR": str(tmp_path),
        "AGENTBREEDER_FAKE_DIR": str(state),
        **console_env,
    }
    process = subprocess.Popen(
        [sys.executable, "-I", str(HERE / "launcher.py"), str(state), *console_args],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env=env,
    )
    try:
        line = process.stdout.readline()
        if not line:
            raise RuntimeError(f"launcher exited with {process.wait(10)}")
        info = json.loads(line)
        if os.environ.get("AGENTBREEDER_UI_WHEEL") == "1":
            # CI: the server under test is the installed wheel, not the checkout.
            assert "site-packages" in Path(info["package"]).parts, info["package"]
        yield Console(process, info, state)
    finally:
        if process.stdin:
            process.stdin.close()
        try:
            process.wait(10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(5)


def sign_in(page, console, project: bool = True) -> None:
    """Open the one-time link; with `project`, add the fixture project from Home (which opens its
    Services screen)."""
    # #1047: a rare 30 s wait for Home under load, with the page still on the `#t=` link (the app
    # never booted), has not been reproduced since. If it comes back, say what failed to load.
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    seen: list[str] = []
    page.on("requestfailed", lambda r: seen.append(f"request failed: {r.url} ({r.failure})"))
    page.on("pageerror", lambda error: seen.append(f"page error: {error}"))
    page.goto(console.login)
    try:
        page.get_by_role("heading", level=1, name="Home").wait_for()
    except PlaywrightTimeoutError as error:
        raise AssertionError(
            f"no Home after sign-in; page at {page.url.split('#')[0]}, "
            f"booted: {'#t=' not in page.url}; {seen or 'no failed request or page error'}"
        ) from error
    if project:
        page.get_by_label("Absolute path").fill(str(console.project()))
        page.get_by_role("button", name="Add project").click()
        page.wait_for_url("**/#/services")
        page.get_by_role("heading", name="Stack services").wait_for()


@pytest.fixture
def violations(context):
    """CSP and Trusted Types violations seen by any page in the context, from the
    `securitypolicyviolation` event (Playwright's init script is not subject to the page's CSP)."""
    context.add_init_script(
        "window.__violations = [];"
        "document.addEventListener('securitypolicyviolation', (e) => window.__violations.push("
        "{directive: e.effectiveDirective, blocked: e.blockedURI, sample: e.sample}));"
    )
    return lambda page: page.evaluate("window.__violations")
