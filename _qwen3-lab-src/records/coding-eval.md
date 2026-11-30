# Coding evaluation set

Run each prompt against both `qwen3:1.7b-q4_K_M` and `qwen3-coder-assistant`. Compare correctness, clarity, edge cases, and whether the model admits uncertainty. Do not judge by verbosity.

1. Debugging: In JavaScript, explain why `items.map(async item => save(item))` does not wait for all saves, and show a safe fix that waits for completion.
2. Python: Write a function that parses a positive integer from a string. Reject whitespace-only strings, decimals, negatives, and non-numeric input with a clear error. Include tests.
3. Security: Explain why interpolating user input into an SQL query is unsafe and show a parameterized example using a generic placeholder style.
4. TypeScript: Given `const user = await getUser(); console.log(user.name);`, list the nullability issue and show a type-safe approach without using `any`.
5. Reasoning: A function is slow on a large array. Explain how to measure the bottleneck before proposing an optimization. Do not assume the algorithm is the cause.