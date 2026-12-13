# MartLLM plugin for Hermes Agent

```bash
hermes plugins install al-global-tech/martllm-hermes --enable && hermes mcp login martllm && hermes
```

Then ask: "make a 5-second video of a glass bottle on a beach and save it here".

The first time, press **Allow** in the browser that opens. Hermes asks you before each request that uses your MartLLM account.

![MartLLM](assets/logo.png)

## More

Make pictures, videos, music and video ads from [Hermes Agent](https://github.com/NousResearch/hermes-agent)
with one MartLLM account, and see what a request costs before you spend. Needs Hermes Agent 1.0.0 or later
(`hermes --version`; `hermes update` gets the newest).

### What the install line does

1. Installs the plugin from GitHub and turns it on.
2. Opens MartLLM in your browser. Sign in if you are not already (Google, or a 6-digit code sent to your
   email; it makes the account if you have none) and press **Allow**. There is no key to copy.
3. Starts a Hermes chat.

Hermes Desktop: **Skills → Plugins → Install from Git**, enter `al-global-tech/martllm-hermes`, turn it on,
then run `hermes mcp login martllm` once in a terminal.

### What you can ask

- "What does an 8-second Veo 3.1 clip cost on MartLLM?" (works before you sign in)
- "Make 4 product photos of my bottle on a beach and save them in this folder."
- "Change the background of that picture to snow."
- "Turn this picture into a 5-second video, the cheapest option."
- "Make a 10-second upbeat jingle for this ad."
- "What's my MartLLM balance?"

### What is in it

| Part | What it does |
| --- | --- |
| MCP server `martllm` (`https://api.martllm.com/mcp/connect`) | After sign-in: make and edit pictures, start videos (one or up to 20 at once) and music, wait for a job, finished video ads (Ads Studio), Facebook ad campaigns built paused, your library, brand kits and balance. Hermes asks you before each call, because these calls can spend. |
| MCP server `martllm-prices` (`https://api.martllm.com/mcp/public`) | No account: find a model, read its options and price a request. Nothing is made or charged. |
| Skill `martllm:martllm` | Teaches Hermes to pick a model, price the request first, make it with that price as a cap, wait for it and save the file. |
| Model provider `martllm` (optional, `martllm-provider/`) | Adds **MartLLM** to `hermes model` so Hermes itself can run on MartLLM chat models. |

### Approvals and spending

- Each call to the `martllm` server asks first: **Allow once**, **Allow for this session** (that tool, for
  this chat) or **Add to permanent allowlist**. It asks for free calls such as your balance too; price
  lookups never ask.
- One-line runs (`hermes -z "..."`, `hermes chat -q "..."`) and scheduled jobs cannot ask, so they refuse
  every paid call you have not allowed before. Run the request in a chat, or allow that tool permanently
  once in a chat.
- Hermes prices a paid request first and sends that price as the request's cap: a request is never billed
  above it. A picture, video or track that is not made costs nothing.
- Hermes is listed on your [Connected apps](https://martllm.com/dashboard/apps) page with what it spent.
  Set a monthly limit there, or disconnect it.

### Run Hermes itself on MartLLM models (optional)

```bash
hermes plugins install al-global-tech/martllm-hermes/martllm-provider --enable && hermes model
```

Pick **MartLLM**, then a model (Claude, DeepSeek, Kimi, GLM, Qwen and more), billed from the same balance.
Works from Hermes Agent 0.22.0 or later. The key: `MARTLLM_API_KEY` when it is set, else the one MartLLM
already saved on this computer (`~/.uberllm/key`, from https://martllm.com/SKILL.md or `npx martllm init`),
so there is nothing to sign in again. No key yet: in Hermes Desktop press **Login** on the MartLLM card and
**Approve** in the browser (it saves the key there); in the terminal, `hermes model` asks for one from
https://martllm.com/dashboard/keys.

### Use a key instead of signing in (servers, scheduled jobs)

With `MARTLLM_API_KEY` set (in your shell or Hermes's `.env`), point the plugin's server at it:

```bash
hermes config set mcp_servers.martllm.url https://api.martllm.com/mcp/connect && hermes config set mcp_servers.martllm.headers.Authorization 'Bearer ${MARTLLM_API_KEY}' && hermes config set mcp_servers.martllm.trust untrusted
```

Hermes cannot do both for one server: once it has a key header it no longer uses the browser sign-in.

### Costs

MartLLM is prepaid. Each request costs what its provider charged for it, and the price is shown before
anything is made; requests that fail are not billed. Adding credit by card costs 5.5% + $0.50. Requests
sent through MartLLM are served by third-party providers. Prices: https://martllm.com/pricing.

### When something is off

- **Hermes says the MartLLM connection is broken or signed out:** run `hermes mcp login martllm` again and
  press **Allow**, then start a new chat.
- **`hermes mcp list` shows no servers:** it lists only servers you added yourself; the plugin's two
  servers still load in every chat.
- **Changing a picture or video:** Hermes needs it as a web link. Pictures Hermes made in the same chat
  already have one (it works for 6 hours); for a file on your computer, give Hermes a link to it (a small
  picture also works as it is). With the next MartLLM update, Hermes sends any file from your computer
  itself.

### Update and remove

```bash
hermes plugins update martllm          # newest version
hermes plugins remove martllm          # remove the plugin
hermes mcp logout martllm              # forget the sign-in on this computer
```

Removing the plugin does not end the sign-in on MartLLM's side: disconnect Hermes on your
[Connected apps](https://martllm.com/dashboard/apps) page so it can never spend again.

### Privacy, terms and support

- What the plugin sends: your requests go to `api.martllm.com` only. The plugin has no code, hooks or
  background processes (the optional model provider is one small Python file that reads
  `https://api.martllm.com/v1/models` and, for Desktop's Login button, MartLLM's sign-in link).
- Privacy policy: https://martllm.com/privacy
- Terms: https://martllm.com/terms
- Support: contact@martllm.com, https://martllm.com/contact
- Guide: https://martllm.com/docs/hermes

MartLLM is operated by MartLLM, Inc. This plugin is MIT licensed.
