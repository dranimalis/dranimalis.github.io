# Qwen3 Coding Lab

Experiments investigating whether a small Qwen3 model can become a more reliable coding assistant.

**Current status:** prompt/configuration experiments only. No neural-network weights or LoRA adapters have been trained or modified.

## What this repository contains

- `Modelfile`, `Modelfile-v2`, `Modelfile-v3` — Ollama prompt and generation-setting variants.
- `benchmarks/` — small, repeatable coding prompts.
- `results/` — raw model responses and evaluation notes.
- `run_benchmark.py`, `run_benchmark_v3.py` — scripts used to query a local Ollama server.
- `data/` — an example JSONL training-data format; it is not a trained dataset.
- `blog/` — experiment log and changelog.

## Current experiment

The base model is `qwen3:1.7b-q4_K_M`, run locally with Ollama. The experiments compare the base model with prompt-configured variants.

Early results were mixed. Simple keyword checks are included as rough diagnostics, not correctness scores. Manual review found mistakes in generated JavaScript, Python, and TypeScript examples. The current evidence does **not** establish a reliable overall coding improvement.

Read [the experiment log](blog/POST.md) and [the changelog](blog/CHANGELOG.md) for details.

## Run a benchmark

Requirements: Python 3 and a local Ollama server with the model tags used by the script already pulled.

```bash
ollama pull qwen3:1.7b-q4_K_M
python3 run_benchmark.py
```

The benchmark scripts use the Ollama API at `http://127.0.0.1:11434`. They save raw responses under `results/`. Review generated code manually and add executable tests before treating any result as a correctness measurement.

The v3 script expects the `qwen3-coder-assistant-v3` model tag to have been created from `Modelfile-v3`:

```bash
ollama create qwen3-coder-assistant-v3 -f Modelfile-v3
python3 run_benchmark_v3.py
```

## Training vs. prompting

Changing a Modelfile changes the instructions and generation configuration; it does not train the model or modify its weights. A genuine LoRA experiment would require training an adapter, documenting the dataset and configuration, and evaluating the adapter against the untouched base model. That has not happened in this project yet.

## Reproducibility

The original environment was a small CPU-only Linux machine (4 vCPUs, 7.7 GiB RAM, no detected GPU). Results may vary with Ollama version, model build, hardware, context length, and generation settings. Record those details when adding new runs.

## Contributing

Issues and pull requests with reproducible tests, carefully reviewed examples, and transparent failure reports are welcome.
