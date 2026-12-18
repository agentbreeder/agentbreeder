// website/next.config.mjs
import { createMDX } from 'fumadocs-mdx/next';

const withMDX = createMDX();

/** @type {import('next').NextConfig} */
const config = {
  reactStrictMode: true,
  experimental: {
    // A restored Turbopack cache served the previous design's CSS alongside
    // the current HTML. Compile production assets from source on every build.
    turbopackFileSystemCacheForBuild: false,
  },
  // The site documents the focused rebuild. Old preview URLs moved to the docs root; 2.x pages
  // were removed (they live at the v2.7.3 tag) and point at the Legacy 2.x page. Temporary
  // redirects, so the 2.x URLs stay free for future pages.
  async redirects() {
    return [
      // 2026-12-18: the docs were cut to a short beginner guide; reference pages live in the repo's docs/.
      { source: '/docs/command-center', destination: '/docs/dashboard', permanent: false },
      { source: '/docs/cost', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/cost.md', permanent: false },
      { source: '/docs/evals', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/evals.md', permanent: false },
      { source: '/docs/guardrails', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/guardrails.md', permanent: false },
      { source: '/docs/identity-gate', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/identity-gate.md', permanent: false },
      { source: '/docs/kubernetes', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/kubernetes.md', permanent: false },
      { source: '/docs/local-deployment', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/local-deployment.md', permanent: false },
      { source: '/docs/manifest', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/manifest.md', permanent: false },
      { source: '/docs/mcp', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/mcp.md', permanent: false },
      { source: '/docs/models', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/models.md', permanent: false },
      { source: '/docs/registry', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/registry.md', permanent: false },
      { source: '/docs/runtimes', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/runtimes.md', permanent: false },
      { source: '/docs/services', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/services.md', permanent: false },
      { source: '/docs/subagents-skills', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/subagents-skills.md', permanent: false },
      { source: '/docs/traces', destination: 'https://github.com/agentbreeder/agentbreeder/blob/main/docs/traces.md', permanent: false },
      // Unpublished 2026-11-07: competitor comparisons that made unverified product claims.
      { source: '/blog/agentbreeder-vs-competitors', destination: '/blog', permanent: false },
      { source: '/blog/the-big-four-agent-platforms-2026', destination: '/blog', permanent: false },
      // Removed 2026-12-18: announced 2.x, which is unmaintained.
      { source: '/blog/v2-platform-substrate', destination: '/blog', permanent: false },
      { source: '/docs/preview', destination: '/docs', permanent: true },
      { source: '/docs/preview/:slug', destination: '/docs/:slug', permanent: true },
      { source: '/docs/migrations', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/a2a-protocol', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/api-stability', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/authentication', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/cli-reference', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/comparisons', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/connectors', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/deployment', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/evaluations', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/faq', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/full-code', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/gateways', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/go-sdk', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/graphrag', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/how-to', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/local-development', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/low-code', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/mcp-authoring', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/mcp-servers', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/memory', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/no-code', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/orchestration-sdk', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/orchestration-yaml', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/playground', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/polyglot-agents', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/prompts', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/providers', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/quickstart', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/rag', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/registry-guide', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/runtime-contract', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/sdks-rag', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/secrets', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/self-hosting', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/sidecar', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/tools', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/troubleshooting', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/upgrading', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/migrations/from-autogen', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/migrations/from-crewai', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/migrations/from-custom', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/migrations/from-langgraph', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/migrations/from-openai-agents', destination: '/docs/legacy-2x', permanent: false },
      { source: '/docs/migrations/overview', destination: '/docs/legacy-2x', permanent: false },
    ];
  },
};

export default withMDX(config);
