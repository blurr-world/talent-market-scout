import argparse
import os
import uuid

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import Command

from scout.graph import build_graph
from scout.output import save, markdown


def main():

    load_dotenv()

    parser = argparse.ArgumentParser(description="Talent Market Scout Agent")

    parser.add_argument("request", help="Hiring request")

    parser.add_argument(
        "--output", default="runs/latest", help="Directory for generated reports"
    )

    args = parser.parse_args()

    if not all(
        os.getenv(k) for k in ("GOOGLE_API_KEY", "ADZUNA_APP_ID", "ADZUNA_APP_KEY")
    ):
        parser.error("Set GOOGLE_API_KEY, ADZUNA_APP_ID " "and ADZUNA_APP_KEY in .env")

    model = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        temperature=0,
        timeout=45,
        max_retries=1,
        vertexai=False,
    )

    graph = build_graph(model)

    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    result = graph.invoke({"request": args.request}, config)

    while result.get("__interrupt__"):

        print("\nClarification required:\n")

        for question in result["__interrupt__"][0].value["questions"]:
            print(question)

        answer = input("\nYour answers: ")

        result = graph.invoke(Command(resume=answer), config)

    print(markdown(result["brief"]))

    save(result, args.output)

    print(f"\nReports saved to: {args.output}")


if __name__ == "__main__":
    main()
