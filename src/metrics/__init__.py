import os
from typing import Any, Dict


def throughput(num_prompts, total_time):
    return num_prompts / total_time if total_time > 0 else 0


def model_size(model_path):
    try:
        return os.path.getsize(model_path) / (1024 * 1024)  # in MB
    except OSError:
        return None


def cost_from_resources(cpu_seconds: float, mem_mb_seconds: float) -> float:
    """Estimate cost from CPU seconds and memory MB-seconds.

    This is a simple offline cost model. Replace pricing with real values
    if you have them. The defaults approximate cloud-like costs.
    """
    # Approximate prices (replace with accurate values if needed)
    cpu_dollars_per_cpu_second = 0.00001157
    # ~$0.04 / hour per vCPU -> 0.04 / 3600
    mem_dollars_per_gb_second = 0.000000023148
    # ~$0.083 / GB-hour -> 0.083 / (3600*1024)

    cpu_cost = cpu_seconds * cpu_dollars_per_cpu_second
    mem_cost = (mem_mb_seconds / 1024.0) * mem_dollars_per_gb_second
    return cpu_cost + mem_cost


def evaluate_metrics(results: Dict[str, Any]) -> Dict[str, Any]:
    metrics: Dict[str, Any] = {}
    for model_name, outputs in results.items():
        latencies = [r["latency"] for r in outputs]
        total_time = sum(latencies)
        num_prompts = len(outputs)

        cpu_times = [r.get("cpu_time", 0) for r in outputs]
        avg_cpu = sum(cpu_times) / num_prompts if num_prompts else 0

        # per-prompt peak memory (MB) recorded by the sampler
        peak_per_prompt = [r.get("peak_memory_mb", 0) for r in outputs]
        peak_mem = max(peak_per_prompt, default=0)

        # compute memory MB-seconds: approximate as peak per prompt * latency
        mem_mb_seconds = sum(p * r.get("latency", 0) for p, r in zip(peak_per_prompt, outputs))

        est_cost = cost_from_resources(sum(cpu_times), mem_mb_seconds)

        metrics[model_name] = {
            "avg_latency": total_time / num_prompts if num_prompts else 0,
            "throughput": throughput(num_prompts, total_time) if total_time else 0,
            "avg_cpu_time": avg_cpu,
            "total_cpu_time": sum(cpu_times),
            "peak_memory_mb": peak_mem,
            "avg_peak_memory_mb": sum(peak_per_prompt) / num_prompts if num_prompts else 0,
            "estimated_cost_usd": est_cost,
        }

    return metrics
