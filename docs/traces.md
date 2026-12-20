# Agent traces from Phoenix

`agentbreeder traces` lists recent agent traces per deployment: the span tree, models, token
counts, tool calls and latency. It reads them from the stack's Phoenix (`service/phoenix`,
see [services.md](services.md)) (#907).

A new project has tracing off. An agent can't reach Phoenix by itself, so `traces: otlp` also needs
`environment.services.traces_url` and a small project service that adds Phoenix's ingest key (#1021 will
remove this step). Copy both from [Tracing](https://www.agentbreeder.io/docs/dashboard#tracing).

```bash
agentbreeder traces --stack DIR                       # every deployment whose container ran
agentbreeder traces ID --stack DIR --last 50          # one deployment (ID from `list`)
agentbreeder traces --trace TRACE_ID --stack DIR      # one trace, as a tree
agentbreeder traces ID --stack DIR --since 2026-11-13 --json
```

`--environment ENV` picks the stack environment when there is more than one. With no `ID`, the
deployments listed are those that are starting, ready, removing or disabled (not removed, failed or
awaiting approval). `--last N` (1–200, default 20) applies per deployment. `--since` takes a UTC day or an ISO time. `--project NAME` (with
`--trace`) names the Phoenix project when the trace's deployment isn't in this state.

## Where the traces come from

- **Phoenix:** the stack's single `service/phoenix@*` service, on its loopback host port
  (`http://127.0.0.1:<port>`, from the stack state). `--stack DIR` is required: without a stack
  there is no Phoenix (`TRACES_NO_PHOENIX`).
- **Key:** the stack's stored `read-key`. From `service/phoenix@1.1.0` on, the bootstrap mints
  it as a personal API key of the VIEWER user `agentbreeder-reader`, and Phoenix refuses every
  write made with it (#925). A stack on phoenix 1.0.x has no read key, so `traces` uses the
  stored `ingest-key` instead: the system API key, which is **admin-equivalent** in Phoenix (it
  could also write or delete). The answer then carries a note in `notes` (and `NOTE:` on stderr
  in text mode) saying so; move the stack to `service/phoenix@1.1.0` and run `services up` to
  mint the read key. Either key is only sent with `GET` to that loopback URL. `traces` never
  prints it, never follows a redirect, and never uses a proxy (`HTTP_PROXY` is ignored).
- **Known limit:** the port is the one `services up` recorded. Only the host is fixed, not the
  listener. If Phoenix is stopped and another local process takes that port, the key goes to it.
  This is the same exposure as the other stack keys the CLI uses on loopback (the gateway master
  key).
- **API (phoenix 21.0.0):**
  - `GET /v1/projects`
  - `GET /v1/projects/{project}/traces?start_time&end_time&sort=start_time&order=desc`
  - `GET /v1/projects/{project}/spans?trace_id=…` and `?parent_id=null&attribute=agentbreeder.deployment_id:"<id>"`

  Pages are at most 1000 rows, with at most 20 pages per listing, 500 spans per trace, 16 MiB
  per answer and a 512-character page cursor. Each request has a 10 s timeout, and one command
  makes at most 400 requests within 120 s (`TRACES_LIMIT`).

## Which deployment a trace belongs to

The runtime names its Phoenix project after the agent, so `X` and `X-candidate` share project
`X`. A deployment ID is attributed in one of two ways:

| `attribution` | How |
|---|---|
| `exact` | The trace's root span carries `agentbreeder.deployment_id`. Deploy gives every model-access container `AGENTBREEDER_DEPLOYMENT_ID`, and a runtime that records it as that root-span attribute (`runtime/adk@1.2.0` does, on `agent_turn`) is attributed exactly. |
| `window` | The runtime doesn't record it (`runtime/adk` ≤ 1.1.0), so the trace started in the project during the deployment's lifetime: from its creation to its removal, or to its last update when it failed or was disabled, or until now. A deployment awaiting approval never ran and has no traces. |

A deployment's runtime never changes, so either all of its traces are `exact` or none are.
`exact` means only that the agent's runtime reported this ID; it is not authenticated. An
agent's own code could put another deployment's ID on its spans. Only a 32-hex ID counts; any
other value is treated as absent.
- **Others' traces:** in window mode, traces that carry another deployment's ID are left out.
  Three times `--last` are read for that, so when a busy tagged deployment shares the project,
  fewer than `--last` may still be shown.
- **`overlapping`:** when a trace is window-attributed, any other deployment of the same project
  whose lifetime overlaps and whose traces carry no ID is listed in `overlapping` (and warned
  about on stderr), because its traces can't be told apart.
`--trace` reports the deployment only when exactly one candidate fits.

### A trace still arriving

Phoenix receives a turn's spans in batches, and the root span (`agent_turn`, which carries
`agentbreeder.deployment_id`) ends last, so it arrives last. A read made a few seconds after the
reply can find some spans but no root. Such a trace has `"incomplete": true`: every span in it
has a parent, its spans were not cut by a limit (`spans_truncated` is false), and its earliest
orphan span carries no deployment ID. Its spans and tokens are partial, and it is **never
attributed by time**, because its root may still carry a deployment ID (#1010):

- `--trace` gives it `deployment_id` and `attribution` null and does not list `overlapping`
  deployments for it.
- A deployment's list keeps it, because it started in that deployment's project and window.
  There `deployment_id` is the deployment asked for, not an attribution, and `attribution` is
  null. Like a window-matched trace it may be another deployment's, so overlapping deployments
  that don't record their ID are listed in `overlapping`. A deployment whose runtime has already
  tagged a trace is read by its tagged roots, so a trace whose root is not in yet is not listed.
- Text output marks it `(still arriving)`. `--trace` says to read it again in its tree; a list
  prints a `NOTE:` saying so on stderr. The console says the same and offers **Read again**.

When the root arrives, the same trace reads complete and is attributed as usual. A root that never
arrives (the runtime stopped mid-turn) leaves the trace incomplete, and so does an untagged root
whose parent is outside the trace (a propagated `traceparent`), which never clears; a tagged one is
attributed `exact`. Tested with a fake Phoenix that reproduces the partial read seen in the #907
live run, and with the console's fake CLI; not yet re-run against a live Phoenix.

## What is shown, and what never is

Shown: span names, kinds (OpenInference), status, latency, model names, token counts, tool
names and error messages. Token counts come from each span's `llm.token_count.*` (Phoenix also
maps `gen_ai.*` usage onto those attributes). One model call can carry its counts on nested
spans: `runtime/adk` puts the same counts on the `call_llm` CHAIN span and on its
`generate_content` LLM child. So a trace's total adds a span's prompt (or completion) count only
when no span under it carries a prompt (or completion) count, and each model call is counted once
(#1009). `tokens_counted` is `true` when all of a span's counts are in the total. Under a parent
cycle (malformed data), each span in the cycle is counted. Tested
with a fake Phoenix holding the span counts from the #907 live run, where the total now matches
the runtime's and LiteLLM's 3,663 in, 211 out; not yet re-run against a live Phoenix. The tree still shows every span's
own counts, and marks the outer ones "counted in a span under it". Never read out: message content
(`input.value`, `output.value`, tool arguments and results, retrieved documents), because it
holds customer messages. Every string from Phoenix is redacted with the same stored-secret values
as `logs`. If one of them can't be read, nothing is printed (`REDACTION_INCOMPLETE`). Each
string is then flattened to one line without control characters and cut (200 characters, 300
for errors).

`runtime/adk@1.5.0` writes two more groups of span
attributes, which `traces` does not read out yet: `agentbreeder.subagent` (the sub-agent's name)
on a sub-agent's agent, model and tool spans and on the `ask_<name>` tool span that started it,
and `agentbreeder.skill.name`, `.version`, `.sha256` and `.resource` on a `load_skill` or
`load_skill_resource` tool span. A loaded skill's text is replaced by a label before a span is
exported (see [agent-yaml.md](agent-yaml.md#runtimeadk150)).

`runtime/adk@1.5.0` also sends a turn's spans when the turn ends, and sends the spans of a turn a
gateway guardrail blocked without content (#1106): `traces --trace` then shows the span tree with
kinds, times and token counts, and no input, output or error text; a span's name is cut to its
first word (`execute_tool`, not the tool's name). One live run against Phoenix (2026-11-19,
macOS, `docs/superpowers/verification/1106-blocked-turn-live.md`) read Phoenix's stored spans:
the blocked turn's spans had no input or output, and `agent_turn` kept the guardrail and entity
labels. `traces --trace` was not run on it.

## `--json` (schema_version 1)

The console's Try it and eval report viewer use `traces --trace TRACE_ID --stack DIR
--environment ENV --json` for the **Trace spans** panel, and an agent's Traces tab uses `traces ID
--stack DIR --environment ENV --last N --json` (see [command-center.md](command-center.md)).

```json
{
  "schema_version": 1,
  "phoenix": "http://127.0.0.1:57340",
  "traces": [
    {
      "trace_id": "40534d25d484451c76d0f23168d19418",
      "project": "northwind-support",
      "deployment_id": "18bc2abed83946b6a52c045e973d1844",
      "attribution": "window",
      "start_time": "2026-11-14T03:10:33.358423+00:00",
      "end_time": "2026-11-14T03:10:33.399734+00:00",
      "latency_ms": 41,
      "status": "error",
      "session_id": "s-1",
      "turn_id": "turn-1",
      "fallbacks": 0,
      "served_by": ["support-model"],
      "models": ["gemini-2.5-flash"],
      "tokens": {"prompt": 321, "completion": 70, "total": 391},
      "tool_calls": [
        {"name": "lookup_order", "status": "error", "latency_ms": 11, "span_id": "b1eaa89e532f0dc9"}
      ],
      "spans": [
        {"span_id": "a623a1e273310546", "parent_id": null, "name": "agent_turn", "kind": "AGENT",
         "status": "unset", "start_time": "…", "latency_ms": 41, "model": null, "tokens": null,
         "tool": null, "error": null, "tokens_counted": null}
      ],
      "spans_truncated": false,
      "incomplete": false
    }
  ],
  "overlapping": [],
  "truncated": false,
  "notes": []
}
```

- `spans` is flat, in start order. The tree comes from `parent_id`; a span whose parent isn't
  in the list is a root.
- `tokens_counted` per span is `true` when all its counts are in the trace's `tokens`, `false`
  when a span under it carries one of the same counts (the same model call's), and null when it
  has no counts.
- `incomplete` is `true` when the trace has no root span yet (see *A trace still arriving*).
- `fallbacks` and `served_by` come from the root span's `agentbreeder.fallbacks` and
  `agentbreeder.served_by`, which `runtime/adk@1.3.0` sets (#1039): how many gateway fallbacks the turn's model calls took, and the aliases that answered.
  `fallbacks` is null and `served_by` is `[]` for older runtimes, a turn with no gateway call, or
  a root span that hasn't arrived yet. Only gateway aliases are kept (at most 10). The text output
  adds `fallback: ALIAS` to a turn a fallback served.
- `cached_prompt_tokens`, `unknown_tools` and `guardrail` come from the root span of
  `runtime/adk@1.4.0` (#1056, #1074, #1024 G2):
  - `cached_prompt_tokens`: the prompt tokens the provider reported reading from its cache, a part
    of `tokens.prompt`; null for older runtimes. The text line adds `cached N` when it is above 0.
  - `unknown_tools`: tool names the model asked for that the agent does not have (at most 10).
    The runtime refused them, so they are not in `tool_calls`. The text line adds
    `unknown tools (refused): NAME`.
  - `guardrail`: `{"action": "blocked", "name", "entity"}` when a gateway guardrail blocked the
    turn (`MODEL_BLOCKED`), else null. Only the guardrail name and the entity type, never the
    matched text; a value of another shape is null. The text line adds
    `blocked by guardrail NAME (ENTITY)`.
- `status` is `ok|error|unset` per span (a span with `tool.error` is `error`), and `ok|error`
  per trace.
- `notes` explain empty results: a deployment whose agent has no Phoenix project yet, one that
  never ran (awaiting approval), or one that stopped before `--since`.
- With `--since`, a deployment whose runtime tags its traces shows only its own traces in that
  window (possibly none). It never falls back to the window.
- `deployment_id` and `attribution` are null when `--trace` can't attribute the trace, or the
  trace is still arriving. In a deployment's list, `attribution` is null for a trace still
  arriving.
- `truncated` (and `spans_truncated` per trace) means a limit cut the answer. Reaching `--last`
  doesn't set it.
- Errors: `[CODE] message` on stderr, and with `--json` also `{"schema_version": 1, "error":
  {"code", "message"}}` on stdout, exit 2. Codes: `TRACES_NO_PHOENIX`, `TRACES_UNREACHABLE`,
  `TRACES_AUTH`, `TRACES_PHOENIX_ERROR`, `TRACES_LIMIT`, `TRACES_NOT_FOUND`, `TRACES_SINCE`, `ID_INVALID`,
  `TRACE_ID_INVALID`, `PROJECT_INVALID`, `NOT_FOUND`, `USAGE`, `REDACTION_INCOMPLETE`, and the
  state codes (`STATE_*`).

## Not yet

- Traces of eval runs linked from `release` in the CLI. The console's eval report viewer opens
  a case's trace (see [command-center.md](command-center.md)).
- Message content (`--content`).
