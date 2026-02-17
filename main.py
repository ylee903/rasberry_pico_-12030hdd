# main.py
import uasyncio
import pins
import config
from pins import STATUS_LED, PB1, PB2, PB3, PB4, PB5, PMP01, VLV01, VLV02
from timer import OnOffPulser, TONTimer
from ui_oled import init_oled, SimpleMenu, ui_task
from ui_setup import start_ui

# =========================
# TAGS (PLC-style memory)
# =========================
cleaning = False
smallFill = False
largeFill = False
manualFill = False
flush = False
noFillPBs = False
noPBsPressed = False

# =========================
# RUNG 11 SUPPORT (Pulsing / keepalive)
# Default: run 10s, stop 60s (changeable)
# =========================
# T0 / T1 - PMP01 delay ON/OFF timers (commissioned values)
# T0 = 3 min ON, T1 = 1 min OFF
PMP01_pulser = OnOffPulser(on_s=config.PMP01_ON_TIME, off_s=config.PMP01_OFF_TIME, start_on=True) #Changed Multiplier from 60 to 1 for now
PMP01_PULSE_CMD = False

# =========================
# RUNG 14/15/16 SUPPORT (TON timers)
# Defaults are changeable later
# =========================
# T2 - Small fill timer (10 sec)
smallFill_TMR = TONTimer(preset_s=config.SMALL_FILL_TIME)
# T3 - Large fill timer (15 sec)
largeFill_TMR = TONTimer(preset_s=config.LARGE_FILL_TIME)
# T4 - Flush timer (10 sec)
flush_TMR = TONTimer(preset_s=config.FLUSH_TIME)

smallFill_TMR_DN = False
largeFill_TMR_DN = False
flush_TMR_DN = False

# =========================
# RUNG 20-23 SUPPORT (Unlatch buttons TON)
# Defaults are changeable later
# =========================
# T5 - Unlatch buttons timer (1 sec)
unlatchButtons_TMR = TONTimer(preset_s=config.UNLATCH_TIME)
unlatchButtons_TMR_DN = False

# =========================
# RUNG 25/26/28/29/31 SUPPORT (Cleaning timers)
# Defaults are changeable later
# =========================
# T6 - Cleaning timer (30 min)
cleaningTimer = TONTimer(preset_s=config.CLEANING_TIME)     # 30 minutes (changed to 20 sec for testing)
# T7 - Cleaning timer 2 (VLV01 off) (8 min)
cleaningTimer2 = TONTimer(preset_s=config.CLEANING_OFF_TIME)      # 5 minutes (VLV01 off phase) (changed to 2 sec for testing)
# T8 - Cleaning timer 3 (VLV01 on) (10 sec)
cleaningTimer3 = TONTimer(preset_s=config.CLEANING_ON_TIME)   # 5 minutes (VLV01 on phase) (changed to 1 sec for testing)

cleaningTimer_DN = False
cleaningTimer2_DN = False
cleaningTimer3_DN = False

Cleaning_VLV01 = False
VLV01_VLV03 = False
VLV02_CMD = False
PMP01_CMD = False

# =========================
# LED Task (separate async task) to show the Pico is alive and running the scan loop.
# =========================
async def led_blink_task():
    print("LED starts flashing (50 ms)...")
    try:
        while True:
            STATUS_LED.toggle()
            await uasyncio.sleep_ms(50)
    finally:
        STATUS_LED.off()


