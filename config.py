# config.py
# =========================
# COMMISSIONING SETPOINTS
# =========================

# Pump idle pulser (T0 / T1)
PMP01_ON_TIME = 3 * 0.1 #changed from 3*60 seconds (aka 3 minutes) to short duration
PMP01_OFF_TIME = 1 * 0.3 #changed from 1*60 seconds (aka 1 minutes) to short duration

# Fill timers
SMALL_FILL_TIME = 2 #changed from 10 to 2
LARGE_FILL_TIME = 3 #changed from 15 to 3
FLUSH_TIME = 2 #changed from 10 to 2

# Button unlatch
UNLATCH_TIME = 1

# Cleaning sequence
CLEANING_TIME = 20
CLEANING_OFF_TIME = 2
CLEANING_ON_TIME = 1
