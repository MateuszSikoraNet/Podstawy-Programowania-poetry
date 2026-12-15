import re
import tomllib
from pathlib import Path

import pytest
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version

PYPROJECT_FILE = Path(__file__).resolve().parent.parent / "pyproject.toml"

# One Poetry constraint, e.g. "*", "2.12.5", "^3.1", "~3.1", ">=13", "0.9.*".
CONSTRAINT_RE = re.compile(r"^(?P<operator>\^|~=|~|==|!=|<=|>=|<|>|=)?\s*(?P<version>\*|[0-9][^\s,]*)$")


class Constraint:
    def __init__(self, operator: str, version: str):
        self.operator = operator  # "" means no operator (bare version or "*")
        self.version = version

    def __str__(self) -> str:
        return f"{self.operator}{self.version}"

    def to_specifier(self) -> str:
        """Translate Poetry's syntax into a PEP 440 specifier understood by packaging."""
        if self.version == "*":
            return ""
        if self.operator in ("^", "~"):
            parts = [int(p) for p in Version(self.version).release]
            if self.operator == "^":
                # bump the first non-zero segment (^0.2.3 -> <0.3.0, ^1.2 -> <2.0)
                index = next((i for i, p in enumerate(parts) if p != 0), len(parts) - 1)
            else:
                # ~1.2.3 -> <1.3.0, ~1.2 -> <1.3, ~1 -> <2
                index = min(1, len(parts) - 1)
            upper = parts[: index + 1]
            upper[-1] += 1
            return f">={self.version},<{'.'.join(map(str, upper))}"
        if self.operator in ("", "="):
            return f"=={self.version}"
        return str(self)


def parse(package: str, raw: str) -> list[Constraint]:
    assert "|" not in raw, f"{package}: do not use '||' (OR) in this exercise, got {raw!r}."
    constraints = []
    for part in raw.split(","):
        match = CONSTRAINT_RE.match(part.strip())
        assert match, f"{package}: {part.strip()!r} is not a valid Poetry version constraint (full value: {raw!r})."
        constraint = Constraint(match["operator"] or "", match["version"])
        try:
            if constraint.version != "*":
                Version(constraint.version.removesuffix(".*"))
            SpecifierSet(constraint.to_specifier())
        except (InvalidVersion, InvalidSpecifier) as exc:
            pytest.fail(f"{package}: {part.strip()!r} is not a valid version constraint.\n{exc}")
        constraints.append(constraint)
    return constraints


def load_dependencies() -> dict[str, str]:
    data = tomllib.loads(PYPROJECT_FILE.read_text(encoding="utf-8"))
    raw_deps = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
    dependencies: dict[str, str] = {}
    for name, value in raw_deps.items():
        if canonicalize_name(name) == "python":
            continue
        if isinstance(value, dict):
            assert "version" in value, f"{name}: the inline table must contain a 'version' key, got {value!r}."
            value = value["version"]
        assert isinstance(value, str), f"{name}: the version constraint must be a string, got {value!r}."
        key = canonicalize_name(name)
        assert key not in dependencies, f"Package {name!r} is listed more than once."
        dependencies[key] = value
    return dependencies


def get(package: str) -> list[Constraint]:
    deps = load_dependencies()
    name = canonicalize_name(package)
    assert name in deps, f"Package {package!r} is missing from [tool.poetry.dependencies] - add it."
    return parse(package, deps[name])


def single(package: str) -> Constraint:
    constraints = get(package)
    assert len(constraints) == 1, (
        f"{package}: expected exactly one version constraint, got {len(constraints)}: "
        f"{', '.join(map(str, constraints))}"
    )
    return constraints[0]


def specifiers(package: str) -> SpecifierSet:
    return SpecifierSet(",".join(filter(None, (c.to_specifier() for c in get(package)))))


def test_file_is_valid_toml():
    assert PYPROJECT_FILE.is_file(), "pyproject.toml is missing from the repository root."
    tomllib.loads(PYPROJECT_FILE.read_text(encoding="utf-8"))


def test_project_metadata_untouched():
    data = tomllib.loads(PYPROJECT_FILE.read_text(encoding="utf-8"))
    assert data["project"]["requires-python"] == ">=3.12,<3.15", "Do not change requires-python in [project]."
    assert "dependencies" in data["project"].get("dynamic", []), (
        "Keep dynamic = [\"dependencies\"] in [project] - dependencies live in [tool.poetry.dependencies]."
    )
    assert "dependencies" not in data["project"], (
        "Put the packages into [tool.poetry.dependencies], not into [project].dependencies."
    )
    assert data["tool"]["poetry"].get("package-mode") is False, "Keep package-mode = false in [tool.poetry]."


def test_01_requests_any_version():
    constraint = single("requests")
    assert constraint.operator == "" and constraint.version == "*", (
        f"requests: expected the any-version constraint \"*\", got {str(constraint)!r}"
    )


