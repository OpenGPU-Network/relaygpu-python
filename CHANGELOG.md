# Changelog

`relaygpu-client` versions track the TypeScript client [`@relaygpu/client`](https://www.npmjs.com/package/@relaygpu/client)
minor for minor: 0.1.x here is the port of 0.1.x there. The API may change before 1.0.

## 0.1.7 (2026-12-20)

- **Generated types** follow the prod public spec of 2026-12-19. New image models: `openai/gpt-image-2.6-flare`,
  `openai/gpt-image-2.6-sunburst`, `ByteDance/doubao-seedream-5-5-261028`, `google/gemini-nano-banana-3` and
  `x-ai/grok-imagine-image-2.0` (new route `/v2/image/grok-imagine/generate`). New video routes: `KlingTeam/v4-flash`
  and `KlingTeam/v4-flash-V2V`, `ByteDance/doubao-seedance-2-5-flash-261115` and its `-V2V`, `Vidu/lip-sync`,
  `meta/muse-video-2` and `x-ai/grok-imagine-video-1.5`. All of them are in `KnownImageModel` / `KnownVideoModel`, so
  `image.generate` and `video.generate` take them by name; `run()` took them already.
- **New request fields and values:** Seedance 2.5 takes `reference_video_urls`, `reference_audio_urls` and
  `omni_reference_task_type`, and `reference_video_url` is optional on its V2V route (send it or
  `reference_video_urls`); `resolution` `"4k"` on Seedance 2.0 and 2.5 and `"1080p"` on 2.5; `duration` up to 30 on
  the four Seedance 2.5 routes; `quality_mode` `"4k"` on Kling v3; `resolution` `"480P"` on HappyHorse 1.1; GPT
  Image 2 takes `webp` and `gif` output, `background`, `moderation`, `complexity`, `markup`, `frame_count`,
  `frame_duration_ms` and `safety_identifier`; Seedream gains `background` and `safety_identifier`, the Gemini route
  `background`, `mime_type`, `person_generation`, `prominent_people`, `task` and `thinking_level`; `prompt` is
  optional on the Gemini route (the Nano Banana 3 upscale task). The filter-off Seedance 2.0 routes and HappyHorse
  1.1 I2V have their own request shapes now, each the old one or wider.
- **`estimate_cost` prices input images.** Pricing rows may carry `per_input_image` (Seedream 5.5, Grok Imagine Image
  2.0 and Video 1.5): pass `input_images` in the usage and the estimate adds that rate once per request, when the call
  produced output, as the server bills it. `resolution_tier` takes a composite key such as `2K|medium`.
- Five chat models joined the model map; `moonshotai/kimi-k2.6` and `zai-org/glm-5.1` left it. No breaking change.

## 0.1.6 (2026-12-14)

- **Provider failures raise `ProviderError` again.** Since 2026-12-08 the API answers HTTP 500 (it was 502) for
  provider failures, with `error.code` `UPSTREAM_ERROR`, `PROVIDER_UNAVAILABLE`, `PROVIDER_SCHEMA_MISMATCH` or
  `IMAGE_NO_OUTPUT`. 0.1.5 raised `RelayInternalError` for them; 0.1.6 raises `UpstreamError`,
  `ProviderUnavailableError`, `ProviderSchemaMismatchError` and `ImageNoOutputError`, each a `ProviderError`.
  A 500 with any other code, or none, is still a `RelayInternalError`, and a 502 is still a `ProviderError`.
  Branch on `e.code` or catch `ProviderError`. Retries are unchanged: they follow the status (5xx), so these
  failures are retried as they were at 502.
- **Status table:** the four provider codes are documented at HTTP 500 (`scripts/error_statuses.json` and the
  class docstrings); their classes keep `ProviderError` as base.
- **Generated types** follow the prod public spec of 2026-12-14: `PrefsPatch` and `PrefsView` (Smith prefs) gain
  `suggest_drafts`. No breaking change.

## 0.1.5 (2026-12-03)

- **Generated types** follow the prod public spec of 2026-12-03: `prompt_cache_retention` (`"in_memory" | "24h"`)
  on `OpenAIChatRequest` and `OpenAIResponsesRequest` (how long the provider keeps the prompt cache; each model takes
  one of the two), beside `prompt_cache_options`, which the server refuses with 422. No breaking change.

## 0.1.4 (2026-11-30)

- **Connected apps and "log out everywhere"** (dashboard login, `jwt=`, only): `account.connected_apps()`
  (`GET /v2/customer/oauth/grants`), `account.disconnect_app(grant_id)` (`DELETE …/oauth/grants/{grant_id}`),
  `account.set_connected_apps_spend_cap(limit_usd)` (`PATCH …/oauth/spend-cap`, `None` removes the cap) and
  `account.revoke_sessions()` (`POST /v2/customer/sessions/revoke`: ends every dashboard login of the account,
  the client's own included; API keys, the superkey and connected apps keep working). Never retried.
- **`error_detail`** on every error: the body's `error.detail` (the structured detail), beside `detail` (the legacy
  one, unchanged). `KEY_LIMIT_REACHED` carries `{"current_keys", "max_keys"}`, `UPSTREAM_ERROR` `{"upstream_code"}`.
- **`webhooks.deliveries.list(start_time=..., end_time=...)`**: a creation window in Unix seconds.
- **`endpoint`** for a model with more than one endpoint: `models.get(name, endpoint=...)` sends `?endpoint=` and
  caches per endpoint; `run(model, input, endpoint=...)` submits to that endpoint's route through the same submit
  path (retired refusal, `model_in_body`, uploads, idempotency key, async handling). `endpoint="responses"` returns the
  Responses object as the server sends it, typed `OpenAIResponsesResponse`; `output_text(response)` joins its text
  (the TS `outputText`). An endpoint the model does not list is the server's refusal, raised as its typed error.
  `ModelEndpointName` (`"chat_completions" | "responses"`) in `relaygpu.types`. Without `endpoint` nothing changes.
- **Generated types** follow the prod public spec of 2026-11-29: `KlingTeam/v4` and `KlingTeam/v4-V2V`, seven
  new chat models, the Smith library shapes, the connected-apps shapes (`ConnectedApps`, `SpendCap`, `SpendCapUpdate`), `SubscriptionPlanView`
  (`GET /v2/customer/subscription/plans`, typed only, like the other subscription routes), the large storage rung in
  `MediaStoragePricing` (`large`, `large_threshold_bytes`), per-key rate limits documented as at least 1, new
  chat and Responses request fields; `IndexTeam/IndexTTS-2`, `decart/lucy-2.5` and `zai-org/glm-5.2` left the
  model map (retired).
- **README**: examples on `black-forest-labs/FLUX-2-pro` (`Qwen/qwen-image` is retired), the image is saved with
  the extension of its link, the Kling estimate passes `sound: False`, only image, video and audio uploads are
  accepted (`415 FILE_TYPE_UNSUPPORTED`), lifetimes are "1 hour by default", the free `relay1h` upload needs an
  account that has topped up or holds an active promo.

## 0.1.3 (2026-11-09)

- **Generated types** follow the prod public spec of 2026-11-08 (Relay Roll 47): the OpenAI Responses route
  (`POST /v2/openai/v1/responses`; a base-URL swap on the OpenAI SDK, stateless), the ClarityAI upscalers
  (`/v2/image/clarity/upscale`), MiniMax H3 V2V, `moonshotai/kimi-k3.1-pro`, `GET /v2/customer/keys/{key}`,
  `result_field` on the model detail, `cancel_requested` on workflow runs, numeric pricing cells, the Smith and
  subscription routes with their fourteen error codes as typed errors. `openai/whisper-1` left the public model map
  (retired 2026-11-02; use `relay/stt-1`).

## 0.1.2 (2026-10-24)

- **Catalog reads are account-aware.** `models.list`, `models.get`, `pricing.get` and `tiers.list` now send the
  client's credential (`api_key` or `jwt`), so with one they return your account's view: the models your tier and
  grants can run, beyond the public list. A client without a credential sends none and reads the public catalog,
  unchanged. A key Relay refuses raises `AuthenticationError` on these reads, a key below the credit floor
  `InsufficientCreditsError`. The `models.get` cache stays per client. `health`, task polls and workflow run polls
  stay credential-free.
- **Generated types** follow the prod public spec of 2026-10-24: the Anthropic-compatible route is live again with no
  public model list; the `doubao-seedance-2-0-filter-off` pair left the public model map.

## 0.1.1 (2026-10-22)

- **Generated types** follow the prod public spec of 2026-10-22: Claude is served through RelayConductor
  (`relay/conductor` on the OpenAI-compatible route), so the Anthropic-compatible route lists no models;
  `relay/music-1`, `relay/tts-1`, `relay/tts-1-turbo`, `relay/stt-1`, `MiniMax/MiniMax-H3`, `relay/conductor`,
  `KlingTeam/v3-Omni` and `google/gemini-nano-banana-2.1` are in the model map; the Qwen image pair and
  `google/gemini-3.5-flash` are gone.
- **Error statuses** for the OAuth, routing and `SERVICE_UNAVAILABLE` codes, so they map to their typed errors
  instead of the status class.

## 0.1.0 (unreleased)

First release: a port of `@relaygpu/client` 0.1.0.

- **Clients**: `Relay` (sync, `httpx.Client`) and `AsyncRelay` (`asyncio`, `httpx.AsyncClient`) over one core;
  `Relay` is generated from `AsyncRelay` (`scripts/unasync.py`), so both expose the same namespaces, methods and
  types. `api_key` (`X-API-Key`) or `jwt` (Bearer); the key is passed explicitly, never read from the environment,
  and never appears in `repr()` or an error. Context managers, `timeout` in seconds (default 600 per attempt),
  `retry` policy (`max_retries` 2, `max_rate_limit_retries` 3, `max_retry_after` 60 s, or `False`),
  `default_headers`, bring-your-own `http_client`.
- **Any model**: `run()` resolves every model through `models.get` (`GET /v2/models/{name}`, cached 5 min): route,
  body shape, async default and schemas. Unknown → `ModelNotFoundError`, retired → `ModelRetiredError`, both before
  anything is billed. `is_accepted()` narrows the `202` envelope.
- **Families**: `image.generate` / `image.edit` (→ `ImageResult` of `RelayImage`: `url` / `b64`, `to_bytes()`,
  `save()`), `video.generate` (the `202`, or with `wait=True` the completed task), `audio.speech`,
  `audio.transcribe`.
- **Tasks**: `tasks.get`, `tasks.wait` (long-polls `?wait=30`; `on_progress` on status transitions;
  `TaskFailedError` carrying the task's `error_code`).
- **Idempotency and retries**: every async submit and workflow run carries an `Idempotency-Key` (yours or a UUID)
  and is retried safely; replays come back with `replayed: True`. Sync submits are never retried.
- **Files**: `files.upload` (bytes, path, binary file object, iterator of bytes; streamed), `copy`, `get`, `list`,
  `list_all`, `delete`; implicit upload of file values in any `*_url` / `*_urls` field (`upload={"retention": ...}`,
  default `relay1h`), `inline_images` for images ≤ 4 MB.
- **Webhooks**: `webhooks.verify` / `verify_webhook` (Standard Webhooks, ±5 min, multi-secret for the 24 h rotation
  window; a plain call on both clients), `secret`, `rotate_secret`, `deliveries.list` / `deliveries.get`; typed
  `task.*`, `workflow.*` and `instance.*` events.
- **Workflows**: `list`, `get`, `run` (optionally `wait=True`), `get_run`, `wait_run`, `cancel_run`.
- **Account and keys**: credits, credit history, usage, usage by key, usage timeseries, metrics, pricing, profile,
  model allowlist; key `list` / `list_all` / `get` / `create` / `update` / `rename` / `revoke` / `unrevoke` /
  `delete` / `topup` / `promote`.
- **Catalog**: `models.list` / `models.get`, `pricing.get`, `tiers.list`, `health()`; `estimate_cost()` from the
  public pricing rows (an estimate, never an invoice).
- **Errors**: a class per HTTP status (13) and per catalog error code, with `status`, `code`, `request_id`,
  `detail`, `retry_after`; `APIConnectionError`, `APITimeoutError`, `TaskFailedError`, `WebhookVerificationError`.
- **Types**: `TypedDict`s generated from Relay's public OpenAPI spec (`scripts/gen.py`) in `relaygpu.types`;
  `py.typed`, `mypy --strict` on the package. Python 3.10–3.13; one runtime dependency, `httpx`.
- `request()`: any route with the same errors and retry policy.
