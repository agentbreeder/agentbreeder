# AgentBreeder

> **3.x is a rebuild, not an upgrade from 2.x.** No 2.x command, config or data carries over,
> and 3.x neither reads nor changes 2.x state in
> `~/.agentbreeder` (`agentbreeder doctor` reports when it finds some). If you use 2.x, pin
> `agentbreeder<3`. Until 3.x has a final release, a bare `pip install agentbreeder` still
> installs 2.7.3, which is unmaintained and has known functional and security issues; see
> [Legacy 2.x](https://www.agentbreeder.io/docs/legacy-2x).

**Alpha preview of a focused rebuild, not a production release.**

AgentBreeder is being rebuilt around deploying existing agents into customer-controlled infrastructure. This preview provides manifest validation, Docker diagnostics, a local deployment lifecycle with SQLite history, and a real HTTP sample service.

Deploys pass a **deploy-time identity gate**: the agent must already exist in your identity provider (Entra, Keycloak, Okta (experimental), AWS or a static file), with an active sponsor, a valid review date and the required scoped grants. Optional controls are a Cedar/OPA/AuthZEN policy check, second-person approval, a kill switch and a hash-chained local audit log; see [docs/identity-gate.md](https://github.com/agentbreeder/agentbreeder/blob/main/docs/identity-gate.md). Operators can also put local deployments behind an MCP egress boundary that enforces policy on every MCP Streamable-HTTP tool call. Production deployment is **not implemented yet**; a local single-user command center and a Kubernetes target for local clusters are a preview ([docs/command-center.md](https://github.com/agentbreeder/agentbreeder/blob/main/docs/command-center.md)). The local sample lifecycle and fresh-install demo have been verified against Docker Desktop on macOS. There are no simulated deployments or placeholder production endpoints.

## Install the preview

`3.0.0a4` is an alpha preview, on [PyPI](https://pypi.org/project/agentbreeder/3.0.0a4/) and
[npm](https://www.npmjs.com/package/agentbreeder/v/3.0.0-alpha.4). Each command pins the exact
version. A bare `pip install agentbreeder` installs 2.x (see the notice above).

```sh
pip install "agentbreeder[eval]==3.0.0a4"                               # in a virtual environment
uvx --from "agentbreeder[eval]==3.0.0a4" agentbreeder quickstart --dry-run   # needs uv
npx agentbreeder@3.0.0-alpha.4 quickstart --dry-run                       # needs Node 18+ and uv
```

The npm package is a launcher that runs the same PyPI release through `uvx`; see
[npm/README.md](https://github.com/agentbreeder/agentbreeder/blob/main/npm/README.md).

`npx` and `uvx` do not install an `agentbreeder` command, so repeat the prefix for each command
(`npx agentbreeder@3.0.0-alpha.4 up`), or install the command with
`uv tool install "agentbreeder[eval]==3.0.0a4"` (with `3.0.0a2`, run on macOS on 2026-11-11: `--version`, `doctor`,
`quickstart`). If a bare `agentbreeder` fails with `No module named 'cli'` or is not `3.0.0a4`, an
older install comes first on your `PATH`: find it with `which -a agentbreeder` and see
[removing an older install](https://www.agentbreeder.io/docs/install#an-older-agentbreeder-on-your-path).

The [`v3.0.0a4` GitHub release](https://github.com/agentbreeder/agentbreeder/releases/tag/v3.0.0a4)
carries a hashed requirements file for `uv pip install --require-hashes -r
requirements-3.0.0a4.txt` (or `pip install --require-hashes -r …`).

With `3.0.0a4` from PyPI and npm on 2026-12-20, on macOS (Apple silicon) with Docker Desktop: `quickstart` through
pip, uvx and npx, and the website guide (a new agent, documents, a tool, a sub-agent) through pip with Gemini.
Northwind, `agentbreeder up` and `kind` have not been run from the published `3.0.0a4`.

What has been verified, installing `3.0.0a2` from the public registries on 2026-11-11, on macOS
with Docker Desktop, in a clean sandbox (fresh `HOME` with `~/.docker` linked in for the Docker context, empty package caches, no checkout; Docker images on the host were not cleared):

- pip, uvx and npx each ran a real `agentbreeder quickstart`.
- `agentbreeder up` started through uvx and npx. Through npx, a script drove Northwind through the
  command center's API as the UI does, with no browser: services, `release` (61/61 evals) on local
  Docker, a local `kind` cluster, `promote` by digest (61/61 on the cluster), then removal of both
  deployments, the cluster and the services.
- With `3.0.0a1` on 2026-11-10, Northwind also ran through the CLI commands below from a pip
  install (61/61, a live `/invoke`, full teardown). Those CLI commands have not been run on
  `3.0.0a2`.
- **Linux, install and `doctor` only, and on `3.0.0a1`.** On Ubuntu 24.04 in a container (Node
  18.19.1), each path installed and ran `--version` and `doctor`. Nothing has been run on Linux
  with `3.0.0a2`, and a real `quickstart` or Northwind has never been run on Linux.

## Try the complete local demo

Requires Python 3.11+ and a running Docker engine with a local context. The demo has been run on
macOS; on Linux only the install and `doctor` have been checked.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install "agentbreeder[eval]==3.0.0a4"
.venv/bin/agentbreeder quickstart
```

To work from a checkout instead, see Develop below. `agentbreeder quickstart --dry-run` runs `doctor` and validates the sample without building or deploying anything.

The demo builds a real sample image, deploys it, invokes its HTTP endpoint, retries the same deployment, verifies saved history, and removes its container and temporary image tag. It prints progress and the private directory containing its history and recovery files. No model account or API key is needed. Initial image downloads need internet access.

A successful run ends with:

```text
3/5 Invocation succeeded: http://127.0.0.1:…
4/5 Retry reused …; history persisted.
5/5 Sample container removed. History retained.
```

This sample echoes JSON; it is not an AI agent. Use a fresh environment: an older installation may expose the 2.x CLI.

## If the demo stops

Run `.venv/bin/agentbreeder doctor` first. Start Docker Desktop or your local Docker Engine if it cannot connect. The demo never installs or restarts Docker automatically.

| Problem | Next step |
|---|---|
| Docker cannot connect | Start the engine, check `docker context show`, then rerun doctor. |
| Remote Docker context or `DOCKER_HOST` override | Choose a local Unix-socket context and unset the override. |
| Image build fails | Run `.venv/bin/agentbreeder example http-agent`, then `docker build http-agent`, to see the build error; check registry access. |
| Deployment or cleanup fails | Keep the printed state directory. Follow the printed removal command, or use the recovery commands below. |

```sh
export AGENTBREEDER_OPERATOR_CONFIG=DEMO_DIRECTORY/operator.yaml
.venv/bin/agentbreeder status DEPLOYMENT_ID --state-dir STATE_DIRECTORY --json
.venv/bin/agentbreeder remove DEPLOYMENT_ID --state-dir STATE_DIRECTORY --local
```

If no ID was printed, retry `deploy DEMO_DIRECTORY/agent.yaml --state-dir DEMO_DIRECTORY/state --local --environment dev` (with the same `AGENTBREEDER_OPERATOR_CONFIG`) to reconcile the saved request, then remove its returned ID. Do not delete state while a workload remains. Demo history is stored in a temporary directory and may be cleared by the OS; copy it privately if needed.

## Bring your own agent

Follow [the local image guide](https://github.com/agentbreeder/agentbreeder/blob/main/docs/first-deployment.md). Supply a trusted stateless HTTP container, a real immutable image ID/digest, and a health path returning HTTP 200. Containers run as UID 65532 with a read-only filesystem and publish only to loopback. Images declaring volumes are unsupported. Secrets are local files mounted read-only (`agentbreeder secret set`; see [local deployment](https://github.com/agentbreeder/agentbreeder/blob/main/docs/local-deployment.md)).

Local OS/Docker permissions are the control boundary. Production permissions, approvals and authenticated invocation are later work. Status shows the last recorded observation, not a live health guarantee.

## Build an agent with its backing services (preview)

`agentbreeder build` turns an `agent.yaml` (registry references for the runtime, prompt,
knowledge, tools and evals; no agent code) into an image, and `agentbreeder release` deploys a
candidate, runs its eval set and promotes it only if the gate passes. `agentbreeder services up`
starts the services the agent needs from a `stack.yaml` (Postgres with pgvector, a LiteLLM
gateway, Phoenix, project services) on local Docker and writes a demo operator config for them.
The Northwind example runs this way end to end on macOS with Docker Desktop (61/61 evals, from a
checkout on 2026-11-08 and from PyPI `3.0.0a1` on 2026-11-10; on `3.0.0a2` it has run through the
command center, not these commands). It has not been run on Linux. With
`agentbreeder` on your `PATH`:

```sh
agentbreeder example northwind   # copies it to ./northwind
cd northwind
agentbreeder services up --environment dev --env-file ~/.env --yes
agentbreeder release agent.yaml --stack . --environment dev
agentbreeder services down --purge --yes   # after `agentbreeder remove ID --local --stack .`
```

To create your own agent, follow the short guides (run on macOS, Gemini only):
[with Claude or your IDE](https://www.agentbreeder.io/docs/create-with-claude),
[by hand](https://www.agentbreeder.io/docs/your-own-agent) or
[in the dashboard](https://www.agentbreeder.io/docs/dashboard).

Local-only preview: see [src/agentbreeder/examples/northwind](https://github.com/agentbreeder/agentbreeder/blob/main/src/agentbreeder/examples/northwind/README.md),
[agent.yaml](https://github.com/agentbreeder/agentbreeder/blob/main/docs/agent-yaml.md) and [services](https://github.com/agentbreeder/agentbreeder/blob/main/docs/services.md).

## Local command center (preview)

`agentbreeder up` starts a web UI on `127.0.0.1` for one person. It onboards a project, starts its services after a grant review, runs the eval-gated release, and deploys that same image by digest to a local `kind` cluster. Every action runs the CLI, so the identity gate, policy, audit and eval gate still apply. Run `uvx --from "agentbreeder[eval]==3.0.0a4" agentbreeder up`. From the published `3.0.0a2` on macOS on 2026-11-11, Northwind passed 61/61 on local Docker and 61/61 on `kind`, driven by a script through the command center's API, with no browser. It has not run on Linux, and no production cluster has been tested. See [docs/command-center.md](https://github.com/agentbreeder/agentbreeder/blob/main/docs/command-center.md).

## New in `3.0.0a4`

These are new since `3.0.0a3`. Each item says what ran and what did not; every run was on macOS
x86_64 with Docker Desktop, and nothing here has run on Linux, on arm64 or on a production
cluster.

- **Runtimes for other frameworks.** `runtime/langgraph@1.0.0`, `runtime/openai-agents@1.0.0`,
  `runtime/deepagents@1.0.0` and `runtime/crewai@1.0.0`, on a shared runtime kit with
  default-deny egress. Northwind passed 61/61 on each, on local Docker and on `kind`. Only
  LangGraph is verified, for the `new agent` starter and one tool with Gemini, from a wheel in a
  clean sandbox. A Claude Agent SDK runtime also passed Northwind 61/61 (on a stack pinned to
  `service/litellm@1.4.0`) but is not shipped or supported.
  Agent protocol v1 and `agentbreeder conformance` check a built image; 26 of 39 checks are
  built, so no runtime is called conformant. See
  [docs/runtimes.md](https://github.com/agentbreeder/agentbreeder/blob/main/docs/runtimes.md).
- **Sub-agents and skills** (instruction packs) in `agent.yaml` on `runtime/adk@1.5.0`, run with
  Gemini; `cost --by subagent` and per-tag eval rates.
- **Gateway.** `service/litellm@1.3.0` and later refuse request-side provider routing, and every
  deployment key is limited to chat and embeddings (Docker test, no real provider); `@1.4.0` adds the Anthropic Messages route (Docker test
  against stub providers only); `@1.5.0` adds Vertex AI, config-only and never called.
- **Registry.** Git registry sources with a trust list and `agent.lock` v2, tested only against a
  local `git http-backend`.
- **Console.** Password sign-in, notifications, Registry ▸ Runtimes and Skills, a framework badge
  and filters, and the design system v2 theme.
- **Kubernetes building blocks, not run on a real (non-`kind`) cluster:** a cluster provider
  interface; a `token` provider whose `cluster connect token` checks a cluster and then refuses
  (its checks ran once on a local `kind` cluster); restricted accounts and seven admission
  policies (`cluster up --restricted`, run on local `kind` with Kubernetes 1.37 only); and
  `services render --cluster` (a Helm chart, never installed).

## Develop

From a checkout of this repository:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/python -m pytest
.venv/bin/ruff check src tests scripts
.venv/bin/ruff format --check src tests scripts
.venv/bin/python -m build
```

Read [the manifest contract](https://github.com/agentbreeder/agentbreeder/blob/main/docs/manifest.md), [architecture](https://github.com/agentbreeder/agentbreeder/blob/main/ARCHITECTURE.md), [contributing guide](https://github.com/agentbreeder/agentbreeder/blob/main/CONTRIBUTING.md), and [security policy](https://github.com/agentbreeder/agentbreeder/blob/main/SECURITY.md).

## Compatibility

This is a clean rebuild, incompatible with 2.x. Do not use it to upgrade an existing AgentBreeder installation. No data migration or production deployment path exists yet. The legacy implementation remains in Git history at `7b086d9`; existing 2.x deployments and published 2.x packages are unaffected.

Engineering tracking: [#648](https://github.com/agentbreeder/agentbreeder/issues/648). Apache 2.0; see LICENSE and TRADEMARK.md.
