# timer.py

import time


class OnOffPulser:
    def __init__(self, on_s=10, off_s=60, start_on=True):
        self.on_ms = int(on_s * 1000)
        self.off_ms = int(off_s * 1000)
        self.start_on = start_on

        self._phase_on = start_on
        self._t0 = None  # start timestamp for current phase

    def set_times(self, on_s=None, off_s=None):
        if on_s is not None:
            self.on_ms = int(on_s * 1000)
        if off_s is not None:
            self.off_ms = int(off_s * 1000)

    def reset(self):
        self._phase_on = self.start_on
        self._t0 = None

    def update(self, enable, on_s=None, off_s=None):
        # If not enabled: output off and reset timing so it restarts cleanly
        if not enable:
            self.reset()
            return False

        now = time.ticks_ms()

        # First time entering enabled mode
        if self._t0 is None:
            # latch new times at start (optional)
            if (on_s is not None) or (off_s is not None):
                self.set_times(on_s=on_s, off_s=off_s)
            self._t0 = now

        # Choose preset based on current phase
        preset = self.on_ms if self._phase_on else self.off_ms

        # Has this phase elapsed?
        if time.ticks_diff(now, self._t0) >= preset:
            self._phase_on = not self._phase_on

            # refresh times at each phase boundary (optional, but very useful)
            if (on_s is not None) or (off_s is not None):
                self.set_times(on_s=on_s, off_s=off_s)

            self._t0 = now

        return self._phase_on


class TONTimer:
    """
    PLC-style TON (On-Delay) timer.

    Behaviour:
    - When EN becomes True -> start timing.
    - When elapsed time >= preset -> DN becomes True.
    - When EN becomes False -> timer resets (DN=False).
    """

    def __init__(self, preset_s=5.0):
        self.preset_ms = int(preset_s * 1000)
        self._start_ms = None
        self.dn = False  # Done bit (like PLC T#.DN)

    def set_preset(self, preset_s):
        self.preset_ms = int(preset_s * 1000)

    def reset(self):
        self._start_ms = None
        self.dn = False

    def update(self, en, preset_s=None):
        """
        Call this every scan.
        If preset_s is provided, it will be applied only when the timer STARTS
        (i.e. when EN first becomes True). This is PLC-ish and avoids mid-run jumps.
        Returns DN (done bit).
        """
        if not en:
            self.reset()
            return self.dn

        now = time.ticks_ms()

        # First time enable becomes True (timer starts)
        if self._start_ms is None:
            # Latch preset at start (optional)
            if preset_s is not None:
                self.set_preset(preset_s)
            self._start_ms = now

        elapsed = time.ticks_diff(now, self._start_ms)

        if elapsed >= self.preset_ms:
            self.dn = True

        return self.dn
