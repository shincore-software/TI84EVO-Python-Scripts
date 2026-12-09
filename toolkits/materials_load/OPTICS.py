# R=((n-1)/(n+1))^2; I=I0*exp(-beta*x)
"""Solve simple reflection and transmission values."""
import math


def reflect(k, values, branch=1):
    """Solve R or n for normal incidence at one interface."""
    r, n = values
    if k == 0:
        if n <= 0: raise ValueError("n must be > 0")
        r = ((n - 1) / (n + 1)) ** 2
        values[0] = r
    else:
        if r < 0 or r >= 1: raise ValueError("R must be 0 to <1")
        q = math.sqrt(r)
        if branch == 2:
            values[1] = (1 - q) / (1 + q)
        else:
            values[1] = (1 + q) / (1 - q)
    return values[k]


def transmit(k, values, interfaces=0):
    """Solve I, I0, beta, or x for the selected interface count."""
    intensity, initial, beta, distance = values
    if initial < 0 or intensity < 0:
        raise ValueError("Intensity must be >= 0")
    if beta < 0 or distance < 0:
        raise ValueError("beta and x must be >= 0")
    loss = 1.0
    if interfaces:
        if interfaces[0] <= 0: raise ValueError("n must be > 0")
        r = ((interfaces[0] - 1) / (interfaces[0] + 1)) ** 2
        loss = (1 - r) ** 2
    if k == 0:
        values[0] = initial * math.exp(-beta * distance) * loss
    elif k == 1:
        den = math.exp(-beta * distance) * loss
        if den == 0: raise ValueError("No unique I0")
        values[1] = intensity / den
    elif k == 2:
        if distance == 0: raise ValueError("No unique beta")
        if initial == 0: raise ValueError("I0 must be > 0")
        den = intensity / (initial * loss)
        if den <= 0 or den > 1: raise ValueError("No physical beta")
        values[2] = -math.log(den) / distance
    else:
        if initial == 0: raise ValueError("I0 must be > 0")
        den = intensity / (initial * loss)
        if beta == 0: raise ValueError("No unique x")
        if den <= 0 or den > 1: raise ValueError("No physical x")
        values[3] = -math.log(den) / beta
    return values[k]


def main():
    print("Optics")
    print("R=((n-1)/(n+1))^2")
    print("1: R (no units)")
    print("2: n (no units)")
    print("3: I (W/m^2)")
    print("4: I0 (W/m^2)")
    print("5: beta (1/m)")
    print("6: x (m)")
    u = input("Solve: ")
    if u not in ("1", "2", "3", "4", "5", "6"):
        print("Bad choice")
        return
    k = int(u) - 1
    if k < 2:
        v = [0.0, 0.0]
        try:
            if k == 0:
                v[1] = float(input("n (no units): "))
            else:
                v[0] = float(input("R (no units): "))
            branch = 1
            if k == 1:
                print("1: n >= 1")
                print("2: n <= 1")
                branch = input("Select: ")
                if branch not in ("1", "2"):
                    print("Bad choice")
                    return
                branch = int(branch)
            print(("R" if k == 0 else "n") + " no units =")
            print(reflect(k, v, branch))
        except ValueError as err:
            print("Enter valid values")
        return
    labels = ["I", "I0", "beta", "x"]
    units = ["W/m^2", "W/m^2", "1/m", "m"]
    vals = [0.0] * 4
    try:
        if k == 2:
            vals[1] = float(input("I0 W/m^2: "))
            vals[2] = float(input("beta 1/m: "))
            vals[3] = float(input("x m: "))
            n = float(input("n (no units): "))
            vals[0] = transmit(0, vals[:], 0)
            refl = transmit(0, vals[:], [n])
            print("R (no units):")
            print(reflect(0, [0.0, n]))
            print("I no reflection W/m^2 =")
            print(vals[0])
            print("I two interfaces W/m^2 =")
            print(refl)
            return
        print("Transmission inverse")
        print("1: no interface loss")
        print("2: two interface losses")
        loss = input("Select: ")
        if loss not in ("1", "2"):
            print("Bad choice")
            return
        for i in range(4):
            if i != k - 2:
                vals[i] = float(input(labels[i] + " " + units[i] + ": "))
        n = None
        if loss == "2":
            n = float(input("n (no units): "))
        print(labels[k - 2] + " " + units[k - 2] + " =")
        print(transmit(k - 2, vals, [n] if n is not None else 0))
    except ValueError:
        print("Enter valid values")


def run():
    try:
        main()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Check inputs and numeric range")


if __name__ == "__main__":
    run()
