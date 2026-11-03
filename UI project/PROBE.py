"""Check calculator UI module names."""

try:
    import ti_draw as draw
except Exception:
    draw = None

try:
    import ti_system as sys
except Exception:
    sys = None


def _show(name, ok):
    if ok:
        print(name + ": yes")
    else:
        print(name + ": no")


def run():
    """Check imports and requested callable names."""
    print("UI module check")
    _show("ti_draw", draw is not None)
    _show("ti_system", sys is not None)

    names = ("clear", "draw_text", "fill_rect", "set_color")
    for name in names:
        _show("draw." + name,
              draw is not None and callable(getattr(draw, name, None)))

    _show("sys.get_key",
          sys is not None and callable(getattr(sys, "get_key", None)))
    print("Names do not prove support")
    print("Do not press keys here")


run()
