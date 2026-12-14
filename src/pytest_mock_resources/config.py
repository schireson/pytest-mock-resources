from __future__ import annotations

import dataclasses
import functools
import os
import socket
from dataclasses import dataclass
from typing import Any, Callable, ClassVar, Mapping, TypeVar

_DOCKER_HOST = "host.docker.internal"


def is_ci():
    return os.getenv("CI") == "true"


@functools.lru_cache()
def is_docker_host():
    try:
        socket.gethostbyname(_DOCKER_HOST)
    except socket.gaierror:
        return False
    else:
        return True


def get_env_config(name, kind, default=None):
    env_var = f"PMR_{name.upper()}_{kind.upper()}"
    return os.environ.get(env_var, default)


class _Unset:
    """The marker for a config field the user left unspecified, to be filled in by `resolve`.

    This is distinct from an explicit `None`, which is kept as-is (e.g. `port=None` requests a
    dynamically allocated port).
    """

    def __repr__(self):
        return "UNSET"


# Typed as `Any` so that fields can keep their natural annotation (e.g. `str | None`).
UNSET: Any = _Unset()

_INT_FIELDS = {"port", "ci_port"}

C = TypeVar("C", bound="DockerContainerConfig")


def _default_image(config: DockerContainerConfig):
    if config.image_template is None:
        return config.defaults.get("image")

    return config.image_template.format(version=config.resolve_field("version"))


def _default_host(config: DockerContainerConfig):
    if os.environ.get("PYTEST_MOCK_RESOURCES_HOST") is not None:
        return os.environ.get("PYTEST_MOCK_RESOURCES_HOST")

    if is_docker_host():
        return _DOCKER_HOST

    return "localhost"


def _default_port(config: DockerContainerConfig):
    ci_port = config.resolve_field("ci_port")
    if ci_port and is_ci():
        return ci_port

    return config.defaults.get("port")


@dataclass
class DockerContainerConfig:
    """The inputs required to produce a docker-backed resource.

    Fields left unspecified are filled in by :meth:`resolve`, from (in order of precedence): the
    `PMR_<NAME>_<FIELD>` environment variable, the value given explicitly, and finally the
    defaults of the resource.

    The `version` is the tag of the resource's default image, and so it only has an effect when
    the `image` is not itself specified.

    Subclasses which add a secret field (i.e. a password) should declare it with
    `field(repr=False)`, as the built-in configs do, because the `repr` may end up in logs/messages.
    """

    name: ClassVar[str]

    # The port the resource listens on inside the container, which `port` is published to.
    container_port: ClassVar[int | None] = None

    # The default image of the resource, in terms of its `version`.
    image_template: ClassVar[str | None] = None

    # The default value of each field, for the (usual) case where it is a simple value.
    #
    # Like `default_factories`, this is merged with that of each parent class, so subclasses only
    # need to specify what they add or change.
    defaults: ClassVar[Mapping[str, Any]] = {}

    # The default of fields for which it depends on more than a simple value, given the config
    # being resolved (use `config.resolve_field(...)` for the value of any other field).
    # Takes precedence over `defaults`.
    default_factories: ClassVar[Mapping[str, Callable[[Any], Any]]] = {
        "image": _default_image,
        "host": _default_host,
        "port": _default_port,
        # Users can pass arbitrary python-on-whales `DockerClient.run` keyword arguments
        # (e.g. memory, cpus, labels). A new dict each time, so it's safe to modify.
        "container_args": lambda config: {},
    }

    subclasses: ClassVar[dict[str, type[DockerContainerConfig]]] = {}

    image: str | None = UNSET
    version: str | None = UNSET
    host: str | None = UNSET
    port: int | None = UNSET
    ci_port: int | None = UNSET
    container_args: Mapping[str, Any] | None = UNSET

    @classmethod
    def __init_subclass__(cls) -> None:
        DockerContainerConfig.subclasses[cls.name] = cls

        for attr in ("defaults", "default_factories"):
            merged: dict[str, Any] = {}
            for base in reversed(cls.__mro__):
                merged.update(base.__dict__.get(attr, {}))
            setattr(cls, attr, merged)

    def resolve(self: C) -> C:
        """Produce a copy of this config, with every unspecified field filled in."""
        return dataclasses.replace(
            self,
            **{field.name: self.resolve_field(field.name) for field in dataclasses.fields(self)},
        )

    def resolve_field(self, field_name: str):
        """Produce the resolved value of a single field."""
        env_value = get_env_config(self.name, field_name)
        if env_value is not None:
            return int(env_value) if field_name in _INT_FIELDS else env_value

        value = getattr(self, field_name)
        if value is not UNSET:
            return value

        default_factory = self.default_factories.get(field_name)
        if default_factory:
            return default_factory(self)

        return self.defaults.get(field_name)

    def ports(self):
        if self.container_port is None:
            return {}

        return {self.container_port: self.port}

    def environment(self):
        return {}

    def check_fn(self):
        pass
