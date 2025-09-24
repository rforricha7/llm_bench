import os
import psutil

def throughput(num_prompts, total_time):
    return num_prompts / total_time if total_time > 0 else 0

def memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)  # in MB

def model_size(model_path):
    return os.path.getsize(model_path) / (1024 * 1024)  # in MB

def cost(cpu_time, energy=None):
    # Placeholder: Implement cost calculation based on resources
    return {"cpu_time": cpu_time, "energy": energy}

def latency(start_time, end_time):
    return end_time - start_time

def time_to_intermediate_token(token_times):
    # Returns time to intermediate token (e.g., second token)
    return token_times[1] if len(token_times) > 1 else None

def time_to_first_token(token_times, start_time):
    # Returns time from start to first token
    return token_times[0] - start_time if token_times else None

def other_metric(data):
    # Placeholder for additional metric calculations
    pass

def evaluate_metrics(results):
    metrics = {}
    for model_name, outputs in results.items():
        latencies = [r["latency"] for r in outputs]
        total_time = sum(latencies)
        num_prompts = len(outputs)
        metrics[model_name] = {
            "avg_latency": total_time / num_prompts if num_prompts else 0,
            "throughput": num_prompts / total_time if total_time else 0,
        }
    return metrics