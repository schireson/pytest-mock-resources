import pytest

from pytest_mock_resources.extras import require_extra


def test_a_missing_module_with_an_extra_explains_how_to_install_it():
    with pytest.raises(ImportError, match=r"pytest-mock-resources\[widgets\]"):
        with require_extra(not_a_real_module="widgets"):
            import not_a_real_module  # noqa: F401


def test_a_missing_submodule_is_matched_by_its_top_level_name():
    with pytest.raises(ImportError, match=r"pytest-mock-resources\[widgets\]"):
        with require_extra(not_a_real_module="widgets"):
            import not_a_real_module.sub  # noqa: F401


def test_a_missing_module_without_an_extra_is_propagated_untouched():
    with pytest.raises(ImportError, match="other_missing_module") as e:
        with require_extra(not_a_real_module="widgets"):
            import other_missing_module  # noqa: F401

    assert "pytest-mock-resources[" not in str(e.value)


def test_no_error_passes_through():
    with require_extra(not_a_real_module="widgets"):
        pass
