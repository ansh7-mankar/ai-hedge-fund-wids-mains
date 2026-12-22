"""Week 1: a finance agent that uses tools and returns structured output."""

import os
import sys

from dotenv import load_dotenv
from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from pydantic import BaseModel, Field

sys.path.append(os.path.dirname(__file__))
from tools import TOOLS  # noqa: E402

load_dotenv()


# --------------------------------------------------
# 1. LLM CONFIGURATION
# --------------------------------------------------

def get_llm():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "llama3.1"),
            temperature=0,
        )

    from langchain_groq import ChatGroq

    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        temperature=0,
    )


# --------------------------------------------------
# 2. STRUCTURED OUTPUT
# --------------------------------------------------

class Verdict(BaseModel):
    """The agent's final structured answer."""

    verdict: str = Field(
        description="Short answer to the financial question"
    )

    numbers_used: dict = Field(
        description="Exact tool-returned numbers, with units and company labels"
    )

    reasoning: str = Field(
        description="Explanation grounded in the retrieved financial data"
    )


# --------------------------------------------------
# 3. SYSTEM INSTRUCTIONS
# --------------------------------------------------

SYSTEM = (
    "You are a careful equity research analyst covering Indian stocks. "
    "Never guess or manufacture financial numbers. "

    "For questions comparing TCS and Infosys, you MUST call "
    "get_ratios for BOTH TCS.NS and INFY.NS before answering. "

    "Use profit_margin_pct to compare profitability. "
    "P/E and debt_to_equity are contextual metrics, "
    "not direct measures of profitability. "

    "If a required financial value is missing or a tool fails, "
    "state that the comparison cannot be established. "

    "Use only numbers returned by the financial tools. "
    "Identify the data source as Yahoo Finance via yfinance. "
    "NSE tickers end in .NS."
)


# --------------------------------------------------
# 4. AGENT EXECUTION
# --------------------------------------------------

def run(question: str, max_steps: int = 6) -> Verdict:

    llm = get_llm()
    llm_tools = llm.bind_tools(TOOLS)

    tool_map = {tool.name: tool for tool in TOOLS}

    messages = [
        SystemMessage(content=SYSTEM),
        HumanMessage(content=question),
    ]

    raw_tool_results = []
    completed = False

    # Execute the LLM and tool-calling loop.
    for _ in range(max_steps):

        ai = llm_tools.invoke(messages)
        messages.append(ai)

        # LLM has finished calling tools.
        if not ai.tool_calls:
            completed = True
            break

        for call in ai.tool_calls:

            tool_name = call["name"]
            tool_args = call["args"]

            print(f"  [tool] {tool_name}({tool_args})")

            try:
                if tool_name not in tool_map:
                    raise ValueError(
                        f"Unknown tool requested: {tool_name}"
                    )

                result = tool_map[tool_name].invoke(tool_args)

            except Exception as error:
                result = {"error": str(error)}

            raw_tool_results.append(result)

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=call["id"],
                )
            )

    # Prevent final output if the tool-calling loop
    # did not finish within the permitted steps.
    if not completed:
        raise RuntimeError(
            "Agent exceeded maximum tool-calling steps. "
            "No final answer was generated."
        )

    # --------------------------------------------------
    # 5. VALIDATE TOOL RESULTS
    # --------------------------------------------------

    question_upper = question.upper()

    comparing_tcs_infosys = (
        "TCS" in question_upper
        or "INFOSYS" in question_upper
        or "INFY.NS" in question_upper
    )

    if comparing_tcs_infosys:

        ratio_results = {}

        # Identify the companies for which get_ratios
        # was actually called.
        ratio_tickers = set()

        for message in messages:

            for call in getattr(message, "tool_calls", []):

                if call["name"] == "get_ratios":

                    ticker = (
                        call.get("args", {})
                        .get("ticker", "")
                        .upper()
                    )

                    ratio_tickers.add(ticker)

        # Confirm that both mandatory tool calls occurred.
        required_tickers = {"TCS.NS", "INFY.NS"}

        if not required_tickers.issubset(ratio_tickers):
            raise RuntimeError(
                "The agent must call get_ratios for both "
                "TCS.NS and INFY.NS."
            )

        # Check for actual tool failures.
        for result in raw_tool_results:

            if isinstance(result, dict):

                if result.get("error"):
                    raise RuntimeError(
                        f"Financial data retrieval failed: "
                        f"{result['error']}"
                    )

                if "profit_margin_pct" in result:

                    ticker = result.get("ticker", "").upper()
                    ratio_results[ticker] = result

        # Validate that both companies returned ratios.
        for ticker in required_tickers:

            result = ratio_results.get(ticker)

            if result is None:
                raise RuntimeError(
                    f"No financial ratio data returned for {ticker}."
                )

            if result.get("profit_margin_pct") is None:
                raise RuntimeError(
                    f"Profit margin missing for {ticker}. "
                    "A reliable profitability comparison "
                    "cannot be made."
                )

    # --------------------------------------------------
    # 6. GENERATE STRUCTURED FINAL ANSWER
    # --------------------------------------------------

    structured_llm = llm.with_structured_output(Verdict)

    final_instruction = HumanMessage(
        content=(
            "Return the final answer using the required structured schema. "
            "Use only numbers present in the tool results. "
            "Do not invent missing financial data. "
            "If the available information is incomplete, "
            "clearly state the limitation."
        )
    )

    answer = structured_llm.invoke(messages + [final_instruction])

    return answer


# --------------------------------------------------
# 7. PROGRAM ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    question = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "Is TCS more profitable than Infosys right now?"
    )

    print(f"Q: {question}")

    answer = run(question)

    print(answer.model_dump_json(indent=2))
