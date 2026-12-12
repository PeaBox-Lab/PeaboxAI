# Known Issues v7.17.0
- Source-quality scoring is heuristic and English/domain oriented: authority points favour .gov/.edu/.ac. and Wikipedia; expert blogs or primary papers on other domains score on relevance/completeness/recency only. Tiers are guidance, not truth judgements.
- Evidence gaps are term-based (`research_intelligence.evidence_gaps`): a gap term means "word from the question not seen in collected sources", which can overstate gaps for paraphrased evidence.
- Follow-up runs executed from the Follow-ups tab reuse the last research run's settings; with the Manual/Knowledge source this reuses the previously pasted text, which may not cover the follow-up question.
- Pre-v7.17 research runs have `project_id NULL` and are not retroactively attached to projects; there is no UI yet to assign old runs to a project.
- Claim support detection is citation-number based ([1], [2]…): a claim citing a source counts as supported even if the source does not fully substantiate it.
- Project promotion creates a new Knowledge document each time it is clicked (no de-duplication); promoting twice creates two documents.
- Carried over from v7.16: cloud capability/context inference is heuristic; exact token counts cover tiktoken-known models and Ollama only.
