# LLM Bench

A benchmarking tool to run and evaluate small LLMs locally using [Ollama](https://ollama.com/).

## Setup

1. **Install Python 3.12**  
   Make sure Python 3.12 is installed on your system.

2. **Create a virtual environment**
   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Ollama**
   - On macOS:
     ```bash
     brew install ollama
     ```
   - Or download from [ollama.com/download](https://ollama.com/download).

5. **Start Ollama server**
   ```bash
   ollama serve
   ```

6. **Pull and run desired models**
   ```bash
   ollama run llama2
   ```
   Replace `llama2` with any model you want to benchmark (see [Ollama Library](https://ollama.com/library)).

## Usage

1. **Run the benchmark**
   ```bash
   python src/main.py
   ```

2. **View results**
   - The script will print latency and outputs for each model and prompt.

## Customization

- **Add models:**  
  Edit `src/models/__init__.py` and add model names to the `model_names` list.
- **Change prompts:**  
  Edit the `prompts` list in `src/benchmarks/__init__.py`.
- **Add metrics:**  
  Extend `src/metrics/__init__.py` with your own metric functions.

## Project Structure

```
llm_bench/
├── src/
│   ├── main.py
│   ├── benchmarks/
│   ├── metrics/
│   └── models/
├── .venv/
└── README.md
```

## License

MIT