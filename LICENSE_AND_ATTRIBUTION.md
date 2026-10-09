# License and Attribution

Original code and wording in this distribution are licensed under the Apache License 2.0; see `LICENSE`. That license does not relicense the cited article, Supplement or any downstream source excerpts.

The underlying research source for the D1–D29 map is Price et al. (2021), DOI [10.1187/cbe.20-12-0276](https://doi.org/10.1187/cbe.20-12-0276), available under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). The paper and Supplement are not redistributed.

Field boundary in `references/decision-registry.json`:

- provenance facts: decision ID, category, source locator and DOI;
- attributed source-grounded field: `source_definition_summary`, newly worded as a short factual/idea summary rather than copied or translated source text;
- original `[DESIGN]` fields: public label, research translation, contexts, routing signals, state requirements, behavior and failure descriptions, confusable decisions, method mapping, evidence and action guidance, revisit/abstain rules, AI/ML example and counterexample.

Source ZIPs, complete taxonomy translations, hidden evaluation material and private dogfood records are not redistributed. Adding source quotations, translations, figures or tables creates a separate licensing obligation and is not covered by this project's Apache license.

The Preview refreshes current or uncertain claims at use time and can reuse applicable inspected evidence for an unchanged decision. The curated method library contains brief attributed idea summaries and separately marked original applications; sources and access boundaries are documented in `THIRD_PARTY_NOTICES.md`. Links and short source-grounded summaries written into a user's project ledger remain attributable to their respective sources; they are not incorporated into this distribution or relicensed under Apache-2.0.

D30–D34 are Non-Decision Themes and are excluded from routing. Private evaluation outputs remain outside this package. Public synthetic fixtures under `evals/` are newly authored test inputs, not measured results or human-expert labels.

The six reused project-method adaptations retain pinned provenance and the original MIT notices in [reused-experience-licenses.md](references/reused-experience-licenses.md). Their original applications and limitations are separate from upstream principles. No entire third-party Skill body or executable is included.
