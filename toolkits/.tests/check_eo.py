"""Check new electrochemistry and optics solvers on desktop Python."""
import sys
sys.dont_write_bytecode = True
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import importlib.util
import math

ROOT = Path(__file__).resolve().parents[1] / "materials_load"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ui(name, answers):
    output = StringIO()
    values = iter(str(x) for x in answers)
    last_line = [0]
    def reply(prompt):
        assert len(prompt) <= 30, prompt
        if prompt in ("Solve: ", "Select: "):
            lines = output.getvalue().splitlines()
            assert len(lines) - last_line[0] + 1 <= 11
        last_line[0] = len(output.getvalue().splitlines())
        return next(values)
    with patch("builtins.input", side_effect=reply), redirect_stdout(output):
        load(name).run()
    text = output.getvalue()
    assert all(len(line) <= 30 for line in text.splitlines()), (name, text)
    return text


def close(actual, expected):
    assert abs(actual - expected) <= 1e-8 * max(1e-300, abs(expected)), (actual, expected)


# Imports must not print or request input.
for name in ("NERCELL", "PLATE", "OPTICS", "FIBER"):
    out = StringIO()
    with patch("builtins.input", side_effect=AssertionError("input during import")), redirect_stdout(out):
        mod = load(name)
    assert out.getvalue() == "" and callable(mod.run)

n = load("NERCELL")
v = [.0, .5, -.1, 298.15, 2, 10]
e = .5 - (-.1) - 8.314 * 298.15 / (2 * 96485) * math.log(10)
close(n.solve(0, v[:]), e)
close(n.solve(1, [e, 0, -.1, 298.15, 2, 10]), .5)
close(n.solve(2, [e, .5, 0, 298.15, 2, 10]), -.1)
close(n.solve(3, [e, .5, -.1, 25, 2, 10], "C"), 25)
close(n.solve(4, [e, .5, -.1, 298.15, 0, 10]), 2)
close(n.solve(5, [e, .5, -.1, 298.15, 2, 0]), 10)
try:
    n.solve(0, [0, .5, -.1, 298, 2, 0])
    assert False
except ValueError:
    pass

p = load("PLATE")
m = 2 * 3600 * .0635 / (2 * 96485)
base = [m, 2, 1, .0635, 2, 8900, .01, m/(8900*.01)]
for k, expected in enumerate(base[:5]):
    close(p.solve(k, base[:], "h"), expected)
close(p.solve(5, base[:]), 8900)
close(p.solve(6, base[:]), .01)
close(p.solve(7, base[:]), m/(8900*.01))
try:
    p.solve(0, [0, 2, 1, .06, 2, 0, .01, 0])
    assert False
except ValueError:
    pass

o = load("OPTICS")
r = ((1.5 - 1) / (1.5 + 1)) ** 2
close(o.reflect(0, [0, 1.5]), r)
close(o.reflect(1, [r, 0]), 1.5)
close(o.reflect(1, [r, 0], 2), 1/1.5)
val = [0, 10, .2, 3]
target = 10 * math.exp(-.6)
close(o.transmit(0, val[:]), target)
close(o.transmit(1, [target, 0, .2, 3]), 10)
close(o.transmit(2, [target, 10, 0, 3]), .2)
close(o.transmit(3, [target, 10, .2, 0]), 3)
with_r = target * (1 - r) ** 2
close(o.transmit(0, [0, 10, .2, 3], [1.5]), with_r)
try:
    o.reflect(0, [0, 0])
    assert False
except ValueError:
    pass

f = load("FIBER")
close(f.critical(1.5, 1.0), math.degrees(math.asin(2/3)))
close(f.acceptance(1.5, 1.0, 1.5), math.degrees(math.asin(math.sqrt(1.25)/1.5)))
close(f.solve_critical(1, [math.degrees(math.asin(2/3)), 0, 1.0]), 1.5)
close(f.solve_critical(2, [math.degrees(math.asin(2/3)), 1.5, 0]), 1.0)
a = f.acceptance(1.5, 1.0, 1.5)
close(f.solve_accept(1, [a, 0, 1.0, 1.5]), 1.5)
close(f.solve_accept(2, [a, 1.5, 0, 1.5]), 1.0)
close(f.solve_accept(3, [a, 1.5, 1.0, 0]), 1.5)
for call in (lambda: f.critical(1, 1), lambda: f.acceptance(1, 2, 1),
             lambda: f.acceptance(2, 1, .1)):
    try:
        call()
        assert False
    except ValueError:
        pass

assert "Ecell V =" in ui("NERCELL", ["1", "1", ".5", "-.1", "298.15", "2", "10"])
assert "thickness m =" in ui("PLATE", ["1", "1", "2", "3600", ".0635", "2", "8900", ".01"])
thick = m/(8900*.01)
rho_ui = ui("PLATE", ["6", "1", "2", "3600", ".0635", "2", ".01", str(thick)])
assert "rho kg/m^3 =" in rho_ui and "8900" in rho_ui
assert "I no reflection W/m^2 =" in ui("OPTICS", ["3", "10", ".2", "3", "1.5"])
assert "angle deg =" in ui("FIBER", ["1", "1", "1.5", "1"])

# Exercise each numbered target in the text menus.
for k, expected in enumerate([e, .5, -.1, 298.15, 2, 10]):
    answers = [str(k + 1)]
    if k != 3:
        answers.append("1")
    answers += [str(x) for i, x in enumerate([e, .5, -.1, 298.15, 2, 10]) if i != k]
    if k == 3:
        answers.append("1")
    text = ui("NERCELL", answers)
    close(float(text.strip().splitlines()[-1]), expected)

plate_values = [m, 2, 1, .0635, 2, 8900, .01, thick]
for k in range(8):
    answer_values = plate_values[:]
    if k in (5, 6, 7):
        answer_values[0] = 2 * 3600 * .0635 / (2 * 96485)
    required = ([1, 2, 3, 4, 5, 6] if k == 0 else
                [0, 1, 2, 3, 4] if k < 5 else
                [1, 2, 3, 4, 6, 7] if k == 5 else
                [1, 2, 3, 4, 5, 7] if k == 6 else
                [1, 2, 3, 4, 5, 6])
    if k < 5:
        required = [i for i in required if i != k]
    answers = [str(k + 1), "3"]
    answers += [str(answer_values[i]) for i in required]
    text = ui("PLATE", answers)
    labels = ["m kg =", "I A =", "t h =", "M kg/mol =", "z no units =",
              "rho kg/m^3 =", "A m^2 =", "x m ="]
    lines = text.splitlines()
    close(float(lines[lines.index(labels[k]) + 1]), plate_values[k])

opt_cases = [
    ["1", "1.5"], ["2", str(r), "1"],
    ["3", "10", ".2", "3", "1.5"],
    ["4", "1", str(target), ".2", "3"],
    ["5", "1", str(target), "10", "3"],
    ["6", "1", str(target), "10", ".2"],
]
for answers in opt_cases:
    ui("OPTICS", answers)

fiber_cases = [
    ["1", "1", "1.5", "1"], ["1", "2", str(math.degrees(math.asin(2/3))), "1"],
    ["1", "3", str(math.degrees(math.asin(2/3))), "1.5"],
    ["2", "1", "1.5", "1", "1.5"],
    ["2", "2", str(a), "1", "1.5"],
    ["2", "3", str(a), "1.5", "1.5"],
    ["2", "4", str(a), "1.5", "1"],
]
for answers in fiber_cases:
    ui("FIBER", answers)
print("Electrochemistry and optics checks passed")
