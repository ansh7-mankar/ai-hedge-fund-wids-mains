"""Week 1: a tiny finance agent that uses tools and returns structured output."""
import os
import sys

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from pydantic import BaseModel, Field

sys.path.append(os.path.dirname(__file__))
from tools import TOOLS  # noqa: E402

load_dotenv()


def get_llm():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    if provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.1"), temperature=0)
    from langchain_groq import ChatGroq
    return ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), temperature=0)


class Verdict(BaseModel):
    """The agent's final structured answer."""
    verdict: str = Field(description="Short answer to the question")
    numbers_used: dict = Field(description="Exact tool-returned numbers, with units and company labels")
    reasoning: str = Field(description="One-line explanation grounded in the tool results")


SYSTEM = (
    "You are a careful equity research analyst covering Indian stocks. "
    "Never guess or manufacture numbers. For questions comparing TCS and Infosys, "
    "you MUST call get_ratios for BOTH TCS.NS and INFY.NS before answering. "
    "Use profit_margin_pct to compare profitability; P/E and debt_to_equity are "
    "context, not direct measures of profitability. If a required value is missing "
    "or a tool returns an error, say the comparison cannot be established from "
    "the available data. Identify the source as Yahoo Finance via yfinance. "
    "NSE tickers end in .NS."
)


def run(question: str, max_steps: int = 6) -> Verdict:
    llm = get_llm()
    llm_tools = llm.bind_tools(TOOLS)
    tool_map = {t.name: t for t in TOOLS}
    messages = [SystemMessage(SYSTEM), HumanMessage(question)]

    for _ in range(max_steps):
        ai = llm_tools.invoke(messages)
        messages.append(ai)
        if not ai.tool_calls:
            break
        for call in ai.tool_calls:
            print(f"  [tool] {call['name']}({call['args']})")
            try:
                result = tool_map[call["name"]].invoke(call["args"])
            except Exception as e:  # e.g. get_ratios not finished yet
                result = {"error": str(e)}
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))

    # Do not allow a polished answer to hide a missing tool call or tool failure.
    if "TCS.NS" in question.upper() or "INFY.NS" in question.upper() or "TCS" in question.upper() or "INFOSYS" in question.upper():
        ratio_tickers = {
            str(call.get("args", {}).get("ticker", "")).upper()
            for message in messages
            if getattr(message, "tool_calls", None)
            for call in message.tool_calls
            if call.get("name") == "get_ratios"
        }
        tool_results = [m.content for m in messages if isinstance(m, ToolMessage)]
        if not {"TCS.NS", "INFY.NS"}.issubset(ratio_tickers):
            raise RuntimeError("The model must call get_ratios for both TCS.NS and INFY.NS; refusing an unsupported comparison.")
        if any('"error"' in str(result) for result in tool_results):
            raise RuntimeError("A market-data tool failed. Check connectivity/ticker availability and retry.")

    # Second pass: force the final answer into our Pydantic schema.
    return llm.with_structured_output(Verdict).invoke(
        messages + [HumanMessage("Return the required structured answer. Use only numbers present in tool results. If the required company data is incomplete, state that clearly.")]
    )


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "Is TCS more profitable than Infosys right now?"
    print(f"Q: {q}")
    answer = run(q)
    print(answer.model_dump_json(indent=2))
