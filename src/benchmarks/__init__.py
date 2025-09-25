import os
import threading
import time

import psutil


def _sample_peak_memory(process, stop_event, result, interval=0.01):
    """Background sampler that records peak RSS (in MB) while running.

    Writes the peak value into result['peak_mb'].
    """
    peak = 0
    try:
        while not stop_event.is_set():
            try:
                rss = process.memory_info().rss / (1024 * 1024)
            except Exception:
                rss = 0
            if rss > peak:
                peak = rss
            time.sleep(interval)
    finally:
        # record the last observed peak
        result["peak_mb"] = peak


DEFAULT_MONITOR_PID = None


def run_benchmarks(models, sample_interval: float = 0.01):
    """Run benchmarks across models.

    If `monitor_pid` is provided, memory will be sampled from that PID
    (useful when the model runs in a separate process, e.g. Ollama server).
    """
    prompts = [
        "What is the capital of France?",
        "Summarize the theory of relativity.",
        "Write a Python function to add two numbers.",
    ]
    results = {}
    for name, model in models.items():
        model_results = []
        for prompt in prompts:
            # select monitored process: use monitor_pid if provided, else
            # the current process. (Main will set DEFAULT_MONITOR_PID when
            # spawning external model processes.)
            if DEFAULT_MONITOR_PID is not None:
                pid = DEFAULT_MONITOR_PID
            else:
                pid = os.getpid()
            process = psutil.Process(pid)

            # start peak-memory sampler thread
            stop_event = threading.Event()
            peak_result: dict = {}
            sampler = threading.Thread(
                target=_sample_peak_memory,
                args=(process, stop_event, peak_result, sample_interval),
            )
            sampler.daemon = True
            sampler.start()

            cpu_before = process.cpu_times().user + process.cpu_times().system
            start = time.time()
            try:
                output = model.generate(prompt)
            finally:
                # stop sampler whether generate succeeded or raised
                end = time.time()
                cpu_after = process.cpu_times().user + process.cpu_times().system
                stop_event.set()
                sampler.join()

            cpu_time = cpu_after - cpu_before
            peak_mem = peak_result.get("peak_mb", 0)

            model_results.append(
                {
                    "prompt": prompt,
                    "output": output,
                    "latency": end - start,
                    "cpu_time": cpu_time,
                    "peak_memory_mb": peak_mem,
                }
            )

        results[name] = model_results
    return results
