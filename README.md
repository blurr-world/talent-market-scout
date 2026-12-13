
# Talent Market Scout Agent

An AI-powered talent market research agent built using
Python, LangGraph, LangChain, Google Gemini and Adzuna.

The agent converts a hiring request into an evidence-backed
market brief containing job demand, salary information,
required skills, hiring recommendations and market outlook.

## Live Demo

[Open Talent Market Scout Agent](https://talent-market-scout-ee.streamlit.app/)

## Features

- Structured hiring request extraction
- Human-in-the-loop clarification
- LangGraph state management and conditional routing
- Model-driven Adzuna API tool calling
- Job posting deduplication
- Search expansion with a maximum of two retries
- Batched job posting analysis
- Salary statistics and skill frequency analysis
- Confidence-tagged insights
- JSON and Markdown report generation
- Supporting evidence export
- CLI and Streamlit interfaces
- Automated tests

## Technology Stack

- Python
- LangGraph
- LangChain
- Google Gemini
- Adzuna API
- Pydantic
- Streamlit
- Pytest

## Architecture

```mermaid
flowchart TD
    A([START]) --> B[Intake]
    B --> C{Request clear?}
    C -->|No| D[Human clarification]
    D --> B
    C -->|Unresolved| X[No-data report]
    C -->|Yes| E[Search plan]
    E --> F[Fetch postings]
    F --> G[Analyse postings]
    G --> H{Enough relevant postings?}
    H -->|No and retries available| I[Broaden search]
    I --> F
    H -->|Yes or retries exhausted| J[Generate brief]
    J --> K([END])
    X --> K
```

## Project Structure

```text
talent-market-scout/
├── app.py
├── scout/
│   ├── __init__.py
│   ├── models.py
│   ├── jobs.py
│   ├── metrics.py
│   ├── graph.py
│   ├── output.py
│   └── cli.py
├── tests/
│   ├── test_metrics.py
│   └── test_graph.py
├── samples/
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── WRITEUP.md
```

## Installation

Clone the repository and create a virtual environment.

```bash
python -m venv .venv
```

Activate the virtual environment.

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file using `.env.example` as a template.

```env
GOOGLE_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
ADZUNA_APP_ID=
ADZUNA_APP_KEY=
```

Get API credentials from:

- Google AI Studio: https://aistudio.google.com/apikey
- Adzuna: https://developer.adzuna.com/

Never commit the `.env` file.

## Running the Application

### Streamlit

```bash
streamlit run app.py
```

### Command Line

```bash
python -m scout.cli "Data Analyst, Bangalore, India"
```

For an ambiguous hiring request:

```bash
python -m scout.cli "Engineer, Texas"
```

## Human-in-the-Loop

When the hiring request is ambiguous, the graph pauses
using LangGraph's interrupt function.

InMemorySaver preserves the checkpoint. The execution
resumes with Command(resume=answer) and the same thread ID.

## Data Processing

Gemini determines job relevance and extracts requested skills.

Python performs:

- Job ID deduplication
- Skill normalization
- Employer frequency counts
- Salary midpoint calculations
- Median and quartile calculations
- Confidence classification

Postings are analysed in batches of 25 to manage
context window usage.

## Confidence Levels

- High: 50 or more observations
- Medium: 15 to 49 observations
- Low: fewer than 15 observations

These thresholds are heuristic and do not represent
statistical confidence intervals.

## Generated Output

Each run exports:

- brief.json: Structured market report
- brief.md: Human-readable market report
- evidence.json: Supporting posting data and search history

## Testing

```bash
python -m pytest -v
```

The tests use synthetic job data and fake model responses
to verify the workflow without consuming API quota.

## Limitations

- Adzuna postings represent a retrieved sample, not the
  complete labour market.
- Provider salary fields are assumed annualized and
  require validation against live API responses.
- Predicted and invalid salary ranges are excluded.
- Job descriptions may be incomplete or truncated.
- Provider IDs do not identify every cross-posted duplicate.
- Model extraction can occasionally misclassify results.
- Hiring outlook is provisional because candidate supply
  and time-to-fill data are unavailable.
- Checkpoints are stored in memory and are lost when
  the application restarts.

## Future Improvements

- Persistent checkpoint storage
- Explicit salary period normalization
- Improved duplicate detection
- Parallel batch processing
- Candidate supply and demand analysis
- More detailed evaluation of model accuracy
