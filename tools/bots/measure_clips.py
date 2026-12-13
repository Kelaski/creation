"""Measures how a player turns the camera in gameplay clips: the reference numbers the bots'
aim layer is tuned to (docs/decisions/2026-12-10-lobby-bots.md).

Video has no inputs, so this estimates the view's yaw and pitch rate from the picture itself:
the shift between consecutive frames of a central crop (phase correlation), turned into degrees
with the game's field of view. From that it reports turn-speed percentiles, flicks (bursts of fast
turning: size, time, peak speed, how they settle) and how smooth slow tracking is.

Run (needs ffmpeg on PATH):
  uv run --with opencv-python-headless --with numpy python tools/bots/measure_clips.py <clips dir> [out.json]
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

W, H = 480, 270
FPS = 60.0
VFOV_DEG = 100.0  # the game's default (docs/decisions/2026-12-03-fov.md)
FOCAL_PX = (H / 2.0) / math.tan(math.radians(VFOV_DEG / 2.0))
# Central crop: clear of the HUD (corners, top bar) and the view model (bottom right).
X0, X1, Y0, Y1 = int(W * 0.22), int(W * 0.78), int(H * 0.14), int(H * 0.62)
MENU_BRIGHTNESS = 38.0  # darker frames are menus (the lobby), not play
FLICK_START = 180.0  # deg/s: a flick starts above this...
FLICK_END = 60.0  # ...and ends below this
MIN_RESPONSE = 0.02  # phase correlation's confidence floor


def frames(path: Path):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H},fps={FPS}",
           "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = W * H
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W)
    proc.wait()


def rates(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per frame: yaw rate and pitch rate (deg/s) and whether the sample is usable."""
    window = cv2.createHanningWindow((X1 - X0, Y1 - Y0), cv2.CV_32F)
    prev = None
    yaw: list[float] = []
    pitch: list[float] = []
    ok: list[bool] = []
    for frame in frames(path):
        crop = frame[Y0:Y1, X0:X1].astype(np.float32)
        playing = float(frame.mean()) > MENU_BRIGHTNESS
        if prev is not None:
            (dx, dy), response = cv2.phaseCorrelate(prev, crop, window)
            yaw.append(math.degrees(math.atan2(dx, FOCAL_PX)) * FPS)
            pitch.append(math.degrees(math.atan2(dy, FOCAL_PX)) * FPS)
            ok.append(playing and response > MIN_RESPONSE)
        prev = crop
    return np.array(yaw), np.array(pitch), np.array(ok, bool)


def flicks(speed: np.ndarray, yaw: np.ndarray, pitch: np.ndarray, ok: np.ndarray) -> list[dict]:
    out: list[dict] = []
    i, n = 0, len(speed)
    while i < n:
        if not ok[i] or speed[i] < FLICK_START:
            i += 1
            continue
        a = i
        while a > 0 and ok[a - 1] and speed[a - 1] > FLICK_END:
            a -= 1
        b = i
        while b < n - 1 and ok[b + 1] and speed[b + 1] > FLICK_END:
            b += 1
        seg = slice(a, b + 1)
        turn = math.hypot(float(yaw[seg].sum()), float(pitch[seg].sum())) / FPS
        peak = float(speed[seg].max())
        peak_at = (int(np.argmax(speed[seg])) + 0.5) / max(b + 1 - a, 1)
        # After the flick: how much the view still moves (the correction onto the target).
        tail = slice(b + 1, min(b + 1 + int(0.25 * FPS), n))
        settle = float(np.abs(yaw[tail]).sum() + np.abs(pitch[tail]).sum()) / FPS if tail.stop > tail.start else 0.0
        out.append({"turn_deg": turn, "time_s": (b + 1 - a) / FPS, "peak_dps": peak,
                    "peak_at": peak_at, "settle_deg": settle})
        i = b + 1
    return out


def pct(values: np.ndarray, qs: list[int]) -> dict:
    if len(values) == 0:
        return {f"p{q}": 0.0 for q in qs}
    return {f"p{q}": round(float(np.percentile(values, q)), 2) for q in qs}


