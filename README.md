# Communication Gains in Decentralized Multi-UAV Search and Rescue Under Limited Search Time and Persistent Misses

Code only, for statistical reanalysis. No raw data, model weights, simulation engine, maps, drone controller or private source code are distributed. Contact the corresponding author of this study for access to the eight endpoint files and, separately, to derived observation arrays, subject to permissions. The original simulator was provided privately. Request it by email from the corresponding author of [Yacoub et al., Drones 10 (2026) 648](https://doi.org/10.3390/drones10090648). That code alone does not reproduce our modifications. The MIT license applies only to our scripts.

## Running the analyses

Use Python 3 with NumPy and pandas (tested with 2.4.6 and 3.0.3 respectively). Put authorized CSVs beside the scripts. Run without Python optimization so checks remain enabled.

    python analyze.py
    python paired.py
    python trace_summary.py PATH_TO_OBSERVATION_DIRECTORY

The first command uses the four cohort tables. The second requires cohort60.csv and cohort61.csv for the main contrasts. Include all four extensions for complete Table S7 results. It prints paired intervals and writes absolute.csv (Table IIIa) and figure4.csv (one row per model per step with pointwise intervals). The last command checks Table S8 and first-view accounting, and requires derived arrays unavailable from the CSVs. No command needs network access.

| File | Layouts | Rows | Condition |
|---|---:|---:|---|
| cohort56.csv | 48 | 192 | Diagnostic, ten shared targets |
| cohort57.csv | 48 | 960 | Controller combinations, two checkpoints |
| cohort60.csv | 96 | 768 | Persistent states, checkpoint 2083 |
| cohort61.csv | same 96 | 768 | Independent temporal redraw |
| wait.csv | same 96 | 768 | W waits without a goal, reuses G |
| mid.csv | same 96 | 768 | Persistence 0.85 |
| seed.csv | same 96 | 768 | W checkpoint 2017, reuses G |
| nomaps.csv | same 96 | 768 | No occupancy messages, reuses radius zero |

The inventory counts 4,608 mission records after excluding reused reference arms. Within-file key is layout, seed, arm, radius, shared. For validation contrasts align layout, shared, arm and radius across files. Seed deliberately varies in the checkpoint test. Sort by layout before stratified resampling. Resample whole layouts within F1, F2, F5 and F6 using the same 20,000 draws for each paired contrast.

## Fields

- layout identifies a simulated layout. seed is the checkpoint label and does not affect direct routing. arm is W (window voting), G (direct ray), P (direct window), R (ray voting) or N (nearest frontier). radius is in grid cells. shared counts targets sharing camera states across vehicles.
- T0 through T19 give first detection steps, 501 for misses. L0 through L9 give each aircraft's last affordable step. The team stops at the minimum.
- first gives mean capped first visibility only in cohort57. early and moves count team transitions through steps 250 and 500. unassigned counts moves without a destination. changed flags differences from the old trace rule in original files. Zero placeholders in first outside cohort57 and changed in extensions convey no measurement.

## Observation array interface

One NumPy archive per validation layout named RA60_F1_00.npz and so on through index 23 for each label. Keys follow ARM_SHARED_FIELD, for example W6_20_obs. ARM is G0, G6, W0, W6, mapG6, mapW6, waitW0 or waitW6. SHARED is 0 or 20. FIELD is obs (Boolean visibility, 500 steps by 10 aircraft by 20 targets), when (20 first detections including 501 misses), or p (501 by 10 by 2 row and column positions including launch). Target and aircraft indices must be aligned across arms. Do not include the launch scan in obs.
