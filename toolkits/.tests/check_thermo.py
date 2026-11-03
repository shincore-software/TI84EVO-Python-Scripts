import sys
sys.dont_write_bytecode = True
# Check import safety and one calculation for each tool.
import builtins
import contextlib
import importlib.util
import io
from math import exp
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "thermo"
CASES = {
    "activity_coefficients.py": ("1\n0.5\n2\n", "gamma 1:"),
    "antoine_equation.py": ("1\n0\n0\n1\n300\n", "Pressure P:"),
    "azeotrope.py": ("1\n2\n1\n1\n1\n", "alpha at x1=0:"),
    "bilinear_interpolation.py": ("0\n1\n0\n1\n0\n1\n2\n3\n0.5\n0.5\n", "Interpolated z:"),
    "bubble_pressure.py": ("1\n1\n1\n1\n1\n", "Bubble pressure:"),
    "bubble_temperature.py": ("1\n1\n100\n300\n1\n1\n5\n1000\n0\n", "Bubble temperature:"),
    "dew_pressure.py": ("1\n1\n1\n1\n1\n", "Dew pressure:"),
    "dew_temperature.py": ("1\n1\n100\n300\n1\n1\n5\n1000\n0\n", "Dew temperature:"),
    "excess_gibbs_temperature.py": ("8\n300\n350\n0\n100\n", "Estimated end GE/RT:"),
    "flash_solver.py": ("2\n0.5\n2\n0.5\n0.5\n", "Vapor fraction V:"),
    "gibbs_duhem_check.py": ("1\n0.5\n1\n1\n1\n1\n", "Mean residual:"),
    "henry_law.py": ("1\n2\n0.5\n4\n", "y:"),
    "infinite_dilution.py": ("1\n1\n2\n1\n", "Henry constant H:"),
    "linear_interpolation.py": ("0\n0\n1\n1\n0.5\n", "Interpolated y:"),
    "poynting_factor.py": ("1\n1\n2\n1\n1\n300\n", "Poynting factor:"),
    "stability_check.py": ("0.5\n0\n", "Stability curvature:"),
}

NUMERIC = {
    "activity_coefficients.py": exp(.5),
    "antoine_equation.py": 1,
    "azeotrope.py": 2,
    "bilinear_interpolation.py": 1.5,
    "bubble_pressure.py": 1,
    "bubble_temperature.py": 200,
    "dew_pressure.py": 1,
    "dew_temperature.py": 200,
    "excess_gibbs_temperature.py": 100/8*(1/350-1/300),
    "flash_solver.py": .5,
    "gibbs_duhem_check.py": 0,
    "henry_law.py": 1,
    "infinite_dilution.py": exp(2),
    "linear_interpolation.py": .5,
    "poynting_factor.py": exp(1/300),
    "stability_check.py": 4,
}

# Include every Python tool in the coverage check.
files = sorted(p.name for p in ROOT.glob("*.py") if p.name != "check_thermo.py")
assert set(files) == set(CASES), "Update CASES for each tool file"

for name in files:
    path = ROOT / name
    spec = importlib.util.spec_from_file_location("thermo_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    captured = io.StringIO()
    with patch.object(builtins, "input", side_effect=AssertionError("import called input")), contextlib.redirect_stdout(captured):
        spec.loader.exec_module(module)
    assert captured.getvalue() == "", name + " printed during import"
    assert callable(module.run), name + " has no run()"

    script_input, expected = CASES[name]
    for repeat in range(2):
        values = iter(script_input.splitlines())
        output = io.StringIO()
        with patch.object(builtins, "input", side_effect=lambda prompt="": next(values)), contextlib.redirect_stdout(output):
            module.run()
        assert expected in output.getvalue(), name + " failed run " + str(repeat + 1) + ": " + output.getvalue()
        lines = output.getvalue().splitlines()
        actual = float(lines[lines.index(expected) + 1])
        assert abs(actual - NUMERIC[name]) <= 1e-6 * max(1, abs(NUMERIC[name])), (name, actual, NUMERIC[name])

print("Checked import safety and two runs for " + str(len(files)) + " tools.")



