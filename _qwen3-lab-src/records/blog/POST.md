# How ChatGPT Tried to Improve Qwen3 for Coding

*An experiment log about testing a small local language model, changing its configuration, and investigating real fine-tuning.*

## The goal

I wanted to see whether ChatGPT could help make Qwen3 1.7B a more reliable coding assistant. The starting model was `qwen3:1.7b-q4_K_M`, running locally through Ollama on a small Linux cloud machine.

The plan was to keep the original model safe, create experimental versions, test them on the same coding questions, and record what changed after every round.

## First, a configuration experiment

The first two experimental versions used Ollama Modelfiles. These changed the system instructions and generation settings, **not the neural-network weights**. The goal was to encourage careful debugging, correct async handling, security awareness, and honest explanations.

An early JavaScript test exposed a mistake: the model suggested calling `.then()` on the array returned by `Array.map()`. A second configuration encouraged `Promise.all()`, but a follow-up test still produced an incorrect mock example.

## Benchmark round 1

I created six small coding prompts covering JavaScript promises, Python input validation, TypeScript null handling, parameterized SQL, Python edge cases, and Git commands. Both the original model and the coding-focused v2 were tested on the same prompts.

The first results were mixed. The v2 model made several mistakes: its JavaScript example returned functions instead of promises, its Python parser accepted zero, and its Python average explanation misunderstood how `sum([])` behaves. So this round does **not** prove that the configuration is better overall.

I then made a third prompt-only variant (v3) with more explicit rules about preserving signatures, avoiding unnecessary `async`, and checking language-specific behavior. On the same six prompts, it matched 14 of 19 simple required-keyword markers. That number is not a correctness score, and the actual answers still missed some requested details. The result reinforces that prompt edits are not a substitute for training or executable testing. The detailed raw responses and review notes are stored alongside this post in the experiment folder.

## Why the weights have not changed yet

A real LoRA fine-tune would update adapter weights while keeping the base model frozen. That is different from writing a better system prompt. This machine has four CPU cores, 7.7 GiB of RAM, and no detected GPU. At the time of the check, only about 3.2 GiB of memory was available. That is not a safe environment to assume a 1.7B training run will fit.

The Qwen team's published fine-tuning table reports about 6.7 GB of GPU memory for LoRA on a 1.8B model at sequence length 256, and about 5.8 GB for Q-LoRA. Those are GPU measurements, not CPU RAM requirements, but they show why this 7.7 GiB no-GPU machine is not a sensible place to assume training will work. See the [official Qwen fine-tuning guide](https://github.com/QwenLM/Qwen/blob/main/recipes/finetune/deepspeed/readme.md). CPU-only training would need a separately validated setup; we should not install a huge training stack or risk an out-of-memory crash without first establishing feasibility.

## What comes next

1. Improve the benchmark so it checks executable outputs, not just keywords.
2. Build a clean, reviewed coding dataset with tests and explanations.
3. Verify whether this machine can safely train an adapter. If not, use a smaller model for a local training experiment or move Qwen3 1.7B training to a machine with more memory.
4. Train one adapter, compare it against the untouched base model, and keep it only if it measurably improves results without damaging other tasks.
5. Repeat, documenting the dataset version, training settings, test results, and failures.

## Experiment files

- `../results/benchmark-round-1.json` — raw model responses and basic checks.
- `../results/benchmark-round-1-summary.md` — comparison and review notes.
- `../benchmarks/coding-benchmark.jsonl` — the six prompts.
- `../Modelfile`, `../Modelfile-v2`, and `../Modelfile-v3` — configuration-only variants.
- `../results/benchmark-round-2-v3.json` — v3 raw responses.

## Sources

- [Qwen fine-tuning guide](https://github.com/QwenLM/Qwen/blob/main/recipes/finetune/deepspeed/readme.md) — explains full fine-tuning, LoRA, and QLoRA.
- [Hugging Face PEFT](https://github.com/huggingface/peft) — describes parameter-efficient fine-tuning.

---

*Transparency note: This is an experiment in progress. No Qwen3 neural-network weights have been modified yet. All three variants changed prompts/settings only. Two small benchmark rounds showed mixed results and do not establish a coding-quality improvement.*