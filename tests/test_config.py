from dataclasses import dataclass, field
from typing import Any, Callable, ClassVar, Mapping, Optional

import pytest

from pytest_mock_resources.config import (
    DockerContainerConfig,
    get_env_config,
    UNSET,
)

_DOCKER_HOST = "host.docker.internal"


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    """Make the resolution of defaults independent of the environment the tests run in."""
    for name in ("CI", "PYTEST_MOCK_RESOURCES_HOST"):
        monkeypatch.delenv(name, raising=False)

    monkeypatch.setattr("pytest_mock_resources.config.is_docker_host", lambda: False)


class Test_get_env_config:
    def test_it_is_missing_env_var(self, monkeypatch):
        monkeypatch.delenv("PMR_POSTGRES_USERNAME", raising=False)
        assert get_env_config("postgres", "username") is None

    def test_it_has_the_expected_env_var(self, monkeypatch):
        monkeypatch.setenv("PMR_POSTGRES_USERNAME", "foobar")
        assert get_env_config("postgres", "username") == "foobar"


@dataclass
class FooConfig(DockerContainerConfig):
    name = "foo"
    defaults: ClassVar[Mapping[str, Any]] = {"image": "test", "extra_config": "bar", "port": 555}

    extra_config: Optional[str] = UNSET
    no_value_default: Optional[str] = UNSET


class Test_FooConfig:
    def test_inputs_are_left_unresolved(self):
        foo = FooConfig(image="bar")
        assert foo.image == "bar"
        assert foo.extra_config is UNSET

    def test_it_resolves_defaults(self):
        foo = FooConfig().resolve()
        assert foo.image == "test"
        assert foo.extra_config == "bar"
        assert foo.no_value_default is None
        assert foo.host == "localhost"
        assert foo.port == 555
        assert foo.container_args == {}

    def test_resolving_does_not_modify_the_original(self):
        foo = FooConfig()
        foo.resolve()
        assert foo.image is UNSET

    def test_it_resolves_values_from_kwargs(self):
        foo = FooConfig(image="bar", extra_config="meow", no_value_default="4").resolve()
        assert foo.image == "bar"
        assert foo.extra_config == "meow"
        assert foo.no_value_default == "4"

    def test_env_takes_precedence_over_kwargs_and_defaults(self, monkeypatch):
        monkeypatch.setenv("PMR_FOO_IMAGE", "from-env")
        monkeypatch.setenv("PMR_FOO_EXTRA_CONFIG", "meow")
        monkeypatch.setenv("PMR_FOO_NO_VALUE_DEFAULT", "4")

        foo = FooConfig(image="bar").resolve()
        assert foo.image == "from-env"
        assert foo.extra_config == "meow"
        assert foo.no_value_default == "4"

    def test_resolving_is_idempotent(self, monkeypatch):
        monkeypatch.setenv("PMR_FOO_PORT", "1234")
        foo = FooConfig(image="bar").resolve()
        assert foo.resolve() == foo

    def test_unknown_inputs_are_rejected(self):
        with pytest.raises(TypeError):
            FooConfig(nonexistent="bar")

    def test_it_is_registered_by_name(self):
        assert DockerContainerConfig.subclasses["foo"] is FooConfig


@dataclass
class FactoryConfig(DockerContainerConfig):
    name = "factory"
    defaults: ClassVar[Mapping[str, Any]] = {"image": "test"}
    default_factories: ClassVar[Mapping[str, Callable[[Any], Any]]] = {
        "extra_config": lambda config: config.resolve_field("image") + "-extra",
    }

    extra_config: Optional[str] = UNSET


class Test_default_factories:
    def test_a_factory_is_given_the_config(self):
        assert FactoryConfig().resolve().extra_config == "test-extra"
        assert FactoryConfig(image="other").resolve().extra_config == "other-extra"

    def test_explicit_values_and_env_win_over_the_factory(self, monkeypatch):
        assert FactoryConfig(extra_config="explicit").resolve().extra_config == "explicit"

        monkeypatch.setenv("PMR_FACTORY_EXTRA_CONFIG", "from-env")
        assert FactoryConfig(extra_config="explicit").resolve().extra_config == "from-env"

    def test_the_base_factories_are_kept(self):
        assert FactoryConfig().resolve().host == "localhost"
        assert FactoryConfig().resolve().container_args == {}

    def test_a_subclass_only_specifies_what_it_changes(self):
        @dataclass
        class ChildConfig(FactoryConfig):
            name = "child"
            defaults: ClassVar[Mapping[str, Any]] = {"image": "child-image"}
            default_factories: ClassVar[Mapping[str, Callable[[Any], Any]]] = {
                "host": lambda config: "child-host"
            }

        child = ChildConfig().resolve()
        assert child.image == "child-image"
        assert child.host == "child-host"
        assert child.extra_config == "child-image-extra"
        assert child.container_args == {}

        # The parent is unaffected.
        assert FactoryConfig().resolve().host == "localhost"

    def test_factories_produce_new_values_each_time(self):
        first = FactoryConfig().resolve()
        second = FactoryConfig().resolve()
        assert first.container_args is not second.container_args


class Test_explicit_none:
    def test_none_is_kept_rather_than_replaced_with_the_default(self):
        foo = FooConfig(image=None, extra_config=None).resolve()
        assert foo.image is None
        assert foo.extra_config is None

    def test_none_port_requests_a_dynamic_port(self):
        assert FooConfig(port=None).resolve().port is None
        assert FooConfig().resolve().port == 555


