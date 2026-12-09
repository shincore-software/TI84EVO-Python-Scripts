# Ecell=(Ecat0-Ean0)-R*T/(z*F)*ln(Q)
"""Solve one value in the Nernst cell equation."""
import math

R = 8.314
F = 96485


def solve(k, v, temp_unit="K"):
    """Return one solved value. T uses K or deg C at the interface."""
    e, c, a, t, z, q = v
    tk = t + 273.15 if temp_unit == "C" else t
    if k != 3 and tk <= 0:
        raise ValueError("T must be above 0 K")
    if k not in (4,) and z <= 0:
        raise ValueError("z must be > 0")
    if k != 5 and q <= 0:
        raise ValueError("Q must be > 0")
    d = 0.0
    if k in (0, 1, 2):
        d = R * tk / (z * F) * math.log(q)
    if k == 0:
        v[0] = c - a - d
    elif k == 1:
        v[1] = e + a + d
    elif k == 2:
        v[2] = c - e - d
    elif k == 3:
        den = R * math.log(q)
        if den == 0:
            raise ValueError("No unique T")
        tk = (c - a - e) * z * F / den
        if tk <= 0:
            raise ValueError("No physical T")
        v[3] = tk - 273.15 if temp_unit == "C" else tk
    elif k == 4:
        den = (c - a - e) * F
        if den == 0:
            raise ValueError("No unique z")
        v[4] = R * tk * math.log(q) / den
        if v[4] <= 0:
            raise ValueError("No physical z")
    else:
        x = (c - a - e) * z * F / (R * tk)
        try:
            v[5] = math.exp(x)
        except OverflowError:
            raise ValueError("Q is too large")
        if v[5] == 0:
            raise ValueError("Q is too small")
    return v[k]


def main():
    print("Nernst cell voltage")
    print("E=(Ec0-Ea0)-RT/(zF)lnQ")
    print("1: Ecell (V)")
    print("2: Ecat0 (V)")
    print("3: Ean0 (V)")
    print("4: T (K or deg C)")
    print("5: z (no units)")
    print("6: Q (no units)")
    u = input("Solve: ")
    if u not in ("1", "2", "3", "4", "5", "6"):
        print("Bad choice")
        return
    k = int(u) - 1
    names = ["Ecell", "Ecat0", "Ean0", "T", "z", "Q"]
    units = ["V", "V", "V", "K or deg C", "no units", "no units"]
    v = [0.0] * 6
    tu = "K"
    if k != 3:
        print("1: K")
        print("2: deg C")
        tu = input("T unit: ")
        if tu not in ("1", "2"):
            print("Bad choice")
            return
        tu = "C" if tu == "2" else "K"
    try:
        for i in range(6):
            if i != k:
                label = "deg C" if i == 3 and tu == "C" else "K" if i == 3 else units[i]
                v[i] = float(input(names[i] + " " + label + ": "))
    except ValueError:
        print("Enter a number")
        return
    if k == 3:
        print("1: K")
        print("2: deg C")
        tu = input("T unit: ")
        if tu not in ("1", "2"):
            print("Bad choice")
            return
        tu = "C" if tu == "2" else "K"
    try:
        ans = solve(k, v, tu)
        unit = ("deg C" if tu == "C" else "K") if k == 3 else units[k]
        print(names[k] + " " + unit + " =")
        print(ans)
    except ValueError as err:
        print(str(err))


def run():
    try:
        main()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Check inputs and numeric range")


if __name__ == "__main__":
    run()
