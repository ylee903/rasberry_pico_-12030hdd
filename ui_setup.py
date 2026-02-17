# ui_setup.py
import pins
import config
import uasyncio
from ui_oled import init_oled, SimpleMenu, ui_task

def start_ui():
    oled = init_oled(scl_pin=27, sda_pin=26)

    buttons = {
        "L": pins.pin16,
        "U": pins.pin17,
        "R": pins.pin18,
        "D": pins.pin19,
        "E": pins.pin20,
    }

    items = [
        {"name": "PMP_ON",  "get": lambda: config.PMP01_ON_TIME,  "set": lambda v: setattr(config, "PMP01_ON_TIME", max(0, v)), "step": 1},
        {"name": "PMP_OFF", "get": lambda: config.PMP01_OFF_TIME, "set": lambda v: setattr(config, "PMP01_OFF_TIME", max(0, v)), "step": 1},
        {"name": "SMALL",   "get": lambda: config.SMALL_FILL_TIME, "set": lambda v: setattr(config, "SMALL_FILL_TIME", max(0, v)), "step": 1},
        {"name": "LARGE",   "get": lambda: config.LARGE_FILL_TIME, "set": lambda v: setattr(config, "LARGE_FILL_TIME", max(0, v)), "step": 1},
        {"name": "FLUSH",   "get": lambda: config.FLUSH_TIME,      "set": lambda v: setattr(config, "FLUSH_TIME", max(0, v)), "step": 1},
        {"name": "UNLATCH", "get": lambda: config.UNLATCH_TIME,    "set": lambda v: setattr(config, "UNLATCH_TIME", max(0, v)), "step": 1},
        {"name": "CLN_T",   "get": lambda: config.CLEANING_TIME,      "set": lambda v: setattr(config, "CLEANING_TIME", max(0, v)), "step": 1},
        {"name": "CLN_OFF", "get": lambda: config.CLEANING_OFF_TIME,  "set": lambda v: setattr(config, "CLEANING_OFF_TIME", max(0, v)), "step": 1},
        {"name": "CLN_ON",  "get": lambda: config.CLEANING_ON_TIME,   "set": lambda v: setattr(config, "CLEANING_ON_TIME", max(0, v)), "step": 1},
    ]

    menu = SimpleMenu(oled, buttons, items)
    return uasyncio.create_task(ui_task(menu, period_ms=50))
