"""Classes document their constructor in the class docstring.

Sphinx renders the class docstring only (``autoclass_content = "class"`` in
``docs/conf.py``), so a docstring on ``__init__`` or ``__new__`` would not
appear in the documentation. Put it in the class docstring instead.

See https://github.com/collective/icalendar/issues/1620
"""

import importlib
import inspect
import pkgutil

import pytest

import icalendar


def get_classes():
    """Return every class defined in an icalendar module, tests excluded."""
    classes = {}
    for info in pkgutil.walk_packages(icalendar.__path__, prefix="icalendar."):
        if ".tests" in info.name:
            continue
        module = importlib.import_module(info.name)
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if cls.__module__ == info.name:
                classes[f"{cls.__module__}.{cls.__qualname__}"] = cls
    return [classes[name] for name in sorted(classes)]


def constructors_with_docstrings():
    """Return ``(class, method name)`` for each constructor with a docstring."""
    found = []
    for cls in get_classes():
        for name in ("__init__", "__new__"):
            method = cls.__dict__.get(name)
            if isinstance(method, staticmethod):
                method = method.__func__
            code = getattr(method, "__code__", None)
            if code is None or code.co_filename != inspect.getsourcefile(cls):
                # Not written in this class's module, for example the __new__
                # that Python generates for a NamedTuple.
                continue
            if method.__doc__:
                found.append(f"{cls.__module__}.{cls.__qualname__}.{name}")
    return found


def test_classes_are_found():
    """The search covers the package, so an empty result means something."""
    names = {cls.__name__ for cls in get_classes()}
    assert {"Calendar", "Event", "vText", "vRecur"} <= names


def test_no_constructor_has_a_docstring():
    """Constructor documentation belongs in the class docstring."""
    assert constructors_with_docstrings() == []


@pytest.mark.parametrize("name", ["__init__", "__new__"])
def test_detects_a_constructor_docstring(name, monkeypatch):
    """The check fails when a constructor gets a docstring."""

    def constructor(*args, **kwargs):
        """Documented in the wrong place."""

    # Make it look as if it were written in the class's own module.
    constructor.__code__ = constructor.__code__.replace(
        co_filename=inspect.getsourcefile(icalendar.cal.calendar.Calendar)
    )
    monkeypatch.setattr(icalendar.cal.calendar.Calendar, name, constructor)
    assert f"icalendar.cal.calendar.Calendar.{name}" in constructors_with_docstrings()
