# Dreaming Dragon research inventory

Archived 2026-12-22. Research preservation only: nothing here was installed, run or connected to an API, and no model weights were downloaded from model repositories.

## Source checkpoints

| Folder | Upstream | Commit | Upstream date |
|---|---|---|---|
| Open-Generative-AI | https://github.com/Anil-matcha/Open-Generative-AI | `967d412d74f8fff9f49208eb6deb5fb755133543` | 2026-12-22 |
| kandinsky-5 | https://github.com/kandinskylab/kandinsky-5 | `3a74261b957df0446c1969c5cedf8bbb07969ac2` | 2026-01-19 |
| kandinsky-6 | https://github.com/kandinskylab/kandinsky-6 | `0008278db972c98bd36bb36acaa303e1fe146e9d` | 2026-12-22 |
| kandinsky-video-sr | https://github.com/kandinskylab/kandinsky-video-sr | `45594943c2929538392ca3bf6272621b6dc7740c` | 2026-12-04 |

Open-Generative-AI submodules (copied as plain folders, not as submodule links):

| Path | Commit | Copied |
|---|---|---|
| packages/Open-AI-Design-Agent | `ebc0ce7650baad0d13797ccd471c883e78be3161` | yes |
| packages/Vibe-Workflow | `c65ce897e82bf73659c2725528c8492cd609d831` | yes |
| packages/Open-Poe-AI | `3e21ebc92d93bd699ffc6000bbcf980eaa8830cb` | no, no license file |

Every omitted path, its upstream object ID and the reason are in [omissions.json](omissions.json). Retained files keep their upstream Git object IDs and modes. These are snapshots without upstream history.

## Architecture and dependencies

### Open-Generative-AI
- Next.js 15 / React 19 web app plus an Electron 33 desktop shell (Node, npm workspaces).
- Studio UI in `packages/studio`. Cloud generation goes through the MuAPI service and needs the user's own key.
- Desktop local inference in `electron/lib`: a bundled stable-diffusion.cpp engine for images, and a bridge to a separately installed Wan2GP for video.
- The app's `package.json` depends on `packages/Open-Poe-AI`, which is not archived here, so this copy will not build as is.

### kandinsky-5
- Python diffusion pipelines for text-to-video, image-to-video, text-to-image and image editing, with ComfyUI nodes and LoRA support.
- PyTorch 2.8, transformers, diffusers, accelerate, bitsandbytes, peft (see `requirements.txt`).

### kandinsky-6
- Joint video and audio generation (Lite and Pro), driven from text, images, audio or video. CLI `kandy` plus ComfyUI nodes.
- Python 3.13 or 3.14, PyTorch 2.14.1 with CUDA 13.0, diffusers, transformers 5.14.1+, and `kandinsky-6-sr`.

### kandinsky-video-sr
- Tiled latent upscaler, diffusion transformer and KVAE video autoencoder. CLI `kandy-sr`, Python package and ComfyUI nodes.
- Python 3.12 to 3.14, PyTorch 2.10+, diffusers, gguf. FlashAttention is optional.

## Reusable components

| Need | Where to look |
|---|---|
| Video with audio | kandinsky-6 `kandinsky/`, `comfyui/`, `docs/generation_modes.md` |
| Upscaling | kandinsky-video-sr `src/kandinsky_sr/`, `comfyui/` |
| Character or camera LoRAs | kandinsky-5 `test_lora.py`, `configs/` |
| Studio screens (image, video, lip sync, cinema) | Open-Generative-AI `packages/studio/src/components/` |
| Local engine management | Open-Generative-AI `electron/lib/` |
| Node-based workflows | Open-Generative-AI `packages/Vibe-Workflow/` |

These are candidates from reading file names and documentation. None has been tested.

## RTX 5080 compatibility

The target card reports 16,303 MiB (about 15.9 GiB).

| Component | What upstream says | Reading for this card |
|---|---|---|
| Kandinsky 6 Lite | Benchmarks on a 16 GB RTX 5060 Ti with Qwen in NF4: Lite stays resident; distilled SD clip 173.7 s, Full HD 608.4 s | Likely to work; untested |
| Kandinsky 6 Pro | Same card, block offload: distilled SD 717.6 s | Likely to work, slowly; untested |
| Video SR 2.0 standalone | Measured on an H100: peak 25.8 GiB (bf16), 21.9 GiB (GGUF Q8_0), 16.3 GiB (GGUF with offload) | All three exceed 15.9 GiB. Do not assume standalone SR fits |
| Kandinsky 5 Lite | README reports generation on 12 GB cards with NF4 text encoder | Likely to work; untested |

