# Safe experience-based flight control learning on minimal hardware

This repository records a small, daily experiment: can a drone controller learn better settings from its own flight data, while a safety check makes sure no update ever makes it unsafe?

It starts with the least hardware that still gives real data: one flight controller on a bench, no propellers. Each step adds one piece, and the history of this repository is the progress log.

![Flight 1 preview](docs/flight1_preview.gif)

**Watch the videos in your browser:** https://mariappanchellam.github.io/Audropilot_FlightTest/

## Setup

- **Flight controller:** CUAV X7 running ArduCopter 4.7.2, hexacopter X frame
- **Bench rules:** no propellers fitted; the board is moved by hand through short "sorties"
- **Data:** the onboard DataFlash log, attitude and body rates at 400 Hz (LOG_DISARMED=1 so the board logs while disarmed)
- **Baseline:** the board's current rate and angle gains are the starting point; every learned change is measured against them

## Results so far

| Run | Video | What it shows |
|---|---|---|
| Flight 1 | [Flight1_hand_moved_sortie.mp4](videos/Flight1_hand_moved_sortie.mp4) | 27 s log, about 12 s of hand motion. Roll up to 104°, pitch up to 53°, yaw swing 88°, peak roll rate about 914°/s. |
| Flight 2 | [Flight2_static_baseline.mp4](videos/Flight2_static_baseline.mp4) | 39 s log after a reboot with the board held still. Used as a static baseline for sensor noise and drift, not as a manoeuvre. |

Each video shows the board's attitude replayed on a hexacopter model, next to the roll, pitch and yaw traces from the onboard log.

## How flying stays safe with few resources

1. **Bench first.** Every new idea is tried on logged data and on the bench board before anything flies.
2. **Simulation second.** The same firmware version and parameter file run in ArduPilot SITL, including injected wind gusts and a weakened motor.
3. **Real flight last,** and only with settings that passed the safety gate below, starting with a tethered hover and normal flight-test procedures.
4. **Always a way back.** The last accepted parameter set is stored, so any flight can roll back to it.

## How the PID tuning will work

ArduPilot uses a cascade: an angle loop (ATC_ANG_*_P) feeds a rate loop (ATC_RAT_*: P, I, D, FF and filters). The learning works on the rate loop first, between flights, not during them.

1. **Measure.** From each sortie's log, compute rate-tracking error, overshoot, oscillation (the size of the strongest peak in the rate-error spectrum) and how often the outputs saturate.
2. **Propose.** Suggest a small change to the rate gains that should reduce the tracking error, for example a few percent on P and D for one axis.
3. **Check (the safety gate).** An update is accepted only if:
   - every gain stays inside fixed bounds around the baseline (for example 0.5x to 2x);
   - no single gain changes by more than 10% in one update;
   - in replay and in SITL, tracking error improves and oscillation does not grow, including in the injected-fault cases.
4. **Apply or reject.** Accepted settings go to the next flight. Rejected ones are logged with the reason. ArduPilot's own AutoTune result is kept as a reference to compare against.

## Repository layout

- `videos/`: replay videos of each run
- `data/`: attitude and rate data extracted from the onboard logs (50 Hz, JSON)
- `scripts/extract_attitude.py`: pulls ANG and RATE messages from a DataFlash .bin log (Python, pymavlink)
- `scripts/render_video.py`: makes the replay videos from the extracted data (matplotlib, ffmpeg)
- `PLAN.md`: the day-by-day work plan

## Author

Mariappan Chellam, Chennai, India. Embedded and safety-critical software engineer (C++, DO-178C), working with ArduPilot drones at Dhaksha Unmanned Systems.
