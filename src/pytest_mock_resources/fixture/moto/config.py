from dataclasses import dataclass
from typing import Any, ClassVar, Mapping

from pytest_mock_resources.config import DockerContainerConfig
from pytest_mock_resources.container import ContainerCheckFailed


@dataclass
class MotoConfig(DockerContainerConfig):
    """Define the configuration object for moto.

    Args:
        image (str): The docker image:tag specifier to use for postgres containers.
            Defaults to the image of the given :code:`version`.
        version (str): The tag of the default image to use (when :code:`image` is not specified).
            Defaults to :code:`"4.0.6"`.
        host (str): The hostname under which a mounted port will be available.
            Defaults to :code:`"localhost"`.
        port (int): The port to bind the container to.
            Defaults to :code:`5532`.
        ci_port (int): The port to bind the container to when a CI environment is detected.
            Defaults to :code:`5432`.
    """

    name = "moto"
    container_port = 5000
    image_template = "motoserver/moto:{version}"

    defaults: ClassVar[Mapping[str, Any]] = {
        "version": "4.0.6",
        "port": 5555,
    }

    def check_fn(self):
        import requests

        try:
            url = endpoint_url(self)
            requests.get(url, timeout=60)
        except requests.exceptions.RequestException:
            raise ContainerCheckFailed(
                f"Unable to connect to a presumed moto test container via given config: {self}"
            )


def endpoint_url(config):
    return f"http://{config.host}:{config.port}"
