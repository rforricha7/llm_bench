from benchmarks import run_benchmarks
from models import load_models
from metrics import evaluate_metrics

def main():
    print("Starting LLM Benchmarking...")
    # Load models
    models = load_models()
    print(f"Loaded models: {list(models.keys())}")
    # Run benchmarks
    results = run_benchmarks(models)
    print("Benchmarking completed.")
    # Evaluate metrics
    metrics = evaluate_metrics(results)

    # Print results
    for model_name, metric_values in metrics.items():
        print(f"Model: {model_name}, Metrics: {metric_values}")

if __name__ == "__main__":
    main()