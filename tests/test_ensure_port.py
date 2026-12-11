import dataclasses
from typing import Any, ClassVar, Mapping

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
