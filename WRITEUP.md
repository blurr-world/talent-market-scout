
# Talent Market Scout — Technical Write-up

## Architecture

The system is implemented as a LangGraph StateGraph with
separate nodes for intake, clarification, search planning,
job retrieval, analysis, search expansion and report
generation.

A typed state stores the request, search plan, postings,
clarification history, retry counts, metrics and final brief.

Google Gemini handles tasks that require language
understanding, such as identifying ambiguous requests,
selecting search tools and extracting skills.

Python performs deterministic calculations, including
deduplication, salary statistics and skill frequency counts.
Pydantic models validate structured outputs.

This separation improves reliability and makes the
workflow easier to debug and explain.

## Human-in-the-Loop

The intake node determines whether the hiring request
contains enough information.

If clarification is required, the graph pauses using
LangGraph's interrupt function. InMemorySaver preserves
the current execution state.

The application collects the user's answers and resumes
execution using Command(resume=answer) and the same
thread ID.

Clarification is limited to three rounds to prevent
an infinite loop.

A second conditional edge checks whether enough relevant
postings have been collected. The agent broadens the
search up to twice before generating the brief.

## Failure Modes

The agent handles API errors, timeouts, malformed model
outputs, missing salary information, duplicate posting IDs
and insufficient job results.

Large datasets are processed in batches of 25 postings.

The system has several limitations. Adzuna may provide
incomplete or syndicated listings, and Gemini may
occasionally misclassify postings. Salary calculations
depend on provider normalization.

Confidence levels are based on sample-size heuristics.
The hiring outlook is provisional because independent
candidate-supply data is unavailable.

## Future Improvements

Future development would include persistent checkpoints,
explicit salary-period validation, semantic duplicate
detection, parallel analysis and independent candidate
supply metrics.

These improvements would make the system more reliable,
scalable and useful for real recruitment decisions.
