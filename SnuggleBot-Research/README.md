# Snuggle Bot research archives

**Source review on 2026-12-18 · Archive date 2026-12-18**

These checkpoints identify the sources selected for [SavedProject](https://github.com/adam65652010/SavedProject). Each folder uses its upstream repository name. This collection is for research independent of the SnuggleBot application.

## Redistribution

Keep the [MIT](https://opensource.org/license/mit) copyright and permission notices. For [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) code, retain the license, attribution and applicable NOTICE content and identify any changed files. Preserve all component notices even when a restricted payload is omitted. These findings cover the reviewed license files and notices. They do not certify every asset or dependency.

## Source checkpoints

### OpenMausBot

[milind-soni/OpenMausBot](https://github.com/milind-soni/OpenMausBot) · `main` · [Apache-2.0](https://github.com/milind-soni/OpenMausBot/blob/6c65cf8e8cd1128e25c117ee8938ea1401a820a1/LICENSE)

- Commit [`6c65cf8e8cd1128e25c117ee8938ea1401a820a1`](https://github.com/milind-soni/OpenMausBot/commit/6c65cf8e8cd1128e25c117ee8938ea1401a820a1)
- Original Git tree `4c50f4f8de4193f2177aedca189942e7266bf813`
- Research use — Study team chat, bot handoffs and phone pairing.
- Distribution — Exclude `enterprise/` in full. Its license prohibits redistribution. Keep NOTICE, LICENSING.md and third_party/ notices. Keep the Cursor integration source separate from the proprietary Cursor SDK and omit SDK binaries. Respect the project’s trademarks.
- Evidence — [LICENSING.md](https://github.com/milind-soni/OpenMausBot/blob/6c65cf8e8cd1128e25c117ee8938ea1401a820a1/LICENSING.md), [LICENSE](https://github.com/milind-soni/OpenMausBot/blob/6c65cf8e8cd1128e25c117ee8938ea1401a820a1/enterprise/LICENSE), [NOTICE](https://github.com/milind-soni/OpenMausBot/blob/6c65cf8e8cd1128e25c117ee8938ea1401a820a1/NOTICE)

### OpenBot

[CopilotKit/OpenBot](https://github.com/CopilotKit/OpenBot) · `main` · [MIT](https://github.com/CopilotKit/OpenBot/blob/70794a9bf598614d8642f782fe41abd84e392bf9/LICENSE)

- Commit [`70794a9bf598614d8642f782fe41abd84e392bf9`](https://github.com/CopilotKit/OpenBot/commit/70794a9bf598614d8642f782fe41abd84e392bf9)
- Original Git tree `84da5d953f67d08ae4957700947bc1434979598e`
- Research use — Compare desktop and web clients that share an agent gateway.
- Distribution — CopilotKit Intelligence is an external, separately licensed product. Omit that service and its binaries. Retain MIT application integration code and the Apache-2.0 license and notices for the Impeccable skill.
- Evidence — [README.md#license](https://github.com/CopilotKit/OpenBot/blob/70794a9bf598614d8642f782fe41abd84e392bf9/README.md#license), [NOTICE.md](https://github.com/CopilotKit/OpenBot/blob/70794a9bf598614d8642f782fe41abd84e392bf9/.claude/skills/impeccable/NOTICE.md)

### rakazo

[elie222/rakazo](https://github.com/elie222/rakazo) · `main` · [Apache-2.0](https://github.com/elie222/rakazo/blob/1cb6f43d2aa01cd0b0f388f50e3167ed6cda14a7/LICENSE)

- Commit [`1cb6f43d2aa01cd0b0f388f50e3167ed6cda14a7`](https://github.com/elie222/rakazo/commit/1cb6f43d2aa01cd0b0f388f50e3167ed6cda14a7)
- Original Git tree `705e076534a1e5ad0cc4bc41fdb9f56fa48649eb`
- Research use — Study agent imports and continuity across mobile and web clients.
- Distribution — Retain NOTICE for the agent importer and the signup data notices in packages/auth/src/signup/ (7c under BSD-3-Clause and disposable under MIT). Preserve the BSD disclaimer and non-endorsement condition.
- Evidence — [NOTICE](https://github.com/elie222/rakazo/blob/1cb6f43d2aa01cd0b0f388f50e3167ed6cda14a7/NOTICE), [7c.LICENSE](https://github.com/elie222/rakazo/blob/1cb6f43d2aa01cd0b0f388f50e3167ed6cda14a7/packages/auth/src/signup/7c.LICENSE), [disposable.LICENSE](https://github.com/elie222/rakazo/blob/1cb6f43d2aa01cd0b0f388f50e3167ed6cda14a7/packages/auth/src/signup/disposable.LICENSE)

### munder-difflin

[HarnessMD/munder-difflin](https://github.com/HarnessMD/munder-difflin) · `main` · [MIT](https://github.com/HarnessMD/munder-difflin/blob/aa9f87adfbe84c1bb33d26c7b1b268a3b35b7728/LICENSE)

- Commit [`aa9f87adfbe84c1bb33d26c7b1b268a3b35b7728`](https://github.com/HarnessMD/munder-difflin/commit/aa9f87adfbe84c1bb33d26c7b1b268a3b35b7728)
- Original Git tree `c04b102670201fd0db58686692bfd90d530bd483`
- Research use — Explore ways to display agent activity in a shared office view.
- Distribution — Exclude raw LimeZu tilesets and hold the associated maps under src/renderer/src/assets/ under the broader LICENSE-ASSETS statement. Check for duplicate art before copying. Keep license and attribution documents, including the [LimeZu credit](https://limezu.itch.io/), plus font notices. The code-drawn portraits are MIT. Missing assets may prevent rendering.
- Evidence — [LICENSE-ASSETS](https://github.com/HarnessMD/munder-difflin/blob/aa9f87adfbe84c1bb33d26c7b1b268a3b35b7728/LICENSE-ASSETS), [LIMEZUASSETS-LICENSE.txt](https://github.com/HarnessMD/munder-difflin/blob/aa9f87adfbe84c1bb33d26c7b1b268a3b35b7728/src/renderer/src/assets/tilesets/LIMEZUASSETS-LICENSE.txt), [ATTRIBUTION.md](https://github.com/HarnessMD/munder-difflin/blob/aa9f87adfbe84c1bb33d26c7b1b268a3b35b7728/src/renderer/src/assets/ATTRIBUTION.md)

### suparagent

[Anil-matcha/suparagent](https://github.com/Anil-matcha/suparagent) · `main` · [Apache-2.0](https://github.com/Anil-matcha/suparagent/blob/8e4918e2fbcd28f6863d10f2abc901c2244a10b5/LICENSE)

- Commit [`8e4918e2fbcd28f6863d10f2abc901c2244a10b5`](https://github.com/Anil-matcha/suparagent/commit/8e4918e2fbcd28f6863d10f2abc901c2244a10b5)
- Original Git tree `efc907ca691dad30033cc4c2fc8a73d00e5c3b5e`
- Research use — Compare workspace isolation and job assignments for named agents.
- Distribution — Keep the separate Apache-2.0 license for HyperFrames under desktop-image/motion/ and all copyright notices.
- Evidence — [LICENSE.hyperframes](https://github.com/Anil-matcha/suparagent/blob/8e4918e2fbcd28f6863d10f2abc901c2244a10b5/desktop-image/motion/LICENSE.hyperframes)

### openclaw

[openclaw/openclaw](https://github.com/openclaw/openclaw) · `main` · [MIT](https://github.com/openclaw/openclaw/blob/1b6780881ed5ee54bcbbea6fa322de61b101db17/LICENSE)

- Commit [`1b6780881ed5ee54bcbbea6fa322de61b101db17`](https://github.com/openclaw/openclaw/commit/1b6780881ed5ee54bcbbea6fa322de61b101db17)
- Original Git tree `f0414f505a92e8388468106ffacbeec21dc72534`
- Research use — Study channel routing and device pairing for a personal assistant.
- Distribution — Keep THIRD_PARTY_NOTICES.md and platform, plugin and artwork notices. The Llama icon has CC BY-NC 4.0 terms plus permission for provider identification, including commercial software distribution with attribution. Preserve the mark and attribution. Do not repurpose it as Snuggle Bot branding.
- Evidence — [THIRD_PARTY_NOTICES.md](https://github.com/openclaw/openclaw/blob/1b6780881ed5ee54bcbbea6fa322de61b101db17/THIRD_PARTY_NOTICES.md), [NOTICE.md](https://github.com/openclaw/openclaw/blob/1b6780881ed5ee54bcbbea6fa322de61b101db17/ui/public/provider-icons/NOTICE.md)

### hermes-agent

[NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) · `main` · [MIT](https://github.com/NousResearch/hermes-agent/blob/226399321acc0895937dc6208699d45ac31a61bd/LICENSE)

- Commit [`226399321acc0895937dc6208699d45ac31a61bd`](https://github.com/NousResearch/hermes-agent/commit/226399321acc0895937dc6208699d45ac31a61bd)
- Original Git tree `19c26970111a0c77d06934740a1b9154fbf5b353`
- Research use — Review reusable skills, memory and scheduled agent tasks.
- Distribution — Retain per-skill and plugin terms, including Apache-2.0 and NOTICE for security-guidance, the MIT notices for optional skills and the pixel-art attribution. External models and services are outside the snapshot.
- Evidence — [NOTICE](https://github.com/NousResearch/hermes-agent/blob/226399321acc0895937dc6208699d45ac31a61bd/plugins/security-guidance/NOTICE), [ATTRIBUTION.md](https://github.com/NousResearch/hermes-agent/blob/226399321acc0895937dc6208699d45ac31a61bd/optional-skills/creative/pixel-art/ATTRIBUTION.md)

## Archive inventory

Retained file modes and object IDs were checked against each source. Excluded object IDs and reasons appear in [omissions.json](omissions.json). Credential patterns may include harmless examples or fixtures. Omitted assets can affect builds.

| Project | Files | Omitted | Archived Git tree | Reasons |
|---|---:|---:|---|---|
| OpenMausBot | 12115 | 133 | 427fb893144c322fdec546a2819834b1a9973369 | email filename (7), duplicate excluded blob (6), credential pattern or LFS pointer (110), enterprise (10) |
| OpenBot | 11043 | 29 | 43791ffe6782f3cd20c756e576acad7a5acbf472 | credential pattern or LFS pointer (19), enterprise (5), email filename (5) |
| rakazo | 8817 | 88 | 6ff4af205b4aee43d49fca94635964980ef72b30 | credential pattern or LFS pointer (72), email filename (14), binary distribution (1), sensitive file type (1) |
| munder-difflin | 7547 | 9 | 5feaa17848267a6e9629b5aabf98312ab7f1f076 | credential pattern or LFS pointer (5), LimeZu (4) |
| suparagent | 1914 | 22 | e8341b5b5cd5c0b6e2c721de886c8e9b0c0d0906 | credential pattern or LFS pointer (22) |
| openclaw | 69076 | 705 | b5d0117a605eece13d887d2fdddeef52d0abf6d9 | credential pattern or LFS pointer (620), sensitive file type (15), binary distribution (1), duplicate excluded blob (26), email filename (41), brand artwork (2) |
| hermes-agent | 28358 | 3796 | 797203832a294195da7a6c29f0749e9e58faa566 | credential pattern or LFS pointer (177), sensitive file type (11), duplicate excluded blob (4), email filename (1), email directory (3603) |
