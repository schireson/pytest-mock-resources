"""Companion fixtures: fixtures derived from, and named after, another fixture.

A fixture factory (e.g. `mongo_fixture()`) cannot know the name the user assigns its result to,
so it attaches its companions to the fixture it returns. Once pytest has imported the module (or
conftest) holding the fixture, `register_companions` adds each companion to that namespace, so that
pytest then discovers it like any other fixture.

    mongo = mongo_fixture()  # also defines `mongo_credentials`

Each companion is registered under a private name, which is the one the fixture itself uses, and
(when the name is free) under the public name `<fixture name>_<suffix>`, as an alias of it. A
fixture which already has the public name is therefore left alone, rather than mistaken for the
companion.
"""

import inspect
from dataclasses import dataclass
from typing import Any, Callable, Dict, MutableMapping, Optional, TypeVar

import pytest

T = TypeVar("T")

COMPANIONS_ATTR = "_pmr_companions"


@dataclass(frozen=True)
class Companions:
    scope: Any
    fixtures: Dict[str, Any]


def with_companions(fixture: T, *, scope: Any = "function", **companions: Any) -> T:
    """Attach `companions` (by name suffix) to a fixture, to be registered alongside it.

    The `scope` is that of the companions, which their public aliases share.
    """
    setattr(fixture, COMPANIONS_ATTR, Companions(scope, companions))
    return fixture


def private_name(name: str, suffix: str) -> str:
    return f"_pmr_{name}_{suffix}"


def register_companions(namespace: MutableMapping[str, Any]) -> None:
    """Add the companions of every fixture in `namespace` to it.

    A public name which is already defined is left alone, so existing fixtures are never mistaken
    for (or replaced by) a companion.
    """
    for name, value in list(namespace.items()):
        companions = _get_companions(value)
        if companions is None:
            continue

        for suffix, companion in companions.fixtures.items():
            private = private_name(name, suffix)
            namespace[private] = companion

            public = f"{name}_{suffix}"
            if public not in namespace:
                namespace[public] = _alias(private, companions.scope)


def _alias(name: str, scope: Any):
    @pytest.fixture(scope=scope)
    def alias(request):
        return request.getfixturevalue(name)

    return alias


def companion_value(request, suffix: str, fallback: Callable[[], T]) -> T:
    """Produce the value of the requesting fixture's companion.

    The companion is not available for fixtures pytest finds somewhere other than a module or
    conftest, in which case `fallback` produces the value directly.
    """
    name = private_name(request.fixturename, suffix)
    try:
        return request.getfixturevalue(name)
    except pytest.FixtureLookupError as e:
        # Only a missing companion falls back, not a missing dependency of the companion.
        if e.argname != name:
            raise
        return fallback()


def _get_companions(value: Any) -> Optional[Companions]:
    try:
        companions = getattr(value, COMPANIONS_ATTR, None)
    except Exception:
        return None

    if isinstance(companions, Companions):
        return companions
    return None


@pytest.hookimpl(tryfirst=True)
def pytest_collectstart(collector):
    if not isinstance(collector, pytest.Module):
        return

    try:
        namespace = vars(collector.obj)
    except (Exception, pytest.skip.Exception, pytest.fail.Exception):
        # The import error or skip is reported when the module is actually collected.
        return

    register_companions(namespace)


@pytest.hookimpl(tryfirst=True)
def pytest_plugin_registered(plugin):
    # conftest modules (and plugin modules) define fixtures too, and are parsed on registration.
    if inspect.ismodule(plugin):
        register_companions(vars(plugin))
