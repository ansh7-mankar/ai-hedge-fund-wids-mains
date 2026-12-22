# Week 1 Notes — First Finance Agent

## 1. Live Execution

I successfully executed my finance agent using Groq as the LLM provider and Yahoo Finance through the yfinance library as the financial data source.

I tested the question:

"Is TCS more profitable than Infosys right now?"

The agent successfully invoked the `get_ratios()` tool for both `TCS.NS` and `INFY.NS`.

The retrieved profit margins were:

- TCS: 18.22%
- Infosys: 16.22%

The agent correctly concluded that TCS had a higher profit margin, with a difference of 2 percentage points.

The final response was generated in the required structured format containing a verdict, numbers used and reasoning.

## 2. What the LLM Got Right

- It called the financial data retrieval tool for both companies instead of answering entirely from its internal knowledge.
- It used profit margin as the primary measure of profitability.
- It correctly compared the two returned values.
- It generated a structured response using the Pydantic schema.
- It followed the system instructions to avoid inventing financial figures.

## 3. Where the LLM Could Get Something Wrong

Although the agent returned the correct comparison in my test, there are potential limitations:

- Yahoo Finance data can be incomplete, delayed or temporarily unavailable.
- The LLM may misinterpret financial metrics or their units.
- A higher profit margin does not necessarily mean higher absolute net profit.
- Structured output guarantees the response format, not the correctness of the underlying financial reasoning.

The agent therefore needs to be checked against the original tool results rather than trusting every generated explanation.

## 4. Key Learning

This assignment helped me understand how an LLM can use external Python tools to retrieve information rather than relying entirely on its training data.

I learned how LangChain tool calling connects an LLM to Python functions, how Pydantic enforces structured responses, and why reliable data retrieval and validation are important when building financial AI agents.

The main takeaway is that an LLM becomes more useful when it can access external data, but its answers still require verification.
