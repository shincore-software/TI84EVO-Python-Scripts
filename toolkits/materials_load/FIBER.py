# theta_c=asin(n2/n1); theta_a=asin(sqrt(n1^2-n2^2)/n0)
"""Solve fiber critical and acceptance angles."""
import math


def critical(n1, n2):
    if n1 <= 0 or n2 < 0 or n2 >= n1:
        raise ValueError("Need n1 > n2 >= 0")
    return math.asin(n2 / n1) * 180 / math.pi


def acceptance(n1, n2, n0):
    if n1 <= n2 or n2 < 0 or n0 <= 0:
        raise ValueError("Need n1 > n2 >= 0")
    q = math.sqrt(n1 * n1 - n2 * n2) / n0
    if q > 1: raise ValueError("No acceptance angle")
    return math.asin(q) * 180 / math.pi


def solve_critical(k, v):
    """Solve theta_c, n1, or n2. Angle is in degrees."""
    angle, n1, n2 = v
    if k == 0: v[0] = critical(n1, n2)
    elif k == 1:
        if angle <= 0 or angle >= 90: raise ValueError("Angle must be 0 to 90")
        if n2 < 0: raise ValueError("n2 must be >= 0")
        v[1] = n2 / math.sin(angle * math.pi / 180)
    else:
        if angle < 0 or angle >= 90: raise ValueError("Angle must be 0 to <90")
        if n1 <= 0: raise ValueError("n1 must be > 0")
        v[2] = n1 * math.sin(angle * math.pi / 180)
    return v[k]


def solve_accept(k, v):
    """Solve theta_a, n1, n2, or n0. Angle is in degrees."""
    angle, n1, n2, n0 = v
    if k == 0: v[0] = acceptance(n1, n2, n0)
    else:
        if angle < 0 or angle >= 90: raise ValueError("Angle must be 0 to <90")
        if k != 3 and n0 <= 0: raise ValueError("n0 must be > 0")
        q = n0 * math.sin(angle * math.pi / 180)
        if k == 1:
            if n2 < 0: raise ValueError("n2 must be >= 0")
            v[1] = math.sqrt(q * q + n2 * n2)
        elif k == 2:
            if n1 < q: raise ValueError("No real n2")
            v[2] = math.sqrt(n1 * n1 - q * q)
        else:
            if n1 <= n2: raise ValueError("Need n1 > n2")
            if angle == 0: raise ValueError("No finite n0")
            v[3] = math.sqrt(n1 * n1 - n2 * n2) / math.sin(angle * math.pi / 180)
        if k in (1, 2) and v[1] <= v[2]:
            raise ValueError("Need n1 > n2")
    return v[k]


def _run():
    print("Fiber angles")
    print("Choose equation")
    print("1: critical angle")
    print("2: acceptance angle")
    mode = input("Select: ")
    if mode not in ("1", "2"):
        print("Bad choice")
        return
    if mode == "1":
        print("theta=asin(n2/n1)")
        print("1: angle (deg)")
        print("2: n1 (no units)")
        print("3: n2 (no units)")
        u = input("Solve: ")
        if u not in ("1", "2", "3"):
            print("Bad choice"); return
        k = int(u) - 1
        v = [0.0] * 3
        labels = ["angle", "n1", "n2"]
        units = ["deg", "no units", "no units"]
        for i in range(3):
            if i != k: v[i] = float(input(labels[i] + " " + units[i] + ": "))
        try:
            print(labels[k] + " " + units[k] + " =")
            print(solve_critical(k, v))
        except ValueError as err: print(str(err))
    else:
        print("theta=asin(sqrt(n1^2-n2^2)/n0)")
        print("1: angle (deg)")
        print("2: n1 (no units)")
        print("3: n2 (no units)")
        print("4: n0 (no units)")
        u = input("Solve: ")
        if u not in ("1", "2", "3", "4"):
            print("Bad choice"); return
        k = int(u) - 1
        v = [0.0] * 4
        labels = ["angle", "n1", "n2", "n0"]
        units = ["deg", "no units", "no units", "no units"]
        for i in range(4):
            if i != k: v[i] = float(input(labels[i] + " " + units[i] + ": "))
        try:
            print(labels[k] + " " + units[k] + " =")
            print(solve_accept(k, v))
        except ValueError as err: print(str(err))


def main():
    try:
        _run()
    except ValueError:
        print("Enter a number")


def run():
    try:
        main()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Check inputs and numeric range")


if __name__ == "__main__":
    run()
