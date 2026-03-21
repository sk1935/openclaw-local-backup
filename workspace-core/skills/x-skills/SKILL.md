---
name: x-skills
description: Orchestrate end-to-end X content workflow by routing to sub-skills (x-collect, x-filter, x-create, x-publish). Use when user wants to run a full X pipeline from idea/data collection to drafting and publishing.
---

# X Skills Router

## Sub-skills

- `x-collect`: collect source material / signals
- `x-filter`: rank and filter candidates
- `x-create`: generate draft content
- `x-publish`: prepare/finalize publishing output

## Routing rule

- If user asks for a complete workflow, run in order:
  1. collect
  2. filter
  3. create
  4. publish
- If user asks for a single step, only run that step.

## Output requirement

Always return:
1. Current stage result
2. What was filtered out (brief)
3. Next stage suggestion

## Failure handling

- If upstream stage missing inputs, stop and request minimal required fields.
- Never fabricate source data.
