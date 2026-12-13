#!/usr/bin/env bash
# Print the two Hermes plugin-catalog entries (plugin-catalog/martllm.yaml and
# plugin-catalog/martllm-provider.yaml in NousResearch/hermes-agent), pinned to the commit
# that is pushed to github.com/al-global-tech/martllm-hermes. Run it from a clone of that repo
# after pushing; it refuses a commit that is not on the remote.
set -euo pipefail
cd "$(dirname "$0")/.."
sha=$(git rev-parse HEAD)
git fetch -q origin
git branch -r --contains "$sha" | grep -q . || { echo "commit $sha is not pushed yet" >&2; exit 1; }
version=$(python3 -I -c 'import json; print(json.load(open("plugin.json"))["version"])')
pversion=$(sed -n 's/^version: *//p' martllm-provider/plugin.yaml)
cat <<YAML
# ---- plugin-catalog/martllm.yaml ----
name: martllm
repo: https://github.com/al-global-tech/martllm-hermes
sha: $sha
title: "MartLLM"
description: "Make and edit pictures, start videos and music, and price any request with a MartLLM account (Seedance, Kling, Veo, Nano Banana, Seedream and more), plus a price catalog that needs no account and the MartLLM skill. Disclosure: portable package, no Python; connects to MartLLM's hosted MCP servers at api.martllm.com (/mcp/connect after an OAuth sign-in through hermes mcp login, /mcp/public with no account); tools on the signed-in server spend from the user's prepaid MartLLM balance and are marked trust: untrusted, so Hermes asks before each call. Requests are served by third-party providers. No hooks, file access or background processes."
maintainer: al-global-tech
tier: community
category: tools
requires_hermes: ">=1.0.0"
docs_url: https://martllm.com/docs/hermes
version: "$version"
platforms: []
capabilities:
  provides_tools: []
  provides_hooks: []
  provides_middleware: []
  requires_env: []

# ---- plugin-catalog/martllm-provider.yaml ----
name: martllm-provider
repo: https://github.com/al-global-tech/martllm-hermes
sha: $sha
subdir: martllm-provider
title: "MartLLM models"
description: "Run Hermes on Claude, DeepSeek, Kimi, GLM, Qwen and other chat models with one MartLLM key and prepaid balance, through MartLLM's OpenAI-compatible API. Disclosure: model provider; prompts, tool schemas and your MARTLLM_API_KEY go to api.martllm.com (or MARTLLM_BASE_URL when you set it), and requests are served by third-party providers; the model picker reads GET https://api.martllm.com/v1/models. The key is MARTLLM_API_KEY, else the key MartLLM's own setup saved in ~/.uberllm/key (read only); Hermes Desktop's Login button links one through MartLLM's approve-in-browser link flow (POST https://api.martllm.com/api/v1/cli/link/start and /poll) and saves it to ~/.uberllm/key (mode 600). No tools, hooks or background processes."
maintainer: al-global-tech
tier: community
category: models
requires_hermes: ">=0.22.0"
docs_url: https://martllm.com/docs/hermes
version: "$pversion"
platforms: []
capabilities:
  provides_tools: []
  provides_hooks: []
  provides_middleware: []
  requires_env: []
YAML
