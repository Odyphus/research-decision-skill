# Reuse an applicable research recipe

Use this reference when a concrete research gap matches one of the tasks below, or when handing work to an available scientific tool. It connects inspected external practices to the existing [method adapters](method-adapters.md); it does not add a mandatory stage to every turn.

The six bounded adaptations and five pinned MIT sources live in [reused-experience.json](reused-experience.json). Each has a cue, usable action, needed context, limit, example and counterexample. These are project-maintained methods, not human-expert validation or evidence for the user's mechanism. Original sources mentioned by an upstream project have not all been independently inspected. Source lineage and historical inspection dates stay visible; never convert them into a fresh search record or independent consensus.

| Current gap | Task / card | Reused practice |
| --- | --- | --- |
| Repeated observations may not be independent | `independent-units` / RX-01 | K-Dense: treatment/sampling units, nesting and pseudoreplication |
| Which contrast can change the choice? | `design-contrast` / RX-02 | K-Dense: choose design from question, units and nuisance factors |
| A reported gain must be checked | `audit-results` / RX-03 | ARIS: file, metric, value, actual execution and scope |
| What can the current result support? | `scope-claims` / RX-04 | Claude Scholar: evidence, allowed claim strength and missing check |
| A proposed step resembles earlier failed work | `reuse-failures` / RX-05 | Orchestra: preserve conditions, exclusions and open questions |
| The user asks why an existing judgment follows | `explain-reasoning` / RX-06 | Master-cai: a clear message and explicit evidence-to-claim links |

## Apply only the part that changes this decision

Read the matching card and its source record. Resolve its `needed_context` from existing conversation, project records and artifacts first. State which part of the method applies and which part is our adaptation. Cite the pinned project section for a reused workflow; inspect and cite the relevant original scientific source when making a domain claim. Keep the existing formal decision gates in [expert-decision-loop.md](expert-decision-loop.md).

An explanation can reuse RX-06 and the already inspected evidence without searching or rerunning analysis. A new result may need RX-03 and RX-04. A new experimental choice may need RX-01/RX-02. Select by the missing operation, not a broad discipline label; a thin-film measurement problem does not automatically require crystal-structure software.

## Use an external capability only when it exists

Check the host's available Skill/tool inventory and relevant local files. For a selected task, read the actual capability entry and check required inputs, dependencies and output format. Useful leads include scientific statistical/design tools, the researcher's existing simulation/optimization code, and their instrument catalog. Names in external repositories are discovery leads, not installed dependencies. Do not fetch or install entire libraries to answer an ordinary follow-up.

Pass the existing adapter's current question, relevant input artifacts, scope, independent unit, controls, resource constraints, expected observable and decision-changing conditions. Invoke only the work authorized for the current task. Ask for a missing execution-critical fact only if it changes the path; otherwise use a bounded design or interpretation.

Read the returned raw artifacts, not only the capability's prose summary. Check that inputs and comparison scope match; inspect units, denominators, relevant warnings and whether the operation actually ran. A script being present does not establish execution. Return artifacts/evidence, limitations and the implication for the same live decision through the existing adapter fields. Preserve a result that contradicts the favored hypothesis.

If the capability or data is missing, still apply the inspected recipe to frame the gap and propose the smallest useful check. Mark the execution as not run. Do not simulate a tool call, fabricate statistics, or convert a missing package into a scientific finding that a method cannot work.

## Optional local helper

The helper is standard-library Python and makes no network requests. Selection works without any upstream repository installed:

```text
python scripts/experience_reuse.py select --task independent-units
python scripts/experience_reuse.py select --task explain-reasoning
```

For analysis that actually produced files, optionally bind the current context, inputs and outputs to a receipt outside the six-file state store. Use paths relative to the project root:

```text
python scripts/experience_reuse.py bind --root /path/to/project --task audit-results --context context.json --input data.csv --output analysis.json --provider local-analysis --receipt analysis-receipt.json
python scripts/experience_reuse.py verify --root /path/to/project --receipt analysis-receipt.json
```

The context file should contain the current question, relevant constraints and comparison scope; update it when these change. Verification rechecks its bytes, the inputs, outputs and recipe catalog, and rejects a different project root or stale artifact. It does not detect an unrecorded change outside the supplied context. The provider label is caller-reported; a valid receipt proves file binding, not that code ran, a statistic is valid, or a conclusion is true. Execution evidence and scientific interpretation remain separate checks.

If no Python/files are available, carry the same source, applicability and artifact distinctions in the conversation. Do not require a receipt for a simple explanation. For durable work, link real result artifacts from the existing evidence/state records; do not create a seventh file inside `.research-decision/`.

## Maintain a small reusable layer

Keep the pinned snapshot usable without an automatic update or network dependency. Review upstream changes when an API, tool path, scientific assumption or contradictory evidence affects a current decision. Add a recipe only for a recurring uncovered bottleneck with an inspected source and a counterexample; do not expand one pack per discipline. Preserve [upstream notices](reused-experience-licenses.md). Do not treat a project's stars or a suggested source as proof of expertise, independence or effectiveness.
