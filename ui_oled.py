# ui_oled.py
from machine import Pin, I2C
from ssd1306 import SSD1306_I2C
import uasyncio

WIDTH = 128
HEIGHT = 64
CHAR_H = 8
ROWS = HEIGHT // CHAR_H  # 8

def init_oled(scl_pin=27, sda_pin=26):
    i2c = I2C(1, scl=Pin(scl_pin), sda=Pin(sda_pin), freq=200000)
    devices = i2c.scan()
    if not devices:
        raise RuntimeError("No I2C device found. Check wiring/pins.")
    return SSD1306_I2C(WIDTH, HEIGHT, i2c, addr=devices[0])

class SimpleMenu:
    """
    Super simple config screen:
    - Up/Down selects item
    - Left/Right changes value
    - Enter toggles edit mode (optional, but useful)
    """
    def __init__(self, oled, buttons, items):
        self.oled = oled
        self.btn = buttons  # dict: {"L":Pin, "U":Pin, "R":Pin, "D":Pin, "E":Pin}
        self.items = items  # list of dicts: {"name":..., "get":..., "set":..., "step":...}
        self.sel = 0
        self.edit = False
        self._last = {k: 1 for k in self.btn}  # pull-ups: idle=1, pressed=0
        self._dirty = True

    def _pressed_edge(self, key):
        # edge detect: 1 -> 0 means "pressed"
        now = self.btn[key].value()
        was = self._last[key]
        self._last[key] = now
        return (was == 1 and now == 0)

    def handle_buttons(self):
        changed = False

        if self._pressed_edge("U"):
            self.sel = (self.sel - 1) % len(self.items)
            changed = True

        if self._pressed_edge("D"):
            self.sel = (self.sel + 1) % len(self.items)
            changed = True

        if self._pressed_edge("E"):
            self.edit = not self.edit
            changed = True

        if self.edit:
            item = self.items[self.sel]
            val = item["get"]()
            step = item.get("step", 1)

            if self._pressed_edge("L"):
                item["set"](val - step)
                changed = True

            if self._pressed_edge("R"):
                item["set"](val + step)
                changed = True

        if changed:
            self._dirty = True

    def draw_if_needed(self):
        if not self._dirty:
            return
        self._dirty = False

        self.oled.fill(0)
        # header
        self.oled.text("Config", 0, 0)
        self.oled.text("EDIT" if self.edit else "NAV", 80, 0)

        # show 6 lines of items (rows 1..6)
        start = max(0, self.sel - 2)
        end = min(len(self.items), start + 6)

        y = 8
        for i in range(start, end):
            prefix = ">" if i == self.sel else " "
            name = self.items[i]["name"]
            val = self.items[i]["get"]()
            line = "{}{:10} {:>4}".format(prefix, name[:10], val)
            self.oled.text(line, 0, y)
            y += 8

        # footer hints
        self.oled.text("U/D sel  E edit", 0, 56)
        self.oled.show()

async def ui_task(menu, period_ms=50):
    while True:
        menu.handle_buttons()
        menu.draw_if_needed()
        await uasyncio.sleep_ms(period_ms)
