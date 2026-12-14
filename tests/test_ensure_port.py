import dataclasses
from pathlib import Path
from types import SimpleNamespace
from typing import Any, ClassVar, Mapping

import filelock

from pytest_mock_resources import container
from pytest_mock_resources.config import DockerContainerConfig
from pytest_mock_resources.container import ensure_port


@dataclasses.dataclass
class EnsurePortConfig(DockerContainerConfig):
    name = "ensure-port"
    defaults: ClassVar[Mapping[str, Any]] = {"port": 12345}


class Test_ensure_port:
    def test_it_allocates_a_port_when_dynamic(self):
        config = EnsurePortConfig(port=None).resolve()

        result = ensure_port(config)
        assert isinstance(result.port, int)
        assert result.port > 0

    def test_it_leaves_the_original_config_untouched(self):
        config = EnsurePortConfig(port=None).resolve()

        ensure_port(config)
        assert config.port is None

    def test_it_keeps_a_fixed_port(self):
        config = EnsurePortConfig().resolve()

        assert ensure_port(config) is config
        assert config.port == 12345


@dataclasses.dataclass
class StubTmpPathFactory:
    basetemp: Path

    def getbasetemp(self):
        return self.basetemp


@dataclasses.dataclass
class StubPytestConfig:
    _tmp_path_factory: StubTmpPathFactory
    option: SimpleNamespace = dataclasses.field(default_factory=SimpleNamespace)

    def getini(self, name):
        return None


@dataclasses.dataclass
class RecordingLock:
    """A stand-in for `FileLock` which records when it is held, relative to other events."""

    filename: str
    events: ClassVar[list[str]] = []
    filenames: ClassVar[list[str]] = []

    def __enter__(self):
        self.filenames.append(self.filename)
        self.events.append("lock")

    def __exit__(self, *exc):
        self.events.append("unlock")


class Test_get_container_lock:
    def test_dynamic_port_is_allocated_inside_a_port_independent_lock(self, tmp_path, monkeypatch):
        """All workers requesting a dynamic port must contend for the same lock file."""
        events = RecordingLock.events
        events.clear()
        RecordingLock.filenames.clear()

        def recording_ensure_port(config):
            events.append("ensure_port")
            return dataclasses.replace(config, port=4321)

        monkeypatch.setattr(filelock, "FileLock", RecordingLock)
        monkeypatch.setattr(container, "use_multiprocess_safe_mode", lambda _: True)
        monkeypatch.setattr(container, "get_docker_client", lambda _: None)
        monkeypatch.setattr(container, "ensure_port", recording_ensure_port)
        monkeypatch.setattr(container, "wait_for_container", lambda *a, **kw: None)
        monkeypatch.setattr(container, "drop_templates", lambda _: None)

        pytestconfig = StubPytestConfig(StubTmpPathFactory(tmp_path / "gw0"))
        gen = container.get_container(pytestconfig, EnsurePortConfig(port=None))
        config = next(gen)
        gen.close()

        assert events == ["lock", "ensure_port", "unlock"]
        assert config.port == 4321
