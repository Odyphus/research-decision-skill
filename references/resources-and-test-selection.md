# From a hypothesis to an accessible test

Use this when selecting experiments, characterization, computation, datasets, or external services. A longer instrument list is not a better plan.

## Work backward from the decision

1. State the competing explanations and the observable on which their predictions differ. If they predict the same measurement, another measurement of that kind does not discriminate them.
2. Check the required sample state, sensitivity/resolution, selectivity, controls, repeatability, and uncertainty. If the observable is a proxy, name that limitation. Theory or simulation can provide a prediction; agreement alone does not establish a unique mechanism.
3. Compare feasible methods against that requirement and the user's known resources. Prefer a cheap preliminary test only when its result could actually change the next action. Account for preparation, sample consumption, operator help, waiting time, and failed runs as well as instrument fees.
4. State what a positive, negative, or inconclusive result would mean. A nondetection without sufficient sensitivity cannot rule out the phenomenon.

Load the discipline pack and current method-specific guidance before recommending a particular characterization as decisive. Do not treat chemistry and materials, or theoretical and experimental evidence, as interchangeable.

## Local resource information

First read a supplied table, project file, or previous message. Use [lab-resources.example.json](../templates/lab-resources.example.json) as an optional structured template; it is not a directory of real campus resources. A short list in ordinary language is enough to start.

Record method/instrument, capability, key limitations, sample needs, access, cost and billing unit, waiting time, source, and last verification date when known. Leave unknown values null. A user report is a user report; a public listing is a listing; confirmed access requires actual project-relevant confirmation. Prices are date-sensitive and may differ for internal/external users or include extra preparation charges.

If the user names their university and wants public resource discovery, search its official shared-facility/instrument pages, verify the applicable service and pricing page, and report exact links/dates. A login wall or absent price stays unknown. Do not guess the university, use unrelated people's booking access, contact staff, or place a booking merely to fill a field.

The catalog stays outside `.research-decision/`; reference it from existing evidence and constraints. The bundled validator accepts incomplete entries but catches malformed or falsely complete provenance. It checks structure, not whether an instrument is scientifically suitable or actually available:

```text
python scripts/resource_catalog.py path/to/lab-resources.json
```

## What to show

For a simple case, explain the chosen test in a paragraph. For a real tradeoff, use a short table with: test; distinction it can make; limitation; known cost/time. Unknown values remain visible where they matter. Show only live alternatives. Do not make the user populate every field before receiving a provisional plan.
