"""Inspect all docstring section headings.
``ALLOWED_HEADINGS`` is a set of allowed headings.
It may be amended as needed.
``KNOWN_BAD_HEADINGS`` is a set of known bad headings.
As docstrings are fixed, their headings may be removed from this set.
See https://github.com/PyCalendar/icalendar/issues/1481

Additionally, ensure all classes have no docstrings in their ``__init__`` or ``__new__methods``.
https://github.com/collective/icalendar/issues/1620
"""

import importlib
import inspect
import pkgutil
import re

import pytest

import icalendar

ALLOWED_HEADINGS = {
    "Attributes",
    "Parameters",
    "Returns",
    "Raises",
    "Example",
    "Examples",
    "See also",
    "Attention",
    "Caution",
    "Danger",
    "Hint",
    "Important",
    "Note",
    "Tip",
    "Todo",
}

KNOWN_BAD_HEADINGS = {
    "ACTION",
    "Availability",
    "Available",
    "BUSYTYPE",
    "CLASS",
    "CUTYPE",
    "Calendar",
    "Conference",
    "Event",
    "FBTYPE",
    "FreeBusy",
    "Image",
    "Journal",
    "Parameters",
    "RANGE",
    "RELATED",
    "RELTYPE",
    "ROLE",
    "TRANSP",
    "Todo",
    "VALUE",
    "vCalAddress",
    "vDate",
    "vDatetime",
    "vDuration",
    "vFloat",
    "vGeo",
    "vInt",
    "vMonth",
    "vRecur",
    "vTime",
    "vUTCOffset",
    "vUri",
}


def get_public_objects():
    objs = []
    # Test on the main public module for now to establish baseline
    for name, obj in inspect.getmembers(icalendar):
        if name.startswith("_"):
            continue
        if inspect.isclass(obj) or inspect.isfunction(obj):
            objs.append(obj)
    return objs


def _obj_id(obj):
    """Return the name of the object for parametrize IDs."""
    return obj.__name__


@pytest.mark.parametrize("obj", get_public_objects(), ids=_obj_id)
def test_docstring_headings_are_valid(obj):
    """
    Identify docstring section headings that are not one of the allowed types.
    """
    if obj.__name__ in KNOWN_BAD_HEADINGS:
        pytest.xfail(
            f"'{obj.__module__}.{obj.__qualname__}'\n"
            "  Invalid docstring section heading. See:\n"
            "  https://icalendar.readthedocs.io/en/stable/contribute/documentation/style-guide.html#docstring-structure"
        )

    doc = inspect.getdoc(obj)
    if not doc:
        return

    # Match standard docstring headings (Word(s) followed by a colon)
    headings = re.findall(
        r"^ *([A-Z][A-Za-z]+(?: [A-Za-z]+)*):(?:\n|$)", doc, re.MULTILINE
    )

    for heading in headings:
        assert heading in ALLOWED_HEADINGS, (
            f"Invalid docstring heading '{heading}' found in '{obj.__name__}'. "
            f"Allowed headings are: {', '.join(sorted(ALLOWED_HEADINGS))}"
        )


def get_all_public_methods_and_functions():
    objs = []
    # Test on the main public module for now to establish baseline
    for obj in get_public_objects():
        if inspect.isfunction(obj):
            objs.append(obj)
        elif inspect.isclass(obj):
            for name, method in inspect.getmembers(obj, predicate=inspect.isfunction):
                if name.startswith("_") and name != "__init__":
                    continue
                objs.append(method)
    return objs


def _method_id(obj):
    return obj.__qualname__


@pytest.mark.parametrize("obj", get_all_public_methods_and_functions(), ids=_method_id)
def test_docstring_has_parameters_section(obj):
    """
    Identify docstrings that lack a Parameters section when the Python object's signature accepts parameters other than self.
    """
    try:
        sig = inspect.signature(obj)
    except ValueError:
        return

    params = [p for n, p in sig.parameters.items() if n not in ("self", "cls")]
    if not params:
        return

    doc = inspect.getdoc(obj)
    if not doc:
        return

    if not re.search(r"^Parameters:$", doc, re.MULTILINE):
        pytest.xfail(
            f"'{obj.__module__}.{obj.__qualname__}' lacks a Parameters section."
        )


