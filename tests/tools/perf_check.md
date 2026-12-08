# Performance check (small arena)

Tells you whether an art pass made the small arena slower. It runs on the PC (real GPU), never in
the cloud.

```bash
tests/tools/run_perf_check.sh --save-baseline   # before the change: run and keep it as the baseline
tests/tools/run_perf_check.sh                   # after: compare against that baseline
```

`frame_time_probe.tscn` loads the small arena in a 1600x900 window with vsync off and the frame rate
uncapped. It measures 240 frames at each of five fixed spots (street, school roof, lot), then flies
the camera through the streets at running speed. A run takes about 30-45 s.

For each segment, the report (`.superpowers/perf_check/perf_report.md`, plus `perf.json`) lists:
- average frame time and fps
- 1% low fps (the average of the slowest 1% of frames)
- the slowest frame
- CPU and GPU render time
- draw calls

When a baseline exists, each segment is compared against it. A segment is flagged **SLOWER** when
its average frame time is more than 10% slower, or its 1% low is more than 20% slower. The 1% low
covers only a few frames per spot, and it varies by up to about 10% between identical runs.

The baseline belongs to one PC (`.superpowers/` is not committed), so compare only runs from the
same PC and drivers. The check reports; it never fails a build.

The probe also measures the large arena: run `frame_time_probe.tscn` with `-- --arena=large --out=<dir>`.