def main() -> None:
    clips_dir = Path(sys.argv[1])
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("tools/bots/clip_stats.json")
    all_speed: list[np.ndarray] = []
    all_yaw: list[np.ndarray] = []
    all_pitch: list[np.ndarray] = []
    all_flicks: list[dict] = []
    all_jerk: list[np.ndarray] = []
    per_clip: list[dict] = []
    for path in sorted(clips_dir.glob("*.mp4")):
        yaw, pitch, ok = rates(path)
        speed = np.hypot(yaw, pitch)
        fl = flicks(speed, yaw, pitch, ok)
        good = speed[ok]
        # Smoothness of slow turning (tracking): frame-to-frame change of the turn rate.
        slow = ok[1:] & ok[:-1] & (speed[1:] < FLICK_END) & (speed[1:] > 5.0)
        jerk = np.hypot(np.diff(yaw), np.diff(pitch))[slow] * FPS
        per_clip.append({"clip": path.name, "play_s": round(float(ok.sum()) / FPS, 1),
                         "flicks": len(fl), **pct(good, [50, 90, 99])})
        all_speed.append(good)
        all_yaw.append(np.abs(yaw[ok]))
        all_pitch.append(np.abs(pitch[ok]))
        all_flicks.extend(fl)
        all_jerk.append(jerk)
        print(per_clip[-1], flush=True)
    speed = np.concatenate(all_speed)
    turn = np.array([f["turn_deg"] for f in all_flicks])
    stats = {
        "note": "Camera turn measured from video (phase correlation, vertical FOV 100 assumed). "
                "Translation adds a little apparent turn; treat as estimates.",
        "clips": per_clip,
        "play_seconds": round(len(speed) / FPS, 1),
        "turn_speed_dps": pct(speed, [25, 50, 75, 90, 95, 99]),
        "yaw_speed_dps": pct(np.concatenate(all_yaw), [50, 90, 99]),
        "pitch_speed_dps": pct(np.concatenate(all_pitch), [50, 90, 99]),
        "share_of_time": {
            "still_under_5dps": round(float((speed < 5).mean()), 3),
            "tracking_5_to_60dps": round(float(((speed >= 5) & (speed < 60)).mean()), 3),
            "turning_60_to_180dps": round(float(((speed >= 60) & (speed < 180)).mean()), 3),
            "flicking_over_180dps": round(float((speed >= 180).mean()), 3),
        },
        "flicks": {
            "count": len(all_flicks),
            "per_minute": round(len(all_flicks) / max(len(speed) / FPS / 60.0, 1e-6), 1),
            "turn_deg": pct(turn, [25, 50, 75, 90]),
            "time_s": pct(np.array([f["time_s"] for f in all_flicks]), [25, 50, 75, 90]),
            "peak_dps": pct(np.array([f["peak_dps"] for f in all_flicks]), [25, 50, 75, 90, 99]),
            "peak_at_fraction": pct(np.array([f["peak_at"] for f in all_flicks]), [25, 50, 75]),
            "settle_deg_after": pct(np.array([f["settle_deg"] for f in all_flicks]), [25, 50, 75]),
            # How peak speed grows with the size of the turn (the "main sequence" of a flick).
            "peak_dps_by_turn": {
                label: pct(np.array([f["peak_dps"] for f in all_flicks if lo <= f["turn_deg"] < hi]), [50])["p50"]
                for label, lo, hi in [("under_15deg", 0, 15), ("15_to_45deg", 15, 45),
                                      ("45_to_90deg", 45, 90), ("over_90deg", 90, 1e9)]
            },
            "time_s_by_turn": {
                label: pct(np.array([f["time_s"] for f in all_flicks if lo <= f["turn_deg"] < hi]), [50])["p50"]
                for label, lo, hi in [("under_15deg", 0, 15), ("15_to_45deg", 15, 45),
                                      ("45_to_90deg", 45, 90), ("over_90deg", 90, 1e9)]
            },
        },
        "tracking_rate_change_dps_per_s": pct(np.concatenate(all_jerk), [50, 90]),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps({k: v for k, v in stats.items() if k != "clips"}, indent=1))


if __name__ == "__main__":
    main()
