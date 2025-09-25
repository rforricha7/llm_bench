import argparse
import json
import os
import subprocess
import time
from datetime import datetime

import benchmarks
from benchmarks import run_benchmarks
from metrics import evaluate_metrics
from models import load_models


def main():
    parser = argparse.ArgumentParser(description="Run local LLM benchmarks")
    parser.add_argument(
        "--output",
        "-o",
        help="Path to write results and metrics as JSON",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Do not save results to disk even if --output provided",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print per-prompt outputs",
    )
    parser.add_argument(
        "--sample-interval",
        type=float,
        default=0.01,
        help="Memory sampling interval in seconds when monitoring a PID",
    )
    parser.add_argument(
        "--spawn-models",
        action="store_true",
        help=("Spawn each model with `ollama run <model>` in a subprocess and benchmark it"),
    )
    parser.add_argument(
        "--spawn-wait",
        type=float,
        default=1.0,
        help=("Seconds to wait after spawning a model process for it to initialize"),
    )
    args = parser.parse_args()

    print("Starting LLM Benchmarking...")
    models = load_models()
    print(f"Loaded models: {list(models.keys())}")

    results = {}

    if args.spawn_models:
        # Benchmark each model by spawning `ollama run <model>` and
        # using its PID
        spawned = []
        try:
            for name, model in models.items():
                print(f"Spawning model process for {name}...")
                p = subprocess.Popen(
                    ["ollama", "run", name],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    stdin=subprocess.DEVNULL,
                )
                spawned.append((name, model, p))
                # give the model time to initialize
                time.sleep(args.spawn_wait)

                print(f"Running benchmarks against PID {p.pid} for model {name}")
                # instruct the benchmarks module to monitor this PID
                benchmarks.DEFAULT_MONITOR_PID = p.pid
                single_res = run_benchmarks({name: model}, sample_interval=args.sample_interval)
                # clear the default after the run
                benchmarks.DEFAULT_MONITOR_PID = None
                results.update(single_res)
        finally:
            for name, model, p in spawned:
                try:
                    p.terminate()
                    p.wait(timeout=5)
                except Exception:
                    try:
                        p.kill()
                    except Exception:
                        pass
    else:
        results = run_benchmarks(
            models,
            sample_interval=args.sample_interval,
        )
    print("Benchmarking completed.")

    metrics = evaluate_metrics(results)

    # Print summary metrics
    for model_name, metric_values in metrics.items():
        print(f"Model: {model_name}")
        print(f"  avg_latency: {metric_values.get('avg_latency'):.6f} s")
        print(f"  throughput: {metric_values.get('throughput'):.2f} req/s")
        print(f"  avg_cpu_time: {metric_values.get('avg_cpu_time'):.6f} s")
        print(f"  total_cpu_time: {metric_values.get('total_cpu_time'):.6f} s")
        print(f"  peak_memory_mb: {metric_values.get('peak_memory_mb'):.2f} MB")
        print(f"  avg_peak_memory_mb: {metric_values.get('avg_peak_memory_mb'):.4f} MB")
        print(f"  estimated_cost_usd: ${metric_values.get('estimated_cost_usd'):.8f}")

    if args.verbose:
        # print per-prompt details
        for model_name, outputs in results.items():
            print(f"\nPer-prompt details for {model_name}:")
            for r in outputs:
                print(f"  prompt: {r.get('prompt')}")
                print(f"    latency: {r.get('latency'):.6f} s")
                print(f"    cpu_time: {r.get('cpu_time'):.6f} s")
                print(f"    peak_memory_mb: {r.get('peak_memory_mb'):.4f} MB")

    # Optionally save results + metrics
    if args.output and not args.no_save:
        out_path = os.path.abspath(args.output)
        payload = {
            "results": results,
            "metrics": metrics,
            "run_at": datetime.utcnow().isoformat(),
        }
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"Wrote results and metrics to {out_path}")


if __name__ == "__main__":
    main()
