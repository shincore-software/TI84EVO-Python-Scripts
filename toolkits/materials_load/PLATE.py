# m=I*t*M/(z*F); thickness=m/(rho*A)
"""Solve electroplating mass or thickness values."""
F = 96485


def solve(k, v, time_unit="s"):
    """Solve mass, current, time, molar mass, z, density, area, or thickness."""
    factor = {"s": 1.0, "min": 60.0, "h": 3600.0}[time_unit]
    m, current, t, molar, z, rho, area, thick = v
    ts = t * factor
    if k != 2 and ts <= 0:
        raise ValueError("t must be > 0")
    if k != 1 and current <= 0:
        raise ValueError("I must be > 0 A")
    if k != 0 and m < 0:
        raise ValueError("m must be >= 0 kg")
    if k != 3 and molar <= 0:
        raise ValueError("M must be > 0 kg/mol")
    if k != 4 and z <= 0:
        raise ValueError("z must be > 0")
    if k in (0, 6, 7) and rho <= 0:
        raise ValueError("rho must be > 0 kg/m^3")
    if k in (0, 5, 7) and area <= 0:
        raise ValueError("A must be > 0 m^2")
    if k in (5, 6) and thick <= 0:
        raise ValueError("x must be > 0 m")
    if k == 0:
        v[0] = current * ts * molar / (z * F)
    elif k == 1:
        den = ts * molar
        if den == 0: raise ValueError("No unique I")
        v[1] = m * z * F / den
    elif k == 2:
        den = current * molar
        if den == 0: raise ValueError("No unique t")
        v[2] = m * z * F / den / factor
        if v[2] <= 0: raise ValueError("No physical t")
    elif k == 3:
        den = current * ts
        if den == 0: raise ValueError("No unique M")
        v[3] = m * z * F / den
        if v[3] <= 0: raise ValueError("No physical M")
    elif k == 4:
        den = m * F
        if den == 0: raise ValueError("No unique z")
        v[4] = current * ts * molar / den
        if v[4] <= 0: raise ValueError("No physical z")
    elif k == 5:
        v[5] = m / (thick * area)
    elif k == 6:
        v[6] = m / (rho * thick)
    else:
        v[7] = m / (rho * area)
    return v[k]


def main():
    print("Plate mass and thickness")
    print("m=ItM/(zF); x=m/(rhoA)")
    print("1: m (kg)")
    print("2: I (A)")
    print("3: t (s/min/h)")
    print("4: M (kg/mol)")
    print("5: z (no units)")
    print("6: rho (kg/m^3)")
    print("7: A (m^2)")
    print("8: x (m)")
    u = input("Solve: ")
    if u not in ("1", "2", "3", "4", "5", "6", "7", "8"):
        print("Bad choice")
        return
    k = int(u) - 1
    names = ["m", "I", "t", "M", "z", "rho", "A", "x"]
    units = ["kg", "A", "time", "kg/mol", "no units", "kg/m^3", "m^2", "m"]
    print("Time unit")
    print("1: s")
    print("2: min")
    print("3: h")
    tu = input("Select: ")
    if tu not in ("1", "2", "3"):
        print("Bad choice")
        return
    time_unit = ["s", "min", "h"][int(tu) - 1]
    units[2] = time_unit
    v = [0.0] * 8
    if k == 0:
        required = [1, 2, 3, 4, 5, 6]
    elif k in (1, 2, 3, 4):
        required = [0, 1, 2, 3, 4]
        required.remove(k)
    elif k == 5:
        required = [1, 2, 3, 4, 6, 7]
    elif k == 6:
        required = [1, 2, 3, 4, 5, 7]
    else:
        required = [1, 2, 3, 4, 5, 6]
    try:
        for i in required:
            v[i] = float(input(names[i] + " " + units[i] + ": "))
    except ValueError:
        print("Enter a number")
        return
    try:
        if k in (5, 6, 7):
            factor = {"s": 1.0, "min": 60.0, "h": 3600.0}[time_unit]
            v[0] = v[1] * v[2] * factor * v[3] / (v[4] * F)
        ans = solve(k, v, time_unit)
        print(names[k] + " " + units[k] + " =")
        print(ans)
        if k == 0:
            print("thickness m =")
            print(ans / (v[5] * v[6]))
    except ValueError as err:
        print(str(err))


def run():
    try:
        main()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Check inputs and numeric range")


if __name__ == "__main__":
    run()
