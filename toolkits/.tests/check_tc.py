"""Desktop checks for THCHAIN, SHOCK, and DENSITY."""
import sys
sys.dont_write_bytecode = True

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "materials_load"


def run(name, answers):
    source = ROOT / (name + ".py")
    output = StringIO()
    values = iter(str(value) for value in answers)
    menu_end = [0]

    def reply(prompt):
        assert len(prompt) <= 30, (name, prompt)
        if prompt.startswith("Select"):
            lines = output.getvalue().splitlines()
            assert len(lines) - menu_end[0] + 1 <= 11
            menu_end[0] = len(lines)
        return next(values)

    with patch("builtins.input", side_effect=reply), redirect_stdout(output):
        exec(compile(source.read_text(), str(source), "exec"),
             {"__name__": "__main__"})
    text = output.getvalue()
    assert all(len(line) <= 30 for line in text.splitlines()), (name, text)
    return text


def result(text):
    return float(text.strip().splitlines()[-1])
    raise AssertionError(text)


def check_close(actual, expected):
    assert abs(actual - expected) <= 1e-9 * max(abs(expected), 1e-30), (
        actual, expected)


# Imports must not print or ask for input.
for filename in ("THCHAIN.py", "SHOCK.py", "DENSITY.py"):
    output = StringIO()
    source = ROOT / filename
    with patch("builtins.input", side_effect=AssertionError("input on import")), \
            redirect_stdout(output):
        namespace = {"__name__": "tc_test"}
        exec(compile(source.read_text(), str(source), "exec"), namespace)
    assert output.getvalue() == ""
    assert callable(namespace.get("run"))

# t=x^2*rho*cp/(2*k); a=k/(rho*cp).
chain = {"k": 20.0, "rho": 8000.0, "cp": 500.0,
         "x": 0.01, "t": 10.0}
chain_targets = {"a": 20.0 / (8000.0 * 500.0), "t": 10.0,
                 "x": 0.01, "k": 20.0, "rho": 8000.0, "cp": 500.0}
for mode, expected in enumerate(chain_targets.values(), 1):
    # Input from the prompt names; the selection prompt is first.
    def chain_reply(prompt):
        if prompt.startswith("Select"):
            return str(mode)
        return str(chain[prompt.split()[0]])
    source = ROOT / "THCHAIN.py"
    captured = StringIO()
    with patch("builtins.input", side_effect=chain_reply), redirect_stdout(captured):
        exec(compile(source.read_text(), str(source), "exec"),
             {"__name__": "__main__"})
    text = captured.getvalue()
    assert all(len(line) <= 30 for line in text.splitlines()), text
    check_close(result(text), expected)

# Stress uses MPa; modulus uses GPa and must scale by 1000.
shock = {"dT": 100.0 * (1.0 - 0.3) / (200.0 * 1000 * 1.2e-5),
         "sigma": 100.0, "nu": 0.3, "E": 200.0, "alpha": 1.2e-5}
for mode, key in enumerate(("dT", "sigma", "nu", "E", "alpha"), 1):
    def shock_reply(prompt):
        if prompt.startswith("Select"):
            return str(mode)
        return str(shock[prompt.split()[0]])
    source = ROOT / "SHOCK.py"
    captured = StringIO()
    with patch("builtins.input", side_effect=shock_reply), redirect_stdout(captured):
        exec(compile(source.read_text(), str(source), "exec"),
             {"__name__": "__main__"})
    text = captured.getvalue()
    assert all(len(line) <= 30 for line in text.splitlines()), text
    check_close(result(text), shock[key])

# Check BCC and FCC constants, nm-to-cm conversion, and each inverse.
na = 6.02214076e23
for crystal, count, factor in (("1", 2.0, 4.0 / (3.0 ** 0.5)),
                               ("2", 4.0, 2.0 * (2.0 ** 0.5))):
    radius = 0.14
    mass = 55.845
    cell = factor * radius * 1e-7
    density = count * mass / (cell ** 3 * na)
    for mode, expected in ((1, density), (2, radius), (3, mass)):
        values = {"rho": density, "R": radius, "A": mass}
        def density_reply(prompt):
            if prompt.startswith("Select 1-2"):
                return crystal
            if prompt.startswith("Select"):
                return str(mode)
            return str(values[prompt.split()[0]])
        source = ROOT / "DENSITY.py"
        captured = StringIO()
        with patch("builtins.input", side_effect=density_reply), \
                redirect_stdout(captured):
            exec(compile(source.read_text(), str(source), "exec"),
                 {"__name__": "__main__"})
        text = captured.getvalue()
        assert all(len(line) <= 30 for line in text.splitlines()), text
        check_close(result(text), expected)

# Check invalid inputs and cases with no unique inverse.
assert "k must" in run("THCHAIN", [1, 0, 1, 1])
assert "No unique" in run("THCHAIN", [5, 1, 2, 0, 1])
assert "nu must" in run("SHOCK", [1, 100, 0.8, 200, 0.00001])
assert "No unique" in run("SHOCK", [4, 0, 100, 0.3, 200, 1e-5])
assert "Select BCC or FCC" in run("DENSITY", [1, 3])
assert "R must" in run("DENSITY", [1, 1, 0, 55])
assert "Invalid values" in run("THCHAIN", [1, "bad", 2, 3])

for filename in ("THCHAIN.py", "SHOCK.py", "DENSITY.py"):
    compile((ROOT / filename).read_text(), filename, "exec")
print("New materials solver checks passed.")
