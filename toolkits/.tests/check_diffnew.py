"""Check diffusion modes and display limits on desktop Python."""
import contextlib
import io
import math
import os
import sys
from unittest.mock import patch

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "toolkits", "materials_load"))
import DIFFUSE


def run_inputs(values):
    out = io.StringIO()
    with patch("builtins.input", side_effect=values), contextlib.redirect_stdout(out):
        DIFFUSE.run()
    return out.getvalue()


def result_value(output, label):
    lines = output.splitlines()
    i = lines.index(label)
    return float(lines[i + 1])


def close(actual, expected, rel=1e-7):
    assert abs(actual - expected) <= rel * max(1e-300, abs(expected)), (actual, expected)


def main():
    # Keep the established mode 1 input sequence and result.
    out = run_inputs(["1", "2.0", "10000", "300"])
    close(result_value(out, "D (m^2/s):"), 2.0 * math.exp(-10000 / (8.314 * 300)))

    # Check the established concentration solver's C path and unit choices.
    out = run_inputs(["6", "1", "1", "3", "0.01", "100", "1e-5"])
    expected_c = 1.0 + DIFFUSE.erfc_approx(0.01 / (2 * math.sqrt(1e-5 * 100))) * 2.0
    close(result_value(out, "C (kg/m^3):"), expected_c, rel=1e-7)
    for label in ("1: C (kg/m^3)", "4: x (m)", "5: t (s)", "6: D (m^2/s)"):
        assert label in out

    # Celsius forward and inverse Arrhenius paths.
    out = run_inputs(["7", "1", "1e-6", "50000", "100"])
    d_value = result_value(out, "D (m^2/s):")
    close(d_value, 1e-6 * math.exp(-50000 / (8.314 * 373.15)))
    out = run_inputs(["7", "2", str(d_value), "1e-6", "50000"])
    close(result_value(out, "T (deg C):"), 100.0)

    # Recover temperature from a transient concentration profile.
    temp_k = 500.0
    d0 = 1e-6
    qd = 20000.0
    depth = 0.01
    time_s = 1000.0
    diff = d0 * math.exp(-qd / (8.314 * temp_k))
    c0, cs = 1.0, 3.0
    z = depth / (2 * math.sqrt(diff * time_s))
    c = c0 + math.erfc(z) * (cs - c0)
    out = run_inputs(["8", str(d0), str(qd), str(depth), str(time_s), str(c), str(c0), str(cs)])
    close(result_value(out, "T (K):"), temp_k, rel=2e-4)

    # Check the 11-line main menu and 30-character line limit.
    out = run_inputs(["bad"])
    menu = out.splitlines()[:11]
    assert len(menu) == 11, menu
    assert all(len(line) <= 30 for line in menu), menu
    print("Diffusion checks passed")


if __name__ == "__main__":
    main()