- Kandinsky 6 setup scripts are shell scripts with Linux-oriented extras. Native Windows support was not confirmed; plan to evaluate ComfyUI or WSL.
- The current system Python is 3.12, below Kandinsky 6's 3.13 minimum.
- Model downloads are large. For example, upstream lists Qwen3.5-9B for prompt expansion at about 19.3 GB.

## Required model names (not downloaded)

Official collection: https://huggingface.co/kandinskylab

**Kandinsky 6** (`kandinskylab/`): `Kandinsky-6.0-Lite-5s-Diffusers`, `Kandinsky-6.0-Lite-distill-5s-Diffusers`, `Kandinsky-6.0-Lite-pretrain-5s-Diffusers`, `Kandinsky-6.0-Pro-5s-Diffusers`, `Kandinsky-6.0-Pro-distill-5s`, `Kandinsky-6.0-Pro-distill-5s-Diffusers`, `Kandinsky-6.0-Pro-pretrain-5s-Diffusers`, `Kandinsky-6.0-Pro-5s-INT8-ConvRot`, `Kandinsky-6.0-Pro-distill-5s-INT8-ConvRot`

**Super-resolution** (`kandinskylab/`): `Kandinsky-6.0-VSR-5s-Diffusers`, `Kandinsky-6.0-VSR-distilled2steps-5s-Diffusers`, `Kandinsky-6.0-VSR-2.0-distilled2steps-Diffusers`, `Kandinsky-6.0-VSR-2.0-distilled2steps-GGUF`, `KVAE-3D-2.0-t4s16`, `KVAE-3D-2.0-t4s16-SR`

**Kandinsky 5** (`kandinskylab/`): `Kandinsky-5.0-T2V-Lite-{sft,nocfg,distilled16steps,pretrain}-{5s,10s}`, `Kandinsky-5.0-I2V-Lite-5s`, `Kandinsky-5.0-T2V-Pro-{sft,pretrain}-{5s,10s}`, `Kandinsky-5.0-I2V-Pro-sft-5s`, `Kandinsky-5.0-T2I-Lite`, `Kandinsky-5.0-I2I-Lite`

**Third-party models the code calls for:** `Qwen/Qwen2.5-VL-7B-Instruct`, `Qwen/Qwen3.5-9B`, `openai/clip-vit-large-patch14`, `hunyuanvideo-community/HunyuanVideo`, `black-forest-labs/FLUX.1-dev`, `hkchengrex/MMAudio` (`v1-44.pth`), `nvidia/bigvgan_v2_44khz_128band_512x`

## Added 2026-12-23: audio cleanup tools

| Folder | Upstream | Commit | Upstream date |
|---|---|---|---|
| CrispVoice | https://github.com/Francium-Tech/CrispVoice | `0367de4e94bb590b46f27dee2824383c51a59b73` | 2026-12-17 |
| cleanroom | https://github.com/bluejacketblackhawk/cleanroom | `95186f549f0a0c40b3e9c13ddb5bccc3e4734024` | 2026-08-01 |
| DeepFilterNet | https://github.com/Rikorose/DeepFilterNet | `7b14b895fe7fc42cab72b4a4c1e49c982bd6404b` | 2026-11-06 |

Candidates for removing hum and hiss and evening out voice levels. None has been installed or run. DeepFilterNet's `models/` folder is not copied, so this copy cannot clean audio by itself; get the models or a release binary from upstream. Omitted paths are in [omissions.json](omissions.json).

## Added 2026-12-23: video generation tools and skills

| Folder | Upstream | Commit | Upstream date |
|---|---|---|---|
| freefield | https://github.com/neuregex/freefield | `5d5545fa9cf3d77eaf7403250b759245873f2b04` | 2026-12-21 |
| open-higgsfield-skills | https://github.com/mojomast/open-higgsfield-skills | `5a1a2d492540d349a2d84d413e4b71f88aa94519` | 2026-10-30 |
| BeatDesign | https://github.com/BeatAPI/BeatDesign | `174e652451a3533c20462acb7380008428670ff6` | 2026-11-04 |

Kept for reference; none has been installed or run. Demo media over 1 MB and a few very long example paths are not copied, see [omissions.json](omissions.json).
