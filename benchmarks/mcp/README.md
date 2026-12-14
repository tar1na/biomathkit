# Gemma 4 with BioMathKit MCP

[Compare the four layouts](../../docs/benchmark.md#gemma-4-across-mcp-layouts) · [Saved results](gemma-2.6.1.jsonl) · [Scoring code](scores.py)

On 198 shared laboratory questions, local Gemma 4 26B A4B IT (AWQ) scored 16.7% alone, 74.2% with BioMathKit 2.6.1 in full MCP mode and 78.3% with the skill and verification. On the separate 60-question health benchmark it scored 25.0% alone, 83.3% with full MCP and 88.3% with compact MCP.

The [laboratory comparison](../laboratory/README.md) also uses full MCP for Claude Opus 5.5 and OpenAI GPT‑6.2 Sol. [Inspect their records](cloud-2.6.1.jsonl).

### How to read the Gemma records

The file contains 2,082 synthetic trials from 14–15 December 2026. Each question has one direct answer shared across layouts and one assisted answer per layout. Laboratory questions also have one answer per layout with the 2.6.1 skill and draft verification available. The lab set uses the original shared IDs, excluding L011 and L185. The Q and L prefixes identify the [health](../calculations/protocol.json) and [lab](../laboratory/cases.py) answer keys.

The model received the local FastMCP server instructions and function descriptions and schemas for each layout. It could make up to two discovery calls, two laboratory calculation attempts or one successful health calculation with a retry on invalid input. The router used its default sampling and a 4,096-token cap per completion. In the skill condition the model could supply a result path in its draft. The host attempted to verify the last successful calculation. The check status records whether the host obtained a verification result. It does not say whether the draft matched. The saved records contain final answers, call summaries and check status. They omit raw arguments and draft text.

Run `python -m benchmarks.laboratory.published` to rescore these records. Health scores use the published numerical tolerance and exact-match exceptions. An unparseable response always fails, even for an expected null. Laboratory scores require the number, unit and qualifier together.

## Separate 28-question MCP discovery pilot

Run `uv run --locked --all-extras python -m benchmarks.mcp.compare` to validate the synthetic targets and measure each tool list without contacting a model. The first size is the UTF-8 size of the listed MCP tool objects in compact JSON, including output schemas. The second counts just the function definitions sent to a chat model. A client may add instructions, cache or filter tools, and charge tokens differently.

The optional live experiment is restricted to the configured zero-rate local Gemma deployment. Supply `BMK_BENCH_URL` and `BMK_BENCH_KEY` in the environment. The URL must point to the HTTPS LiteLLM API. The runner checks provider, rates, model identity and deployment ID. The local deployment may still consume compute.

```sh
uv run --locked --all-extras python -m benchmarks.mcp.compare --live-gemma --out tmp/mcp-comparison.json
```

The same synthetic prompts run in grouped, full, compact and search modes. Each conversation receives the server instructions and the mode's real tool definitions. The model chooses up to three tool calls, executed using the local MCP client. The final output must be a number. The host checks it against the reference case, with relative tolerance 0.00001 and absolute tolerance 0.00000001. It separately records the expected calculator, the value from that calculator, calls accepted, input agreement after validation, token counts and elapsed time. The expected calculator ID must match exactly even when another equation could yield the same result. Equivalent input representations may fail the exact input check.

The first 16 questions were used during development. Twelve additional questions form a separate transfer set. Each model condition runs once per comparison with temperature zero. Small samples, a single deployment and sequential execution make this an engineering check. They cannot establish clinical validity, general agent rankings or a universal best mode.

## BioMathKit 2.6.0 pilot, 14 December 2026

One Gemma 4 26B A4B IT (AWQ) deployment answered 28 questions in each layout. All tools came from the local FastMCP client. The model received descriptions, input schemas and server instructions. A correct number and a correct tool call are different checks.

| Layout | Tools | Catalog bytes | Calls accepted | Expected calculator ran | Matching validated inputs | Correct number | Correct on 12 additional questions | Prompt tokens | Completion tokens | Median seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Grouped | 18 | 70,080 | 46.0% | 71.4% | 71.4% | 75.0% | 75.0% | 942,123 | 4,773 | 1.049 |
| Full | 95 | 384,696 | 87.1% | 92.9% | 85.7% | 100.0% | 100.0% | 1,745,907 | 2,084 | 0.703 |
| Compact | 5 | 17,122 | 100.0% | 92.9% | 92.9% | 96.4% | 91.7% | 183,289 | 2,763 | 0.853 |
| Search | 2 | 1,689 | 100.0% | 92.9% | 92.9% | 96.4% | 100.0% | 98,071 | 2,509 | 0.805 |

The grouped layout keeps methods visible without an extra discovery call. Its serialized catalog shrank by about 82% relative to full mode. The larger catalog performed better on this deployment. Full mode also accepted one supplied age absent from the question while solving a lipid problem. Check the original inputs even when the answer is correct. The two smallest layouts made more tool calls but used fewer prompt tokens overall.

[Per-question measurements](gemma.json) contain numeric outputs, tool names, validation outcomes, usage and timings. No private prompts or reasoning traces are included. Timings include model latency. The development portion was used for interface tuning. Use the 12 additional cases for a separate, limited comparison. These trials test a different interface and scoring rule from the 2.5.0 laboratory study.

The recorded run used the final error handling. An earlier run before error redaction scored 82.1% grouped, 100.0% full, 92.9% compact and 92.9% search on the same 28 prompts. Even at temperature zero, results can vary. The additional questions were selected after the first 16 development cases and were repeated in the final run. They are not an independent clinical validation set.
