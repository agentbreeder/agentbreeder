# 3.0.0a4 from the public registries (#1209)

2026-12-20, `agentbreeder[eval]==3.0.0a4` from PyPI, macOS on Apple silicon (arm64), Docker Desktop, a fresh
`HOME` with `DOCKER_CONFIG` pointing at the user's own (for the Docker context). Docker images on the host
were not cleared. Model: Gemini, the starter's default.

## Install and quickstart

| Path | Result |
|---|---|
| pip, macOS | `--version` 3.0.0a4; `quickstart` 5/5 |
| uvx, macOS | `--version` 3.0.0a4; `quickstart` 5/5 |
| pip, Linux aarch64 (`python:3.12-slim`, no Docker inside) | install and `--version`. `doctor` ran and exited 1, because the container has no Docker |
| npx, macOS (`agentbreeder@3.0.0-alpha.4` from npm) | `--version` 3.0.0a4; `quickstart` 5/5 |

## The website guide

A script took the titled files from the pages in `website/content/docs/` and ran the pages' commands. Where a
page says to change or add a few lines, the script made that edit. For the features and tracing steps it
merged the `agent.yaml` snippets itself, so pasting them by hand was not tested.

| Page | What ran | Result |
|---|---|---|
| `your-own-agent.mdx` | `new agent shop --model gemini`, `services up`, `build`, `release`, `invoke` | `release` 2/2, reply received |
| `your-own-agent.mdx`, steps 4 to 8 | prompt, documents, the `orders` tool, tests | `release` 4/4; `invoke` gave order A100's status |
| `change.mdx` | a new document and test, `agent set-ref`, `release`, `--rollback`, `registry diff`, `evals list` | `release` 5/5; rollback done |
| `add-features.mdx` and the tracing steps of `dashboard.mdx` | notes, the product graph tool on one sub-agent, the trace proxy, `runtime/adk@1.5.1` | `release` 5/5 |

After the last release:

- `invoke --json` for "Which battery and charger fit the X100 camera?" reported `runtime/adk@1.5.1`,
  `tools: [ask_accessories, related_products]` and one call to the sub-agent `accessories`, with the right
  battery and charger in the reply.
- A note saved in one session was used in another session of the same customer.
- `agentbreeder traces` listed the three turns with their tools.
- `agentbreeder eval`, run after a ref changed and before `build`, stopped with `LOCK_STALE`.

Runtimes run on arm64: `runtime/adk@1.4.0` (the first three rows) and `runtime/adk@1.5.1` (the last row).

## Not run from the published 3.0.0a4

Northwind, `agentbreeder up` and the console, `kind`, MCP servers, skills, the LangGraph, OpenAI Agents SDK,
Deep Agents and CrewAI runtimes, providers other than Gemini, the voice and image examples, and any
deployment on Linux.
