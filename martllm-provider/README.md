# MartLLM model provider for Hermes Agent

Run Hermes on Claude, DeepSeek, Kimi, GLM, Qwen and other chat models with one MartLLM key and prepaid
balance, through MartLLM's OpenAI-compatible API (`https://api.martllm.com/v1`).

## Install

Needs Hermes Agent 0.22.0 or later (`hermes --version`).

```bash
hermes plugins install al-global-tech/martllm-hermes/martllm-provider --enable && hermes model
```

Pick **MartLLM**, then a model. Or for one chat: `hermes chat --provider martllm -m anthropic/claude-sonnet-5.5`.

The key, with nothing to type when this computer already has one:

1. `MARTLLM_API_KEY`, when it is set (your shell or Hermes's `.env`).
2. Else the key MartLLM's own setup saved on this computer, `~/.uberllm/key` (written by
   https://martllm.com/SKILL.md or `npx martllm init`). Hermes 0.22.6 or later.
3. No key yet: in Hermes Desktop press **Login** on the MartLLM card and **Approve** in the browser; the key
   is saved to `~/.uberllm/key`, where MartLLM's other tools find it too (Hermes 0.22.6 or later). In the
   terminal, `hermes model` asks for one from https://martllm.com/dashboard/keys (it starts with `ull_`).

## What it adds

- **MartLLM** in `hermes model`, `hermes setup`, `hermes doctor` and `--provider martllm`.
- The model list is read live from `https://api.martllm.com/v1/models`; models nobody can serve right now
  and adult or uncensored models are left out of the picker (any id can still be typed).
- `deepseek/deepseek-v4-flash` for Hermes's background jobs (titles, summaries, compression), so they
  cost little.
- `MARTLLM_BASE_URL` points it somewhere else, for example a company proxy.

## Costs and privacy

Each request is billed from your MartLLM balance at what its provider charged; failed requests are not
billed. Your prompts, tool definitions and key go to `api.martllm.com` (or `MARTLLM_BASE_URL`), and
requests are served by third-party providers. The provider reads `~/.uberllm/key` and writes it only when
you press Login in Hermes Desktop. Privacy: https://martllm.com/privacy. Terms:
https://martllm.com/terms. Support: contact@martllm.com.

The MCP tools (pictures, videos, music, prices) are the other half of this repository: see the
[main README](../README.md).
