---
name: martllm
description: Make and edit pictures, videos, music and voice-overs with the user's MartLLM account through the martllm MCP tools, and price any request first. Use for ANY request to make or edit an image, photo, video, song, music track or ad, even when the user does not name MartLLM or a model; also to find a model, compare prices, check the MartLLM balance, or put made pictures and videos into Facebook ads.
license: MIT
---

# MartLLM in Hermes

MartLLM is one account and one prepaid balance for picture, video, music, voice and chat models
(Seedance, Kling, Veo, Nano Banana, Seedream and many more). A request costs what its provider charged
for it and the price is known before anything is made; a request that fails costs nothing. Requests are
served by third-party providers.

This plugin gives you two MCP servers:

| Server | Needs an account | Tools |
|---|---|---|
| `martllm-prices` | no | `list_models`, `get_model`, `quote` |
| `martllm` | yes, the user signs in once | everything above, plus `generate_image`, `edit_image`, `start_video`, `start_videos`, `image_to_video`, `start_music`, `make_speech` (voice-overs) and `upload_link` (send a file from this computer), where the server lists them, `wait_job`, `get_job`, `list_library`, `list_kits`, `balance`, the Ads Studio tools (`studio_*`) and the Facebook ads tools (`meta_ads_*`) |

Make, price and check everything through these tools, so Hermes asks the user before anything is spent.
Never make, edit or price anything by calling the MartLLM API yourself (curl, Python, a script), even
when a key is in the environment, and never look for a MartLLM key or sign-in (`.env`, `mcp-tokens`,
settings). The one exception is sending a file from the user's computer (below), which is free. When a
paid MartLLM tool cannot be used here (a one-line run with nobody to approve, or no sign-in), tell the
user how to run it in a chat and stop; do not build the result another way unless they ask.

## When the user is not signed in

If the `martllm` tools are missing, or a call answers that sign-in is needed, tell the user to run this
once in a terminal, sign in to MartLLM in the browser that opens and press **Allow**:

```
hermes mcp login martllm
```

Then start a new chat (or type `/reload mcp`). There is no key to copy. Until then, prices still work
through `martllm-prices`. Do not try to repair the connection yourself: do not read or change Hermes's
settings, sign-in files or the plugin, and do not test the server with commands. Say what is missing and
stop.

## Make something: the steps

Use the `martllm-prices` copies of `list_models`, `get_model` and `quote` for looking up and pricing:
they never spend, so Hermes does not stop to ask the user. Quote on the `martllm` server instead when the
request uses the user's brand kit or a file from their library. Use the `martllm` server for everything
that makes something.

1. **Pick the model.** If the user named one (for example "Seedance 2.5" or "Veo 3.1"), find its id with
   `list_models` (`type`: `image`, `video`, `music`, `speech`, and words from the name in `search`).
   Otherwise pick a fitting, available model from `list_models` and say which one you chose.
   Skip models marked `available: false` and, for business work, models marked `nsfw: true`.
2. **Read its options.** `get_model` returns `parameters`, a JSON Schema of what a request takes
   (length in seconds, resolution, aspect ratio, number of pictures, which source picture it needs).
   Use only options it lists.
3. **Price it first.** Send the exact request to `quote`. It makes nothing and charges nothing, and it
   returns the corrected request, `cost_usd` and `max_cost_usd`. Tell the user the price in US dollars
   before a paid call, and wait for a yes when it is more than a few dollars or when they asked to be asked.
