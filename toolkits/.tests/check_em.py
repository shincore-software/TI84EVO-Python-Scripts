"""Desktop checks for electromagnetic materials solvers."""
import sys
sys.dont_write_bytecode = True
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "materials_load"
CASES = {
    "CARRIER": (["1", "2", "3", "4", "5"], [4.0, 0.25, 2.0, 3.0, 5.0]),
    "MAGNET": (["1", "2", "3", "4"], [2.0, 2.0, 2.0, 2.0]),
    "DIELECT": (["1", "2", "3"], [3.0, 2.0, 4.0]),
}


def run(name, answers):
    out = StringIO()
    values = iter(str(v) for v in answers)
    def reply(prompt):
        assert len(prompt) <= 30, prompt
        if prompt.startswith("Select"):
            assert len(out.getvalue().splitlines()) <= 11
        return next(values)
    with patch("builtins.input", side_effect=reply), \
            redirect_stdout(out):
        scope = {"__name__": "em_test"}
        source = (ROOT / (name + ".py")).read_text()
        exec(compile(source, name, "exec"), scope)
        scope["run"]()
    lines = out.getvalue().splitlines()
    assert all(len(line) <= 30 for line in lines), (name, lines)
    assert len(lines[:8]) <= 11
    return lines


def value(lines):
    return float(lines[-1])


def labeled(lines, label):
    return float(lines[lines.index(label) + 1])


# Constants and import safety
for name in CASES:
    scope = {"__name__": "em_test"}
    out = StringIO()
    with patch("builtins.input", side_effect=AssertionError), redirect_stdout(out):
        exec(compile((ROOT / (name + ".py")).read_text(), name, "exec"), scope)
    assert out.getvalue() == "" and callable(scope.get("run"))
assert scope.get("E") is None  # Each module has its own constants.
for name, key, expected in [("CARRIER", "E", 1.602176634e-19),
                            ("MAGNET", "MUB", 9.2740100783e-24),
                            ("MAGNET", "MU0", 1.25663706127e-6),
                            ("DIELECT", "EPS0", 8.8541878188e-12)]:
    ns = {"__name__": "em_test"}
    exec(compile((ROOT / (name + ".py")).read_text(), name, "exec"), ns)
    assert ns[key] == expected, (name, key)

# Each selected variable is checked against a known equation solution.
for name, (choices, expected) in CASES.items():
    for i, choice in enumerate(choices):
        if name == "CARRIER":
            kappa = str(1.602176634e-19 * 2 * (3 + 5))
            args = [["1", "2", "3", "5"], ["2", "2", "3", "5"],
                    ["3", kappa, "3", "5"],
                    ["4", kappa, "2", "5"],
                    ["5", kappa, "2", "3"]][i]
            exp = [1.602176634e-19 * 2 * 8,
                   1 / (1.602176634e-19 * 2 * 8),
                   2.0, 3.0, 5.0][i]
        elif name == "MAGNET":
            mu_b = 9.2740100783e-24
            mu_0 = 1.25663706127e-6
            args = [["1", "2", str(mu_b)], ["2", "2"],
                    ["3", "2", str(mu_b)], ["4", "2", "2"]][i]
            exp = [2.0, 2 * mu_0, 2.0, mu_b][i]
        else:
            eps = 8.8541878188e-12
            args = [["1", "2", "4"], ["2", str(0.5 * 2 * eps * 16), "4"],
                    ["3", str(0.5 * 2 * eps * 16), "2"]][i]
            if i == 0:
                args[2] = "4"
            exp = [eps * 16, 2.0, 4.0][i]
        lines = run(name, args)
        if name == "CARRIER" and i == 0:
            kappa = 1.602176634e-19 * 2 * 8
            rho = 1 / kappa
            assert abs(labeled(lines, "kappa S/m") - kappa) <= 1e-8 * kappa
            assert abs(labeled(lines, "rho ohm*m") - rho) <= 1e-8 * rho
            got = kappa
        elif name == "MAGNET" and i == 0:
            ms = 2.0
            bs = 2 * 1.25663706127e-6
            assert labeled(lines, "Ms A/m") == ms
            assert abs(labeled(lines, "Bs T") - bs) <= 1e-8 * bs
            got = ms
        else:
            got = value(lines)
        assert abs(got - exp) <= 1e-8 * max(1e-300, abs(exp)), (name, choice, got, exp)

for name, args, message in [
        ("CARRIER", ["2", "1", "0", "0"], "No unique rho"),
        ("MAGNET", ["4", "0", "0"], "No unique volume"),
        ("DIELECT", ["3", "1", "2"], "Eb V/m")]:
    assert message in "\n".join(run(name, args))
print("Electromagnetic checks passed")