def test_02_pydantic_bare_exact_version():
    constraint = single("pydantic")
    assert constraint.operator == "" and constraint.version != "*" and not constraint.version.endswith(".*"), (
        f"pydantic: expected an exact version written without any operator, e.g. \"2.12.5\", got {str(constraint)!r}"
    )


@pytest.mark.parametrize(
    ("number", "package", "operator", "meaning"),
    [
        (3, "numpy", "!=", "any version except this one"),
        (4, "pandas", "<=", "this version or older"),
        (5, "rich", ">=", "this version or newer"),
        (6, "click", "<", "older than this version"),
        (7, "PyYAML", ">", "newer than this version"),
        (8, "Jinja2", "~", "tilde requirement"),
        (9, "python-dateutil", "^", "caret requirement"),
    ],
)
def test_single_operator(number, package, operator, meaning):
    constraint = single(package)
    assert constraint.operator == operator, (
        f"#{number} {package}: expected operator {operator!r} ({meaning}), got {str(constraint)!r}"
    )
    assert not constraint.version.endswith(".*"), (
        f"#{number} {package}: do not use the '.*' wildcard here - it has its own task (#10)."
    )


def test_10_tabulate_wildcard():
    constraint = single("tabulate")
    assert constraint.operator in ("", "==") and constraint.version.endswith(".*"), (
        f"tabulate: expected the '.*' wildcard, e.g. \"0.9.*\", got {str(constraint)!r}"
    )


def test_11_colorama_comma():
    constraints = get("colorama")
    assert len(constraints) >= 2, (
        f"colorama: combine at least two constraints with a comma, e.g. \">=0.4,<1\", "
        f"got {', '.join(map(str, constraints))}"
    )


def test_colorama_range_is_not_empty():
    constraints = get("colorama")
    lowers = [Version(c.version) for c in constraints if c.operator in (">", ">=")]
    uppers = [Version(c.version) for c in constraints if c.operator in ("<", "<=")]
    if lowers and uppers:
        assert max(lowers) < min(uppers), f"colorama: the range {specifiers('colorama')} excludes every version."


def test_exactly_eleven_packages():
    deps = load_dependencies()
    assert len(deps) == 11, f"Expected 11 packages in [tool.poetry.dependencies], got {len(deps)}: {sorted(deps)}"


def _version(package: str) -> Version:
    return Version(single(package).version.removesuffix(".*"))


def test_02_pydantic_is_v2_with_python_314_wheels():
    v = _version("pydantic")
    assert v.major == 2, f"pydantic: must be 2.x (the code uses model_dump()), got {v}."
    assert v >= Version("2.12"), f"pydantic: use 2.12 or newer (Python 3.14 wheels), got {v}."


def test_03_numpy_excluded_version_is_real_line():
    v = _version("numpy")
    assert v >= Version("1.26"), f"numpy: exclude a release from the 1.26.x or 2.x line, got {v}."


def test_04_pandas_allows_python_314_wheels():
    v = _version("pandas")
    assert v >= Version("2.3.3"), f"pandas: the upper bound must be 2.3.3 or newer (Python 3.14 wheels), got {v}."


def test_05_rich_lower_bound():
    v = _version("rich")
    assert Version("13") <= v < Version("15"), f"rich: aim for the 13.x line, got {v}."


def test_06_click_below_next_major():
    v = _version("click")
    assert Version("8.1") < v <= Version("9"), f"click: stay on 8.x, e.g. \"<9\", got {v}."


def test_07_pyyaml_6_line():
    v = _version("PyYAML")
    assert v.release[:2] == (6, 0), f"PyYAML: aim for the 6.0.x line, got {v}."


def test_08_jinja2_3_1_line():
    v = _version("Jinja2")
    assert v.release[:2] == (3, 1), f"Jinja2: aim for the 3.1 line, e.g. \"~3.1\", got {v}."


def test_09_python_dateutil_2_line():
    specs = specifiers("python-dateutil")
    assert specs.contains("2.9.0.post0"), f"python-dateutil: 2.9.0.post0 must be allowed by {specs}."
    assert not specs.contains("2.8.2"), f"python-dateutil: versions below 2.9 must be excluded by {specs}."
    assert not specs.contains("3.0"), f"python-dateutil: versions 3.0 and above must be excluded by {specs}."


def test_10_tabulate_0_9_line():
    assert single("tabulate").version == "0.9.*", "tabulate: aim for the 0.9 line, i.e. \"0.9.*\"."


def test_11_colorama_bounds():
    specs = specifiers("colorama")
    assert specs.contains("0.4.6"), f"colorama: 0.4.6 (just_fix_windows_console()) must be allowed by {specs}."
    assert not specs.contains("0.4.5"), f"colorama: versions below 0.4.6 must be excluded by {specs}."
    assert not specs.contains("1.0"), f"colorama: versions 1.0 and above must be excluded by {specs}."
