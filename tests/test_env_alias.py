"""The short ENV alias does not change the ChatBoard profile layout."""
from click.testing import CliRunner
from chatenv import BaseEnvConfig, EnvStore
import chatenv.cli as cli_module
from chatenv.cli import cli
from chatboard.config import ChatboardConfig


def test_board_alias_dispatches_to_existing_namespace(tmp_path, monkeypatch):
    monkeypatch.setattr(BaseEnvConfig, "_registry", [ChatboardConfig])
    monkeypatch.setattr(cli_module, "load_config_providers", lambda: None)
    home = tmp_path / "arch"
    store = EnvStore(home / "envs")
    store.save_active(ChatboardConfig, {"CHATBOARD_PASSWORD": "DUMMY_BOARD_CANARY"})
    before = store.active_path(ChatboardConfig).read_bytes()
    runner = CliRunner()
    for alias in ("board", "chatboard", "chatbd"):
        for args in (["status", "-t", alias], ["cat", "-t", alias], ["test", "-t", alias, "-I"]):
            result = runner.invoke(cli, ["--home", str(home), *args])
            assert result.exit_code == 0, result.output
            assert "DUMMY_BOARD_CANARY" not in result.output
    created = runner.invoke(cli, ["--home", str(home), "new", "short", "-t", "board", "-I", "--yes"])
    assert created.exit_code == 0, created.output
    assert store.profile_path(ChatboardConfig, "short").parent.name == "Chatboard"
    assert store.profile_path(ChatboardConfig, "short").exists()
    assert store.active_path(ChatboardConfig).read_bytes() == before
    assert not (home / "envs" / "board").exists()
