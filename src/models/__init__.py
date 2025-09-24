from .ollama_model import OllamaModel

def load_models():
    # Add model names you want to benchmark
    model_names = ["tinyllama"]  # Add more as needed
    return {name: OllamaModel(name) for name in model_names}