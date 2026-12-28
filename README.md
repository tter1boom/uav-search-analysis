# Spatial Guidance and Task Coordination in Decentralized Multi-UAV Search and Rescue

This lightweight research release contains the authors' statistical reanalysis code only. It does not include a simulator, a flight controller, training code, checkpoints, aerial images or private source files.

Place the four cohort CSV files from the separate research data package beside analyze.py. The data are not distributed here. Run Python 3 with numpy and pandas installed, then run `python analyze.py`. Results use 20,000 paired layout resamples within four equally weighted labels. The scripts do not require internet access or a GPU.

| File | Layouts | Purpose |
| --- | ---: | --- |
| cohort57.csv | 48 | System comparison with two checkpoints and separate or shared camera streams |
| cohort56.csv | 48 | Earlier diagnostic with ten shared targets |
| cohort60.csv | 96 | Radio comparison with persistent camera states |
| cohort61.csv | same 96 | Independent temporal redraw |

Rows are paired scenario records. W denotes window voting, P direct window, G direct ray, R ray voting and N nearest frontier. The direct rules ignore checkpoint labels. Radius is in grid cells. Shared counts targets with common camera streams. T0 through T19 are per-target first detections, 501 for misses. L0 through L9 are the last affordable steps per aircraft. First is mean first visibility (computed only for cohort57, zero elsewhere means unavailable). Early and moves count accepted transitions through steps 250 and 500. Unassigned counts moves without a destination. Changed indicates a path difference from the former team-trigger implementation. The corrected controller deposits target traces only on an occupied target cell after a successful observation by the occupant itself.

The simulator underlying the study was provided privately by the authors of P. Yacoub et al., “Directional Pheromone Gradient Observations for Decentralized Multi-Agent Reinforcement Learning in Swarm Drone Search and Rescue”, Drones 10 (2026), 648. To request the original source, email the corresponding author listed on the [original article](https://www.mdpi.com/2504-446X/10/9/648). Permission to use the simulator does not grant redistribution rights. The original code alone does not reproduce our modifications. This repository supports endpoint reanalysis only.

The MIT license covers analyze.py only. No rights to third-party source or research data are granted.
