# Week 1 Notes — First Finance Agent

## What the agent is designed to get right

The agent retrieves financial data through tools instead of relying on the language model's internal knowledge. For the TCS-versus-Infosys question, the system instructions require it to request ratio data for both `TCS.NS` and `INFY.NS`. The comparison should use **profit margin** as the direct profitability measure. P/E and debt-to-equity are useful context, but neither one alone establishes which company is more profitable. The final response is constrained to a Pydantic schema containing a verdict, the numbers used, and a short explanation.

The `get_ratios` tool reads `trailingPE`, `profitMargins`, and `debtToEquity` from Yahoo Finance through `yfinance`. It converts the profit margin from a decimal fraction to a percentage and returns `None` when a field is unavailable. This is important because missing market data should remain visibly missing rather than being replaced with a guess.

## What still needs to be checked in a live run

A live model/API run has **not yet been performed in this environment**, so I cannot honestly claim that the LLM gave a particular answer or that its tool calls succeeded end-to-end. After configuring a valid provider key (or a working local Ollama model), run:

```bash
python week1/agent.py
```

Check that the log shows `get_ratios` being called for both companies, and compare the final `numbers_used` with the raw tool outputs. If the model gives a verdict without both sets of data, uses P/E as if it were a direct measure of profitability, mixes up percentage and decimal units, or states a value that is absent from the tool output, that is an error/hallucination and should be recorded here. Yahoo Finance data can also be delayed, incomplete, or temporarily unavailable, so the answer is a point-in-time data comparison rather than investment advice.

## Reflection

The main lesson from this assignment is that tool use reduces factual guessing only when the agent actually calls the tools and the final answer is checked against their outputs. Structured output makes the response easier to consume, but valid JSON does not guarantee valid financial reasoning. Data provenance, units, missing values, and the distinction between profitability and valuation all still need to be checked by the user.
