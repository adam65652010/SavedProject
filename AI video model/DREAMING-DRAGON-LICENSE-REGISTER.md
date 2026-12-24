# Dreaming Dragon license register

Reviewed 2026-12-22. This records the license files, headers and model tags that were checked. It is not legal advice and does not certify every asset or dependency.

## Archived code

| Component | License | Copyright notice | Redistribution here |
|---|---|---|---|
| Open-Generative-AI | MIT | Open Generative AI Contributors, 2026 | Permitted with notice |
| Open-AI-Design-Agent | MIT | Anil Chandra Naidu Matcha, 2023 | Permitted with notice |
| Vibe-Workflow | MIT | Vibe Workflow Contributors, 2024 | Permitted with notice |
| kandinsky-5 | MIT | Kandinsky Lab, 2025 | Permitted with notice |
| kandinsky-6 | MIT | Kandinsky Lab, 2026 | Permitted with notice |
| kandinsky-6 BigVGAN copy | MIT | NVIDIA Corporation, 2024 | Permitted; `incl_licenses/` kept (MIT, Apache-2.0, BSD-3-Clause) |
| kandinsky-video-sr | MIT, with Apache-2.0 parts | kandinskylab, 2026 | Permitted; `LICENSE` and `LICENSE-APACHE` kept |
| animate | MIT | cth9191, 2026 | Permitted with notice |
| cartoon-shorts-kit | MIT | the cartoon-shorts-kit authors, 2026; also `LICENSE-mr-omi` (MIT, Mr omi, 2026) | Permitted; both license files kept |
| claude-animated-shorts | MIT | Mr omi, 2026 | Permitted with notice |
| claude-stickman-shorts | MIT | Syed Bahjat, 2026 | Permitted with notice |
| explainer-3d | MIT | Josh Pocock, 2026 | Permitted with notice |
| explainer-video | MIT | Crazy Mei (@CrazyKaomei), 2026 | Permitted with notice |
| shortcast | MIT | tooncast contributors, 2026 | Permitted with notice |
| story-animator | MIT | Deenu Khan, 2026 | Permitted with notice |

All license and notice files in the retained folders are unchanged.

Added 2026-12-23: animate, cartoon-shorts-kit, claude-animated-shorts, claude-stickman-shorts, explainer-3d, explainer-video, shortcast and story-animator were copied as plain files (no git history) for personal reference. Only the root `LICENSE` file of each was read. Bundled media, music, fonts and example videos inside them were **not** audited and may carry their own terms.

## Held back

| Item | Reason |
|---|---|
| `edm2_utils.py` (two copies in kandinsky-6) | Header says CC BY-NC-SA 4.0 (NVIDIA). Left out of this public archive. Kandinsky 6's audio autoencoder imports it, so that part will not run from this copy |
| Open-Poe-AI submodule | No license file. Its README says "MIT" but gives no license text or copyright notice |
| `t4hw16ch256.pt`, `t4hw16ch512.pt` | Tensor files; left out under the no-weights rule |
| Large demo media and `paper.pdf` | Not source code |

The bundled `mmaudio/` code carries no license file of its own. The upstream MMAudio project states its code is MIT.

## Model weights (none downloaded)

Licenses below are the tags or statements published by each provider. Check them again before any download or release.

| Model | License | Commercial use |
|---|---|---|
| Kandinsky 6 Lite / Pro distill, VSR 2.0 GGUF, Kandinsky 5 T2V Lite (tags checked) | MIT | Allowed |
| Qwen2.5-VL-7B-Instruct, Qwen3.5-9B | Apache-2.0 | Allowed |
| nvidia/bigvgan_v2_44khz_128band_512x | MIT | Allowed |
| **black-forest-labs/FLUX.1-dev** (Kandinsky 5 code loads it) | FLUX.1 [dev] Non-Commercial License | **Restricted** |
| **hkchengrex/MMAudio checkpoints** (Kandinsky 6 audio VAE `v1-44.pth`) | CC BY-NC 4.0 | **Non-commercial only** |

Not checked: the remaining Kandinsky variants, CLIP and HunyuanVideo.

## Before any commercial use

1. Resolve the MMAudio audio VAE: replace it, generate silent video, or get permission.
2. Resolve the FLUX.1-dev dependency in Kandinsky 5.
3. Cloud models reached through MuAPI have their own provider terms.
4. Open-Generative-AI advertises no content filtering. Any product built from it needs its own safety and likeness-consent rules.

## Added 2026-12-23: audio cleanup tools

| Component | License | Copyright notice | Redistribution here |
|---|---|---|---|
| CrispVoice | MIT | CrispVoice contributors, 2026 | Permitted with notice |
| cleanroom | MIT | Cleanroom contributors, 2026 | Permitted with notice |
| DeepFilterNet | MIT or Apache-2.0, at your option | see `LICENSE-MIT` | Permitted; license files kept |

Only the license files were reviewed (plus cleanroom's `docs/licenses.md`, which lists third-party components and models with some checks still open). Embedded demo audio in `CrispVoice/site/index.html` was not audited.

## Added 2026-12-23: video generation tools and skills

| Component | License | Copyright notice | Redistribution here |
|---|---|---|---|
| freefield | MIT | Sammir Femat (neuregex), 2026 | Permitted with notice |
| open-higgsfield-skills | MIT, bundling MIT, Apache-2.0 and 0BSD files | Kyle Durepos (mojomast), 2026, and others | Permitted; `licenses/`, `NOTICE` and `THIRD_PARTY_LICENSES.md` kept |
| BeatDesign | Apache-2.0, with MPL-2.0 (mediabunny) and MIT (openreel) parts | see `LICENSE` and `third_party/` | Permitted; license files kept |

Model weights these tools download have their own terms, some non-commercial or restricted (for example LTX-2). Example media was not audited. Company logos remain their owners' marks.
