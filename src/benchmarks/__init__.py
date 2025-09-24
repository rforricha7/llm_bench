import time

def run_benchmarks(models):
    prompts = [
        "What is the capital of France?",
        "Summarize the theory of relativity.",
        "Write a Python function to add two numbers."
    ]
    results = {}
    for name, model in models.items():
        model_results = []
        for prompt in prompts:
            start = time.time()
            output = model.generate(prompt)
            end = time.time()
            model_results.append({
                "prompt": prompt,
                "output": output,
                "latency": end - start
            })
            # print(f"Model: {name}, Metrics: {output}, Latency: {end - start:.4f} seconds")
        results[name] = model_results
    return results