def check_returns_and_raises(obj):
    try:
        source = inspect.getsource(obj)
        source = inspect.cleandoc(source)
        import ast

        tree = ast.parse(source)
    except (OSError, TypeError, SyntaxError):
        return False, False

    has_returns = False
    has_raises = False

    for node in ast.walk(tree):
        if isinstance(node, ast.Return) and node.value is not None:
            has_returns = True
        if isinstance(node, ast.Raise):
            has_raises = True

    return has_returns, has_raises


@pytest.mark.parametrize("obj", get_all_public_methods_and_functions(), ids=_method_id)
def test_docstring_has_returns_section(obj):
    """
    Identify docstrings for Python objects that return something, but lack a Returns section heading.
    """
    has_ret, _ = check_returns_and_raises(obj)
    if not has_ret:
        return

    doc = inspect.getdoc(obj)
    if not doc:
        return

    if not re.search(r"^Returns:$", doc, re.MULTILINE):
        pytest.xfail(
            f"'{obj.__module__}.{obj.__qualname__}' returns a value but lacks a Returns section."
        )


@pytest.mark.parametrize("obj", get_all_public_methods_and_functions(), ids=_method_id)
def test_docstring_has_raises_section(obj):
    """
    Identify docstrings for Python objects that raise something, but lack a Raises section heading.
    """
    _, has_raise = check_returns_and_raises(obj)
    if not has_raise:
        return

    doc = inspect.getdoc(obj)
    if not doc:
        return

    if not re.search(r"^Raises:$", doc, re.MULTILINE):
        pytest.xfail(
            f"'{obj.__module__}.{obj.__qualname__}' raises an exception but lacks a Raises section."
        )


@pytest.mark.parametrize("obj", get_all_public_methods_and_functions(), ids=_method_id)
def test_docstring_has_examples_section(obj):
    """
    Identify docstrings with both a summary and description, but lack an Example.
    """
    doc = inspect.getdoc(obj)
    if not doc:
        return

    lines = doc.strip().split("\n")
    if len(lines) < 3 or lines[1].strip() != "":
        # Doesn't have a clear summary and description separated by a blank line
        return

    if not re.search(r"^(Example|Examples):$", doc, re.MULTILINE):
        pytest.xfail(
            f"'{obj.__module__}.{obj.__qualname__}' has a summary and description but lacks an Example section."
        )


def get_classes_in_package(package):
    """Return a set of classes in the given package, excluding tests."""
    classes = set()
    for info in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
        if ".tests" in info.name:
            continue
        module = importlib.import_module(info.name)
        for name, cls in inspect.getmembers(module, inspect.isclass):
            if cls.__module__ == module.__name__:
                classes.add(cls)
    return list(classes)


def get_class_init_new_with_docstrings():
    """Return a list of fully qualified class names where its method is named either
    ``__init__`` or ``__new__`` and has a docstring.
    """
    docs = []
    for cls in get_classes_in_package(icalendar):
        for name in ("__init__", "__new__"):
            method = cls.__dict__.get(name)
            if isinstance(method, staticmethod):
                method = method.__func__
            code = getattr(method, "__code__", None)
            if code is None or code.co_filename != inspect.getsourcefile(cls):
                # The docstring is not defined in the source file, but Python
                # generates it dynamically, such as __new__ for the icalendar
                # classes that inherit from NamedTuple.
                continue
            if method.__doc__:
                docs.append(f"{cls.__module__}.{cls.__qualname__}.{name}")
    return docs


def test_init_or_new_has_no_docstring():
    """Ensure all classes have no docstrings in their ``__init__`` or ``__new__`` methods."""
    assert not get_class_init_new_with_docstrings()


def test_classes_in_package():
    """Ensure at least a few specific classes are collected, except those in the ``tests`` module."""
    classes = {cls.__name__ for cls in get_classes_in_package(icalendar)}
    assert {"Calendar", "Event", "Timezone", "Alarm", "Journal"} <= classes


@pytest.mark.parametrize("name", ["__init__", "__new__"])
def test_init_or_new_has_docstring(name, monkeypatch):
    """Monkeypatch a docstring into the ``__init__`` and ``__new__`` methods of a class
    and fail.
    """
    def docstring(*args, **kwargs):
        """I'm a little docstring, short and stout."""

    # Inject a docstring into the class's __init__ or __new__ method.
    docstring.__code__ = docstring.__code__.replace(
        co_filename=inspect.getsourcefile(icalendar.alarms.Alarms)
    )
    monkeypatch.setattr(icalendar.alarms.Alarms, name, docstring)
    assert f"icalendar.alarms.Alarms.{name}" in get_class_init_new_with_docstrings()
