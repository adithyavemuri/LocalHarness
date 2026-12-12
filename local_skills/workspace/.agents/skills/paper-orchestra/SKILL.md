---
name: paper-orchestra
description: Prepare an evidence-backed research manuscript workflow or integrate the explicitly selected Google Research PaperOrchestra engine with the user's research materials.
---

# Google Research PaperOrchestra integration

Integration workflow for [google-research/paper-orchestra](https://github.com/google-research/paper-orchestra),
reviewed at commit `4e3c0c0a9a8407653d751ca9f44e77dd7498e01b`.
This is not the Ar9av skill pack and does not bundle Google's runtime or models.
The upstream engine is Apache-2.0 licensed and uses separately configured
model/literature services. Installing this skill does not install or run it.

Start with the manuscript goal, target template, actual research materials and
existing results. Inventory claims against source files, equations, experiment
configuration, units, validation status and real citations. Flag missing evidence;
never generate measurements, references or solver-validation claims to fill gaps.

Plan outline, literature verification, section drafting, figure preparation and
revision as distinct steps. Use available research tools and authorized agents;
pass the same evidence and project guidelines to each. If working sequentially,
say so rather than claiming that the upstream multi-agent engine ran.

When actual engine execution is requested, inspect the pinned project's README,
`requirements.txt` and `paper_writing_cli.py` before setup. Use its own environment,
user-provided private service credentials, supplied LaTeX template and a new
output directory. Review what materials would leave the machine with the user
before sending private research to a newly configured service. Never print keys.
Check runtime CLI help instead of guessing current parameters. No email delivery,
publication, automatic model subscription or background service is implied.

Distinguish prepared inputs, engine execution, LaTeX compilation and human
scientific review. Verify bibliography entries and regenerate scientific figures
from retained numerical inputs. Preserve drafts and provenance. An engine's
successful exit does not establish that a paper is accurate or submission-ready.
