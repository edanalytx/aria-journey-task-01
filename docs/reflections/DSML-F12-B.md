# DSML-F12-B

**What I built.** One script reads both networks, turns the sensor network's columns into rows, removes repeats and writes the clean readings, the rejected readings and the counts for each network.

**Why one row per reading is easier than one column per station.** Each rule is written once and works for every station. A bad value for one station can be set aside without losing the other two in the same hour. A new station is only more rows, so the code does not change, and grouping by station or hour is one line.

**What I checked.** I count readings, not lines: 726 lines of the sensor file hold 2,178 readings. For both networks, readings read = repeats + rejected + kept.
