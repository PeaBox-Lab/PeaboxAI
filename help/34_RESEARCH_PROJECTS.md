# Research Projects (v7.17.0)
Research Projects (Apps & Tools → Knowledge & creation, or the link on the
Research page) turns one-off research runs into persistent projects.

## Creating and running a project
Create a project with a question (title optional). Inside the project, the
"Research in project" tab works like the classic Research page — pick a source
(Auto, Local Browser, Direct URLs, Manual/Knowledge, and Tavily/Brave/SearXNG
when configured), depth, source limit and synthesis provider/model. Each run
is saved with the project, and its source passages are stored separately so
evidence survives even if a run's JSON is damaged.

## Evidence map
Every run gets an evidence map: sources scored for quality (relevance,
authority, completeness, recency → a 0–100 score and high/medium/low tier),
claims extracted from the report with whether each cites a source, coverage
metrics, and evidence gaps (question terms not found in any collected source).
Open the Evidence map tab and pick any run to inspect it.

## Follow-ups
The Follow-ups tab turns the latest run's evidence gaps into targeted
follow-up queries. "Research" on a follow-up runs it immediately (with the
same source/provider settings as your last run) and saves it as a new project
run, so gaps close iteratively within the project.

## Promote & export
When the project is complete, "Promote to Knowledge" composes all runs —
questions, reports, scored sources with URLs and evidence summaries — into a
single Workspace Knowledge document that Chat can retrieve and cite. You can
also download the project as Markdown. The status selector
(active/completed/archived) tracks where a project stands; deleting a project
permanently removes its runs and passages (prefer archiving).