4. **Make it** with the corrected request and `max_cost` set to the quote's `max_cost_usd`. A request is
   never billed above the `max_cost` it was sent with.
   - New picture: `generate_image`. Change a picture: `edit_image` (`image_url` or `input_images`, as
     https links).
   - Video: `start_video` (a first frame in `image_url`, reference pictures in `input_images`).
     Several videos at once (several prompts, one per picture, or several takes): `start_videos`
     (up to 20; `quote_only` prices them all). Picture and then video in one step: `image_to_video`.
   - Music or a sound effect: `start_music`. A voice-over: `make_speech`. If the server does not list
     `make_speech`, say that MartLLM voice-overs cannot be made from Hermes yet (they can at
     https://martllm.com/create); never call MartLLM for one another way.
   - A picture or clip to change or animate: use the link of one made in this chat (it works for 6
     hours), a file from `list_library`, or a link the user gives. For a file on the user's computer:
     if the server lists `upload_link`, call it, send the file with `curl -sS -T <file> '<upload_url>'`
     (no key; the link works for 15 minutes) and pass the `file_...` id it answers. Otherwise a small
     picture (under about 100 KB) works as a `data:` URI; for a bigger one, ask the user for a link.
5. **Wait for videos and music.** Call `wait_job` with the job id (or `job_ids`, up to 20 at a time). Each
   call waits at most 50 seconds; when `done` is false, call it again. A job keeps running whether or not
   you wait: never start the same video again because it is slow. An unfinished job says how long it
   has run and how long such a job usually takes.
6. **Hand it over.** Show the links. Do not run paid checks the user did not ask for (for example
   transcribing a voice-over to check it); look at a picture or video with your own tools instead. Picture links from `generate_image` and `edit_image` open for
   6 hours. When the user wants the file on their computer, download the link into their folder with your
   file or terminal tools and say where you saved it.

## Other things you can do

- **Balance:** `balance` gives what can be spent now and what is held for jobs still running. Out of
  credit: the user adds it at https://martllm.com/dashboard/account#add-credit (card top-ups cost
  5.5% + $0.50).
- **Same face, product or look across models:** `list_kits` lists the user's brand kits; pass a kit's
  id or name as `kit` to `generate_image`, `edit_image`, `start_video` or `start_music`.
- **Earlier files:** `list_library` lists pictures, videos and audio the user kept (when their account
  keeps a library). A picture's `file_...` id can be the source picture of a new request.
- **Finished video ads for a product:** `studio_list_templates` shows the ad templates with a preview and
  a price, `studio_add_product` adds the product from its web page, `studio_make_ad` with `dry_run`
  prices the ad and without it makes it; follow it with `studio_get_ad` (about 5 to 10 minutes) and give
  the user the finished link. Tell the user the price before making it.
- **Facebook ads:** `meta_ads_connect` says whether the user's Facebook login is connected (if not, give
  them `connect_url` to open). `meta_ads_upload` puts a picture or video made here into an ad account,
  `meta_ads_launch` builds a campaign with one ad per picture or video, all paused: nothing runs until the
  user switches it on in Facebook Ads Manager. Use only a daily budget the user gave, and never invent
  claims, prices or reviews in ad text.

## When a call fails

| The answer says | What to do |
|---|---|
| not enough credit (`insufficient_credits`) | ask the user to add credit (link above), or pick a cheaper model |
| a key or monthly limit was reached (`key_spend_cap_exceeded`, `member_budget_reached`) | tell the user; the account owner raises the limit on martllm.com |
| approval needed (`approval_required`) | give the user the approval link from the message; once they approve, send the same call again |
| nobody can make that model right now (`no_available_provider`) | try again in a minute, or pick another model |
| the request is wrong (`invalid_request`) | fix what the message names; do not resend it unchanged |

A failed picture, video or track costs nothing.

## Approvals in Hermes

Hermes asks the user before each call to the `martllm` server, because these calls can spend money, and
it asks for the free ones too (`balance`, `upload_link`, `list_library`). The user can answer **Once**,
**Session** (that tool, for the rest of the chat) or **Always**. Calls to `martllm-prices` are not asked
about, so price with them. Keep the questions few: call `balance` only when the user asks for it or a
call says the credit ran out, and never just to check before making something.

When a call answers that the user did not approve it, stop and tell the user, in one or two lines, that
making it needs their yes. A one-line command (`hermes -z ...` or `hermes chat -q ...`) and scheduled jobs
cannot ask, so they refuse every `martllm` call nobody approved before: the user runs the request in a
chat (`hermes`) and answers the question there, or picks **Always** for that tool once in a chat so later
runs can use it. Never work around the question: do not read Hermes's sign-in files, do not call MartLLM
yourself with curl, Python or any other way, and do not change Hermes settings or the plugin.

## Do not

- Do not change the model or provider Hermes itself runs on unless the user asks for that in so many
  words. Running Hermes on MartLLM chat models is a separate choice (https://martllm.com/docs/hermes).
- Do not ask for, print or store an API key: the user signs in through `hermes mcp login martllm`.
- Do not start a paid request the user did not ask for.
- Do not get around Hermes's approval question (see "Approvals in Hermes").
- Speak plainly: say "about 2 cents" or "$0.45", not field names like `cost_usd` or `max_cost`.

Full guide: https://martllm.com/docs/hermes. Every tool: https://martllm.com/docs/mcp.
