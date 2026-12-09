# t=x^2*rho*cp/(2*k); a=k/(rho*cp)


def _run():
    print("Thermal chain")
    print("a=k/(rho*cp)")
    print("t=x^2/(2*a)")
    print("1: a (m^2/s)")
    print("2: t (s)")
    print("3: x (m)")
    print("4: k (W/(m*K))")
    print("5: rho (kg/m3)")
    print("6: cp (J/(kg*K))")
    mode = input("Select 1-6: ")
    if mode not in ("1", "2", "3", "4", "5", "6"):
        print("Select 1-6")
        return
    if mode != "4":
        k = float(input("k W/(m*K): "))
        if k <= 0:
            print("k must be > 0")
            return
    if mode != "5":
        rho = float(input("rho kg/m3: "))
        if rho <= 0:
            print("rho must be > 0")
            return
    if mode != "6":
        cp = float(input("cp J/(kg*K): "))
        if cp <= 0:
            print("cp must be > 0")
            return
    if mode in ("2", "4", "5", "6"):
        x = float(input("x m: "))
        if x < 0:
            print("x must be >= 0")
            return
    if mode in ("3", "4", "5", "6"):
        t = float(input("t s: "))
        if t <= 0:
            print("t must be > 0")
            return
    if mode in ("1", "2", "3"):
        a = k / (rho * cp)
    if mode == "1":
        result = k / (rho * cp)
        label = "a (m^2/s)"
    elif mode == "2":
        result = x * x / (2.0 * a)
        label = "t (s)"
    elif mode == "3":
        result = (2.0 * a * t) ** 0.5
        label = "x (m)"
    elif mode == "4":
        if x == 0:
            print("No valid result")
            return
        result = x * x * rho * cp / (2.0 * t)
        label = "k W/(m*K)"
    elif mode == "5":
        if x == 0:
            print("No unique result")
            return
        result = 2.0 * k * t / (x * x * cp)
        label = "rho kg/m3"
    else:
        if x == 0:
            print("No unique result")
            return
        result = 2.0 * k * t / (x * x * rho)
        label = "cp J/(kg*K)"
    if mode in ("2", "3"):
        print("a (m^2/s)=\n" + str(a))
    print(label + "=\n" + str(result))


def run():
    try:
        _run()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Invalid values")


if __name__ == "__main__":
    run()