# =========================
# PLC Scan Task
# =========================
async def plc_scan_task():
    global cleaning, smallFill, largeFill, manualFill, flush, noFillPBs, noPBsPressed, PMP01_PULSE_CMD, smallFill_TMR_DN, largeFill_TMR_DN, flush_TMR_DN, unlatchButtons_TMR_DN, cleaningTimer_DN, cleaningTimer2_DN, cleaningTimer3_DN, Cleaning_VLV01, VLV01_VLV03, VLV02_CMD, PMP01_CMD
    while True:

        # -------------------------
        # RUNG 0
        # If PB1 (small fill) is ON and cleaning is NOT ON,
        # then set smallFill to ON
        # -------------------------
        if PB1.value() and (not cleaning):
            smallFill = True


        # -------------------------
        # RUNG 1
        # If PB2 (large fill) is ON and cleaning is NOT ON,
        # then set largeFill to ON
        # -------------------------
        if PB2.value() and (not cleaning):
            largeFill = True


        # -------------------------
        # RUNG 2
        # Manual fill follows PB3 directly (not latched):
        # ON only while PB3 is held and cleaning is NOT ON
        # -------------------------
        manualFill = bool(PB3.value()) and (not cleaning)


        # -------------------------
        # RUNG 3
        # If PB4 (flush) is ON and cleaning is NOT ON,
        # then set flush to ON
        # -------------------------
        if PB4.value() and (not cleaning):
            flush = True


        # -------------------------
        # RUNG 4
        # If PB5 (cleaning) is ON and noFillPBs is TRUE and flush is NOT TRUE,
        # then set cleaning to ON
        # -------------------------
        if PB5.value() and noFillPBs and (not flush):
            cleaning = True


        # -------------------------
        # RUNG 6
        # If smallFill is NOT ON and largeFill is NOT ON and manualFill is NOT ON,
        # then noFillPBs is ON, else noFillPBs is OFF
        # -------------------------
        if (not smallFill) and (not largeFill) and (not manualFill):
            noFillPBs = True
        else:
            noFillPBs = False


        # -------------------------
        # RUNG 7
        # If noFillPBs is ON and flush is NOT ON and cleaning is NOT ON,
        # then noPBsPressed is TRUE, else noPBsPressed is FALSE
        # -------------------------
        if noFillPBs and (not flush) and (not cleaning):
            noPBsPressed = True
        else:
            noPBsPressed = False


        # -------------------------
        # RUNG 11
        # When noFillPBs is ON and flush is NOT ON:
        # generate a repeating ON/OFF command (keep milk moving)
        # Default: ON 10s, OFF 60s
        #
        # NOTE: This rung does NOT directly drive the pump output.
        # It only updates PMP01_PULSE_CMD, which a later rung can use
        # to conditionally run PMP01.
        # -------------------------
        PMP01_PULSE_CMD = PMP01_pulser.update(
            (not flush) and (not cleaning),
            on_s=config.PMP01_ON_TIME,
            off_s=config.PMP01_OFF_TIME
        )


        # -------------------------
        # RUNG 14
        # When smallFill is TRUE, enable smallFill_TMR, else disable
        # -------------------------
        smallFill_TMR_DN = smallFill_TMR.update(smallFill, preset_s=config.SMALL_FILL_TIME)
        if smallFill_TMR_DN:
            smallFill = False


        # -------------------------
        # RUNG 15
        # When largeFill is TRUE, enable largeFill_TMR, else disable
        # -------------------------
        largeFill_TMR_DN      = largeFill_TMR.update(largeFill, preset_s=config.LARGE_FILL_TIME)
        if largeFill_TMR_DN:
            largeFill = False


        # -------------------------
        # RUNG 16
        # When flush is TRUE, enable flush_TMR, else disable
        # -------------------------
        flush_TMR_DN          = flush_TMR.update(flush, preset_s=config.FLUSH_TIME)


        # -------------------------
        # RUNG 18
        # If flush_TMR is DONE, reset flush to FALSE
        # -------------------------
        if flush_TMR_DN:
            flush = False


        # -------------------------
        # RUNG 20-23 (combined)
        # If smallFill_TMR OR largeFill_TMR OR flush_TMR,
        # then enable unlatchButtons_TMR
        # -------------------------
        unlatch_enable = (
            smallFill_TMR_DN
            or largeFill_TMR_DN
            or flush_TMR_DN
        )
        unlatchButtons_TMR_DN = unlatchButtons_TMR.update(unlatch_enable, preset_s=config.UNLATCH_TIME)


        # -------------------------
        # RUNG 25
        # If cleaning is TRUE, enable cleaningTimer, else disable
        # -------------------------
        cleaningTimer_DN      = cleaningTimer.update(cleaning, preset_s=config.CLEANING_TIME)


        # -------------------------
        # RUNG 26
        # If cleaningTimer is DONE, reset cleaning to FALSE
        # -------------------------
        if cleaningTimer_DN:
            cleaning = False


        # -------------------------
        # RUNG 28
        # If cleaning is TRUE, enable cleaningTimer2, else disable
        # -------------------------
        cleaningTimer2_DN     = cleaningTimer2.update(cleaning, preset_s=config.CLEANING_OFF_TIME)


        # -------------------------
        # RUNG 29
        # If cleaningTimer2 is DONE, then enable cleaningTimer3 and turn ON Cleaning_VLV01
        # else turn both OFF
        # -------------------------
        t3_enable = cleaning and cleaningTimer2_DN
        cleaningTimer3_DN     = cleaningTimer3.update(t3_enable, preset_s=config.CLEANING_ON_TIME)

        if t3_enable:
            Cleaning_VLV01 = True
        else:
            Cleaning_VLV01 = False


        # -------------------------
        # RUNG 31
        # If cleaningTimer3 is DONE, reset cleaningTimer2 (forces it OFF so it can restart)
        # -------------------------
        if cleaningTimer3_DN:
            cleaningTimer2.reset()
            cleaningTimer2_DN = False


        # -------------------------
        # RUNG 36-38 (combined)
        # Pump command:
        # - cleaning ON -> force pump ON for recirculation
        # - otherwise use keepalive pulse or active dispense demand
        # -------------------------
        PMP01_CMD = (
            cleaning
            or ((not cleaning) and PMP01_PULSE_CMD)
            or VLV01_VLV03
        )

        # Drive physical output
        if PMP01_CMD:
            PMP01.value(1)
        else:
            PMP01.value(0)


        # -------------------------
        # RUNG 41-44 (combined)
        # Valve selection:
        #
        # - Normal fill: VLV01 follows fill demand (when not cleaning and water is OFF)
        # - Cleaning: VLV01 follows Cleaning_VLV01 pulse
        # - VLV02 is ON during flush, and in cleaning when Cleaning_VLV01 is OFF
        # -------------------------
        cleaning_vlv01_cmd = cleaning and Cleaning_VLV01

        # VLV02 is not used by cleaning sequence; keep it closed unless flushing.
        VLV02_CMD = flush

        VLV01_VLV03 = (
            (
                (smallFill or largeFill or manualFill)
                and (not VLV02_CMD)
                and (not cleaning)
            )
            or cleaning_vlv01_cmd
        )

        # Drive physical valve outputs
        VLV01.value(int(VLV01_VLV03))
        VLV02.value(int(VLV02_CMD))


        # -------------------------
        # RUNG 54
        # If unlatchButtons_TMR is DONE, reset smallFill, largeFill, manualFill
        # -------------------------
        if unlatchButtons_TMR_DN:
            smallFill = False
            largeFill = False
            manualFill = False


        # -------------------------
        # End of scan
        # -------------------------
        await uasyncio.sleep_ms(10)   # ~100 Hz scan rate


# =========================
# PIN0 Toggle Task
# =========================
async def pin0_toggle_task():
    toggle_ms = 486   # <<< Change period here

    while True:
        pins.pin0.toggle()
        await uasyncio.sleep_ms(toggle_ms)



# =========================
# MAIN
# =========================
async def main():
    start_ui()
    uasyncio.create_task(pin0_toggle_task())
    uasyncio.create_task(led_blink_task())
    uasyncio.create_task(plc_scan_task())

    while True:
        await uasyncio.sleep(1)


try:
    uasyncio.run(main())
except KeyboardInterrupt:
    STATUS_LED.off()
    print("Finished.")