class Test_port:
    def test_it_uses_the_default_port(self):
        assert FooConfig().resolve().port == 555

    def test_it_uses_the_ci_port_in_ci(self, monkeypatch):
        monkeypatch.setenv("CI", "true")
        assert FooConfig(ci_port=777).resolve().port == 777

    def test_it_ignores_the_ci_port_outside_of_ci(self):
        assert FooConfig(ci_port=777).resolve().port == 555

    def test_an_explicit_port_wins_in_ci(self, monkeypatch):
        monkeypatch.setenv("CI", "true")
        assert FooConfig(port=1, ci_port=777).resolve().port == 1

    def test_env_ports_are_integers(self, monkeypatch):
        monkeypatch.setenv("PMR_FOO_PORT", "1234")
        monkeypatch.setenv("PMR_FOO_CI_PORT", "4321")

        foo = FooConfig().resolve()
        assert foo.port == 1234
        assert foo.ci_port == 4321


class Test_host:
    def test_it_defaults_to_localhost(self):
        assert FooConfig().resolve().host == "localhost"

    def test_it_uses_the_docker_host_when_available(self, monkeypatch):
        monkeypatch.setattr("pytest_mock_resources.config.is_docker_host", lambda: True)
        assert FooConfig().resolve().host == _DOCKER_HOST

    def test_the_host_env_var_wins_over_the_docker_host(self, monkeypatch):
        monkeypatch.setattr("pytest_mock_resources.config.is_docker_host", lambda: True)
        monkeypatch.setenv("PYTEST_MOCK_RESOURCES_HOST", "elsewhere")
        assert FooConfig().resolve().host == "elsewhere"

    def test_an_explicit_host_wins(self, monkeypatch):
        monkeypatch.setenv("PYTEST_MOCK_RESOURCES_HOST", "elsewhere")
        assert FooConfig(host="explicit").resolve().host == "explicit"


@dataclass
class PasswordConfig(DockerContainerConfig):
    name = "password"
    defaults: ClassVar[Mapping[str, Any]] = {"image": "test"}

    password: Optional[str] = field(default=UNSET, repr=False)


class Test_PasswordConfig:
    def test_repr_hides_password(self):
        assert "hunter2" not in repr(PasswordConfig(password="hunter2"))
        assert "hunter2" not in repr(PasswordConfig(password="hunter2").resolve())

    def test_repr_hides_password_from_env(self, monkeypatch):
        monkeypatch.setenv("PMR_PASSWORD_PASSWORD", "hunter2")
        assert "hunter2" not in repr(PasswordConfig().resolve())


class Test_container_args:
    def test_default_is_empty_dict(self):
        assert FooConfig().resolve().container_args == {}

    def test_accepts_user_supplied_mapping(self):
        extras = {"memory": "2g", "cpus": 4, "labels": {"owner": "pmr"}}
        assert FooConfig(container_args=extras).resolve().container_args == extras

    def test_env_var_is_used_when_present(self, monkeypatch):
        # We just verify the env mechanism still applies to container_args, even though a
        # string is not a natural value for a mapping-typed field.
        monkeypatch.setenv("PMR_FOO_CONTAINER_ARGS", "from-env")
        assert FooConfig().resolve().container_args == "from-env"


@dataclass
class ImageConfig(DockerContainerConfig):
    name = "image"
    image_template = "registry/image:{version}"
    defaults: ClassVar[Mapping[str, Any]] = {"version": "1.0"}


class Test_version:
    def test_the_default_version_determines_the_default_image(self):
        foo = ImageConfig().resolve()
        assert foo.version == "1.0"
        assert foo.image == "registry/image:1.0"

    def test_it_determines_the_image(self):
        assert ImageConfig(version="2.5").resolve().image == "registry/image:2.5"

    def test_an_explicit_image_wins_over_the_version(self):
        assert ImageConfig(image="other:3", version="2.5").resolve().image == "other:3"

    def test_the_version_can_come_from_the_env(self, monkeypatch):
        monkeypatch.setenv("PMR_IMAGE_VERSION", "9")
        assert ImageConfig().resolve().image == "registry/image:9"
        assert ImageConfig(version="2.5").resolve().image == "registry/image:9"

    def test_an_explicit_image_wins_over_the_version_env(self, monkeypatch):
        monkeypatch.setenv("PMR_IMAGE_VERSION", "9")
        assert ImageConfig(image="other:3").resolve().image == "other:3"

    def test_the_image_env_wins_over_the_version(self, monkeypatch):
        monkeypatch.setenv("PMR_IMAGE_IMAGE", "from-env:1")
        assert ImageConfig(version="2.5").resolve().image == "from-env:1"

    def test_a_config_without_a_template_uses_its_default_image(self):
        assert FooConfig().resolve().image == "test"
        assert FooConfig(version="2.5").resolve().image == "test"


@dataclass
class PortConfig(DockerContainerConfig):
    name = "port"
    container_port = 4321
    defaults: ClassVar[Mapping[str, Any]] = {"port": 1234}


class Test_ports:
    def test_the_port_is_published_to_the_container_port(self):
        assert PortConfig().resolve().ports() == {4321: 1234}
        assert PortConfig(port=99).resolve().ports() == {4321: 99}

    def test_there_are_no_ports_without_a_container_port(self):
        assert FooConfig().resolve().ports() == {}
