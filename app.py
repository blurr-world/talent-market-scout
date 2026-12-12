import os
import uuid
import json

import streamlit as st

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import Command

from scout.graph import build_graph
from scout.output import markdown, evidence

load_dotenv()

st.set_page_config(page_title="Talent Market Scout", layout="centered")

st.title("Talent Market Scout")

st.caption("Evidence-backed hiring research using Gemini and Adzuna")


# Check credentials.
if not all(os.getenv(k) for k in ("GOOGLE_API_KEY", "ADZUNA_APP_ID", "ADZUNA_APP_KEY")):
    st.warning("Configure the API credentials in .env " "and restart the application.")

    st.stop()


# Initialize the agent.
if "graph" not in st.session_state:

    model = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        temperature=0,
        timeout=45,
        max_retries=1,
        vertexai=False,
    )

    st.session_state.graph = build_graph(model)


# Start a new research session.
if st.button("New Research"):

    st.session_state.pop("result", None)
    st.session_state.pop("config", None)

    st.rerun()


# Execute or resume the graph.
def run(value):

    try:
        with st.spinner("Researching and analysing job postings..."):
            st.session_state.result = st.session_state.graph.invoke(
                value, st.session_state.config
            )

        return True

    except Exception:
        st.error(
            "Research could not finish. " "Check your API configuration and try again."
        )

        return False


# Accept a new hiring request.
if "result" not in st.session_state:

    with st.form("request"):

        request = st.text_area(
            "Hiring request", placeholder="Data Analyst, Bangalore, India"
        )

        submitted = st.form_submit_button("Research Market")

        if submitted:

            if not request.strip():
                st.warning("Please enter a hiring request.")

            else:
                st.session_state.config = {
                    "configurable": {"thread_id": str(uuid.uuid4())}
                }

                if run({"request": request.strip()}):
                    st.rerun()


else:

    result = st.session_state.result

    # Handle human-in-the-loop clarification.
    if result.get("__interrupt__"):

        st.subheader("Additional Information Required")

        questions = result["__interrupt__"][0].value["questions"]

        round_number = result.get("clarifications", 0)

        with st.form(f"clarify_{round_number}"):

            answers = [
                st.text_input(question, key=f"q_{round_number}_{i}")
                for i, question in enumerate(questions)
            ]

            submitted = st.form_submit_button("Continue")

            if submitted:

                if not all(a.strip() for a in answers):
                    st.warning("Please answer all the questions.")

                else:
                    response = "; ".join(
                        f"{q}: {a}" for q, a in zip(questions, answers)
                    )

                    if run(Command(resume=response)):
                        st.rerun()

    # Display the completed market report.
    elif "brief" in result:

        brief = result["brief"]
        metrics = result.get("metrics", {})

        if metrics:

            col1, col2, col3 = st.columns(3)

            col1.metric("Postings Retrieved", metrics["fetched"])

            col2.metric("Relevant Postings", metrics["relevant"])

            coverage = metrics["salary_coverage"]

            col3.metric(
                "Salary Coverage", f"{coverage}%" if coverage is not None else "N/A"
            )

            if metrics["skills"]:
                st.subheader("Top Requested Skills")

                st.bar_chart({skill: count for skill, count in metrics["skills"]})

        st.markdown(markdown(brief))

        st.subheader("Download Report")

        st.download_button(
            "Download Markdown",
            markdown(brief),
            file_name="brief.md",
            mime="text/markdown",
        )

        st.download_button(
            "Download JSON",
            json.dumps(brief, indent=2),
            file_name="brief.json",
            mime="application/json",
        )

        st.download_button(
            "Download Evidence",
            json.dumps(evidence(result), indent=2),
            file_name="evidence.json",
            mime="application/json",
        )

        st.caption(
            "Data source: Adzuna. "
            "Retrieved postings do not represent "
            "the entire job market."
        )
