# Benchmark round 1 — coding tasks

**Date:** 2026-11-30  
**Tests:** 6 small prompt-based checks  
**Important:** keyword checks are only a rough screen; they are not a substitute for executing generated code or expert review.

## qwen3:1.7b-q4_K_M
- Required-keyword matches: 15/19
- Forbidden-pattern matches: 1

- `js-async-01`: required 3/3; forbidden 0
- `py-parse-01`: required 4/4; forbidden 0
- `ts-null-01`: required 1/3; forbidden 1
- `sql-sec-01`: required 3/3; forbidden 0
- `debug-py-01`: required 2/3; forbidden 0
- `git-01`: required 2/3; forbidden 0

## qwen3-coder-assistant-v2
- Required-keyword matches: 16/19
- Forbidden-pattern matches: 0

- `js-async-01`: required 3/3; forbidden 0
- `py-parse-01`: required 4/4; forbidden 0
- `ts-null-01`: required 2/3; forbidden 0
- `sql-sec-01`: required 3/3; forbidden 0
- `debug-py-01`: required 2/3; forbidden 0
- `git-01`: required 2/3; forbidden 0

## Human review notes

- The v2 response for the JavaScript task used a faulty mock `save` function that returned a function instead of a promise, so the example is not correct as written.
- The v2 Python parser was unnecessarily declared `async` and accepted `0`, although the requirement said positive integer only.
- The v2 TypeScript example omitted the declared `User | null` type and did not use the requested nullish-coalescing operator.
- The v2 Python average explanation incorrectly claimed `sum([])` raises `TypeError`; in Python it returns `0`, so division by zero is the actual issue.
- The v2 Git commands use `git checkout -b`, which works, but do not match the requested `git switch -c` form.
- Conclusion: this small run does **not** demonstrate a reliable overall improvement from the prompt configuration. More importantly, generated code needs executable unit tests.