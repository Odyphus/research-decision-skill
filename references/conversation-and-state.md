# Conversation continuity

Before replying, recover only what is needed for the present decision:

| Context | Use it to |
| --- | --- |
| Goal and claim | Keep the question stable; mark any intentional narrowing |
| Live explanations and predictions | Identify the observation that could change the ranking |
| Completed work and actual results | Avoid prescribing or asking about completed tests again |
| Current choice and its rationale | Explain what new evidence changes |
| Constraints and available resources | Choose a feasible next step |
| Open question and revisit condition | Continue from the last unresolved link |

Do this internally. Do not make the user refill a table each turn.

## Turn selection

An explanation request expands the missing link in the existing answer. A request to implement an already chosen analysis executes that analysis. Neither automatically creates a new scientific decision or a new search run.

A new observation updates the affected hypothesis or uncertainty. For example, if the user already reported a negative blank and then reports the same signal in a new blank, reopen the earlier interpretation and preserve both observations. Do not quietly replace the earlier result or continue the previous plan unchanged.

A resource change updates feasibility. If an instrument becomes unavailable, first look for an alternative observation that distinguishes the same hypotheses. If no accessible method does so, state that gap; cheaper but nondiscriminating measurements are not substitutes.

If the conversation changes projects, establish which project's results and resources apply before carrying facts over. If records contradict the current message, state the conflict and resolve it rather than choosing the more convenient value.

## Useful follow-up

Ask about the missing link, not the entire project. Instead of “What characterization have you done?”, use “You already have XRD and microscopy; is there a measurement that separates the two remaining explanations under the same sample conditions?” if those results were supplied. Name a concrete method only after checking its relevance.

Do not demand a new result from a test that has only been proposed. Do not repeat answered questions because the answer was not in a preferred format. If the key premise is missing, explain how the answer selects the next branch.

## Persistence and handoff

Current conversation context is enough for ordinary follow-ups. For durable project work, use the existing six schema-v3 files, not a competing memory system. Put observations in evidence records, experiment progress in tracked experiments, open gaps in questions, and changes in linked decisions. Details: [research-state.md](research-state.md).

A follow-up that only clarifies the same judgment does not append a duplicate decision cycle. A new substantive decision must satisfy the writer's decision-bound search-run and expert-judgment checks. Do not reuse their IDs across a new decision record. The same canonical source may be freshly checked and cited in a new record without counting as an independent source.

Resource catalogs remain separate user input files, referenced from evidence/constraints; do not add a seventh file to the strict state directory. Read only the relevant project scope.

With no writable files, offer a short handoff only when the user needs to move chats: goal; known results and provenance; current decision; source links and inspection dates; open gap; next step; change condition. Say it must be brought into the next chat. Do not claim persistent memory or automatic synchronization.
