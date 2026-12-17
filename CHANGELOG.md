# Changelog

## 1.1.4 (2026-12-17)

- Keys that start with `mart_` work as well as keys that start with `ull_`.

## 1.1.3 (2026-12-14)

- README: a file on your computer goes in by its path (one-time upload link); the "next update" note is gone.

## 1.1.2 (2026-12-14)

- The repository moved to https://github.com/AL-Global-Org/martllm-hermes (old links redirect). Install lines
  and links point there.

## 1.1.1 (2026-12-13)

- Fewer questions: the skill no longer checks the balance before making something (in Hermes every call
  to the signed-in server asks first, the free ones too). README and guide now say what Hermes asks about.

## 1.1.0 (2026-12-13)

- One install line that also signs in and opens a chat:
  `hermes plugins install AL-Global-Org/martllm-hermes --enable && hermes mcp login martllm && hermes`.
  README and the guide start with that line, the first thing to ask, and "press Allow".
- Model provider: no key prompt at install. It uses `MARTLLM_API_KEY`, else the key MartLLM's own setup
  saved on this computer (`~/.uberllm/key`); Hermes Desktop's Login button links one with a single
  Approve in the browser and saves it there.
- Skill: never calls MartLLM outside the tools (so Hermes always asks before spending), stops instead of
  working around a refused approval, uses `make_speech` for voice-overs, explains when a picture must be
  a link, sends a file from the user's computer with `upload_link` once MartLLM lists it, and runs no paid
  checks the user did not ask for.

## 1.0.0 (2026-12-13)

First release.

- Portable Hermes plugin (Agent Plugins v1): MCP server `martllm` (`https://api.martllm.com/mcp/connect`,
  signed in with `hermes mcp login martllm`, Hermes asks before each call) and `martllm-prices`
  (`https://api.martllm.com/mcp/public`, no account).
- Skill `martllm`: pick a model, price the request with `quote`, make it with `max_cost`, wait for videos
  and music with `wait_job`, hand over the file; Ads Studio and Facebook ads.
- Model provider `martllm` (`martllm-provider/`): MartLLM in `hermes model`, live model list without
  unavailable or adult models.
- `check.sh`: installs the pinned Hermes release in its own cache (never your `~/.hermes`), runs Hermes's
  validator, a real install, the MCP servers, skill, keyless tools and sign-in start through Hermes, the
  provider, a name scan and free live checks; `--matrix` adds the oldest supported releases.
- Needs Hermes Agent 1.0.0 or later (the model provider: 0.22.0 or later). Tested on v1.0.3, v1.0.0 and
  (provider) v0.22.0.
