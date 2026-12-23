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

All license and notice files in the retained folders are unchanged.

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
