---
name: et-source-domain-development
description: Develop and qualify ET-Source interfaces and domain functionality.
---

# Domain development

Projection of detector-independent astrophysical sources into Einstein Telescope observations.

Read SPECIFICATIONS.md and ARCHITECTURE.md. Identify the interface and fixture affected by the task, implement the smallest complete change, test valid inputs and invalid boundaries, then document numerical or resource evidence when relevant. Run the repository checks in AGENTS.md.

## Domain workflow

Own ET source-observation adapters and injections; source physics belongs to GW-Sources, geometry/noise to ET-Instrument, background cosmology to ET-Cosmology.

Use the implementation checkpoint in TODO.md and its acceptance evidence in DEV_PLAN.md. Establish a minimal independent fixture, then implement the selected capability. For computational changes, measure precision, memory and runtime on representative inputs. Keep documentation and test status synchronized.
