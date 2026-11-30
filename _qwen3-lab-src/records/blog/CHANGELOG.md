# ChatGPT experiments: improving Qwen3 for coding

A lab notebook documenting attempts to improve Qwen3 1.7B as a coding assistant.

## Experiment 0 — baseline and prompt configuration

**Date:** 2026-11-30  
**Base model:** `qwen3:1.7b-q4_K_M` (Ollama, Q4_K_M)  
**Environment:** Ubuntu 24.04, 4 CPU cores, 7.7 GiB RAM, no detected GPU.  
**Method:** baseline comparison and Ollama Modelfile system-prompt variants. No model weights were changed.

### Observation

On a JavaScript async/await test, the base model incorrectly suggested calling `.then()` on the array returned by `map()`. The first coding-focused prompt variant repeated that error. A second prompt variant produced the correct `Promise.all()` pattern, but its response was cut off at the configured output-token limit. This is a useful early signal, not a broad benchmark result.

### Next experiment

Establish repeatable tests, collect verified coding examples, then determine whether genuine CPU LoRA fine-tuning of this 1.7B model fits the available RAM. Preserve the original model and record every dataset, training configuration, evaluation, and rollback.

## Experiment 1 — six-task coding benchmark

**Date:** 2026-11-30  
**Models:** original Qwen3 1.7B and prompt-configured v2.  
**Result:** mixed; v2 did not demonstrate a reliable overall improvement. Manual review found incorrect examples in JavaScript, Python, and TypeScript.  
**Next:** use executable tests and check whether CPU LoRA training is feasible before attempting to modify any weights.

## Experiment 2 — prompt v3

**Date:** 2026-11-30  
**Method:** another Ollama Modelfile/system-prompt revision; still no weight updates.  
**Benchmark:** same six coding prompts. The rough required-keyword screen found 14/19 expected markers and zero forbidden-pattern matches. This is not a correctness score. Manual inspection remains necessary; the v3 output still missed some required details.  
**Conclusion:** prompt iteration alone is not reliably solving the coding errors. We should stop presenting these as trained improvements and move to a genuine adapter experiment only when a suitable training environment is available.