# dT=sigma*(1-nu)/(E*alpha); E is entered in GPa


def _run():
    print("Shock temperature")
    print("dT=sigma*(1-nu)/")
    print("(E*alpha)")
    print("1: dT (K)")
    print("2: sigma (MPa)")
    print("3: nu (no units)")
    print("4: E (GPa)")
    print("5: alpha (1/K)")
    print("nu: -1 < nu < 0.5")
    mode = input("Select 1-5: ")
    if mode not in ("1", "2", "3", "4", "5"):
        print("Select 1-5")
        return
    if mode != "1":
        dt = float(input("dT K: "))
        if dt < 0:
            print("dT must be >= 0")
            return
    if mode != "2":
        stress = float(input("sigma MPa: "))
        if stress <= 0:
            print("sigma must be > 0")
            return
    if mode != "3":
        nu = float(input("nu (no units): "))
        if nu <= -1 or nu >= 0.5:
            print("nu must be -1 to <0.5")
            return
    if mode != "4":
        e = float(input("E GPa: "))
        if e <= 0:
            print("E must be > 0")
            return
    if mode != "5":
        alpha = float(input("alpha 1/K: "))
        if alpha <= 0:
            print("alpha must be > 0")
            return
    if mode in ("4", "5") and dt == 0:
        print("No unique result")
        return
    if mode == "1":
        result = stress * (1.0 - nu) / (e * 1000.0 * alpha)
        label = "dT K"
    elif mode == "2":
        result = dt * e * 1000.0 * alpha / (1.0 - nu)
        if result <= 0:
            print("No valid result")
            return
        label = "sigma MPa"
    elif mode == "3":
        result = 1.0 - dt * e * 1000.0 * alpha / stress
        if result <= -1 or result >= 0.5:
            print("No valid result")
            return
        label = "nu (no units)"
    elif mode == "4":
        result = stress * (1.0 - nu) / (dt * alpha) / 1000.0
        label = "E GPa"
    else:
        result = stress * (1.0 - nu) / (dt * e * 1000.0)
        label = "alpha 1/K"
    print(label + "=\n" + str(result))


def run():
    try:
        _run()
    except (ValueError, ZeroDivisionError, OverflowError):
        print("Invalid values")


if __name__ == "__main__":
    run()
