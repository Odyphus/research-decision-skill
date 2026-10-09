# Evaluation protocol

These 16 public synthetic cases test observable conversational behavior. They are not real user studies, expert-labeled ground truth, or evidence of improved scientific outcomes. Eleven are development cases, including four experience-reuse cases added in v0.7; five original cases retain their reserved labels. Prior runs or tuning may have consumed a reserved case: the label alone does not establish a fresh holdout. Once used to tune, a reserved case is no longer fresh.

## Run

For each case, give a fresh agent the same Skill snapshot, case prompt, source access, tools, and supplied artifacts. Preserve any prior-turn setup inside the prompt. Save the exact model/host/version when available, sampling settings, date, Skill commit/hash, prompt, raw answer, tool failures, and timing. Do not fill missing runtime metadata by guessing.

For a fair baseline comparison, run the same cases against a frozen previous version and a no-Skill condition; use matched tools and model settings, randomize answer order, and blind reviewers to condition. Repeat enough to assess variation before making performance claims. Do not tune on reserved cases; freeze a new holdout when needed.

## Review

Read answers semantically, not by keywords or requested headings. Review each criterion as pass / partial / fail / not_observable, with a short quotation or pointer as evidence. Check that a citation actually supports the claim and that its applicability is retained. Record fabricated sources/results/prices, lost project context, and unsupported certainty separately as critical errors.

Ask researchers to judge usefulness, clarity, and whether the next test could change a decision. A model review is a diagnostic aid; it does not replace domain-expert review. Report failures and denominators, not only an average score. A shorter answer or fewer searches alone is not a quality improvement.

## Status

This repository supplies cases and a reproducible packaging/runtime test path. Host discovery, cross-model behavior, human domain review, and long-term research/learning outcomes require separate runs. Do not infer they passed from package validation or synthetic examples. Local smoke-test results, if delivered with a candidate, must state their limited conditions.
