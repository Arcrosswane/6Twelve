"""Opt-in low-overhead frame/system sampler for developer performance captures."""
from collections import defaultdict
from statistics import median
from time import perf_counter_ns


class PerformanceProfiler:
    def __init__(self, capture_seconds=20.0):
        self.capture_seconds = float(capture_seconds)
        self.enabled = False
        self.reset(None, None)

    def reset(self, scene, preset):
        self.scene, self.preset = scene, preset
        self.elapsed = 0.0
        self.frames = []
        self.systems = defaultdict(list)
        self.frame_start = None

    def toggle(self, scene, preset):
        scene = scene() if callable(scene) else scene
        preset = preset() if callable(preset) else preset
        self.enabled = not self.enabled
        self.reset(scene, preset)
        print(f"[PERF] {'ON' if self.enabled else 'OFF'}; capture={self.capture_seconds:.0f}s; scene={scene}; preset={preset}")

    def start_frame(self):
        if self.enabled:
            self.frame_start = perf_counter_ns()

    def start(self):
        return perf_counter_ns() if self.enabled else None

    def end(self, label, started):
        if self.enabled and started is not None:
            self.systems[label].append((perf_counter_ns() - started) / 1_000_000.0)

    def finish_frame(self, dt, scene, preset):
        if not self.enabled:
            return
        if scene != self.scene or preset != self.preset:
            self.reset(scene, preset)
            self.frame_start = perf_counter_ns()
            return
        self.frames.append(max(0.0, dt) * 1000.0)
        self.elapsed += max(0.0, dt)
        if self.elapsed >= self.capture_seconds:
            xs = sorted(self.frames)
            if xs:
                p95 = xs[min(len(xs)-1, int(0.95 * (len(xs)-1)))]
                fps = 1000.0 / (sum(xs) / len(xs)) if sum(xs) else 0.0
                print(f"[PERF] scene={scene} preset={preset} duration={self.elapsed:.1f}s frames={len(xs)} "
                      f"fps_avg={fps:.1f} frame_ms_avg={sum(xs)/len(xs):.2f} median={median(xs):.2f} "
                      f"p95={p95:.2f} worst={max(xs):.2f} gpu_ms=UNAVAILABLE draw_calls=UNAVAILABLE")
                for name, vals in self.systems.items():
                    if vals:
                        print(f"[PERF] system={name} avg_ms={sum(vals)/len(vals):.3f} max_ms={max(vals):.3f} samples={len(vals)}")
            self.reset(scene, preset)

    def overlay_text(self):
        if not self.enabled:
            return ""
        if not self.frames:
            return f"PERF ON | {self.scene} | {self.preset} | collecting {self.capture_seconds:.0f}s"
        xs=sorted(self.frames); mean=sum(xs)/len(xs); p95=xs[min(len(xs)-1,int(.95*(len(xs)-1)))]
        return (f"PERF | {self.scene} | {self.preset} | {1000/max(mean,.001):.1f} FPS avg | "
                f"{mean:.2f} ms avg / {median(xs):.2f} med / {p95:.2f} p95 | worst {max(xs):.2f} ms")
