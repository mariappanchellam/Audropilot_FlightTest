# Two-week daily work plan (18 to 31 December 2026)

One small, finished step a day, each with something to show: a log, a plot or a commit.

## Week 1: real data and a C++ replay

1. **18 Dec:** Publish this repository with the Flight 1 and Flight 2 data, replay videos and scripts.
2. **19 Dec:** Record five full hand-moved sorties (10 s still, 60 s moving, 10 s still). Download each log before erasing anything.
3. **20 Dec:** C++ DataFlash .bin reader that exports ATT, RATE and IMU to CSV, checked against pymavlink.
4. **21 Dec:** Offline rate-loop replay in C++: logged rate targets and gyro rates through an ArduPilot-style PID with the board's gains, compared with the logged PID outputs.
5. **22 Dec:** Per-sortie metrics: tracking error, oscillation, output saturation; one summary table.
6. **23 Dec:** ArduPilot SITL on the same 4.7.2 firmware and parameter file: hover and roll/pitch steps.
7. **24 Dec:** Same metrics on the SITL logs, so bench and SITL data share one format.

## Week 2: learning between flights, with a safety gate

8. **25 Dec:** Define the safety gate: gain bounds, largest change per update, reject anything that makes tracking or oscillation worse.
9. **26 Dec:** Learning step v0 in SITL: propose a small rate-gain update after each flight; the gate accepts or rejects it.
10. **27 Dec:** Five SITL flights in a row; plot gains and tracking error per flight.
11. **28 Dec:** Inject faults in SITL (wind gusts, one weaker motor) and show the gate rejecting unsafe updates.
12. **29 Dec:** Run the gate on the bench board as an ArduPilot Lua script (no props), writing parameters only inside the safe bounds.
13. **30 Dec:** Safe settings for the next real flight, with the reason for each value.
14. **31 Dec:** Two-page technical note and a one-minute video of the whole loop.
