# Week 1 Notes — First Finance Agent

## 1. Live Execution

I successfully executed my finance agent using Groq as the LLM provider and Yahoo Finance through the `yfinance` library as the financial data source.

I tested the agent using two questions.

### Test 1: Profitability Comparison

Question:

"Is TCS more profitable than Infosys right now?"

The agent successfully invoked the `get_ratios()` tool for both `TCS.NS` and `INFY.NS`.

The retrieved profit margins were:

- TCS: 18.22%
- Infosys: 16.22%

The agent correctly concluded that TCS had a higher profit margin, with a difference of 2 percentage points.

### Test 2: Debt-to-Equity Comparison

Question:

"Compare the debt-to-equity ratios of TCS and Infosys."

The agent again successfully invoked the `get_ratios()` tool for both companies.

The retrieved debt-to-equity values were:

- TCS: 9.83
- Infosys: 8.57

The agent correctly concluded that Infosys had a lower reported debt-to-equity ratio than TCS.

Both tests produced structured responses containing a verdict, the numbers used, and reasoning.

## 2. What the LLM Got Right

- It called the financial data retrieval tool for both companies instead of answering entirely from its internal knowledge.
- It used profit margin as the primary measure of profitability.
- It correctly compared the retrieved financial values.
- It selected the appropriate financial metric for each question.
- It generated structured responses using the Pydantic schema.
- It followed the system instructions to use retrieved data rather than manufacture financial figures.

## 3. Where the LLM Could Get Something Wrong

Although the agent returned correct comparisons in my tests, there are several potential limitations:

- Yahoo Finance data can be incomplete, delayed, or temporarily unavailable.
- The LLM may misinterpret financial metrics or their units.
- A higher profit margin does not necessarily mean higher absolute net profit.
- A lower debt-to-equity ratio does not automatically indicate that a company is financially stronger in every respect.
- Financial ratios may be calculated using different reporting periods or accounting definitions.
- Structured output guarantees the response format, not the correctness of the underlying financial reasoning.

Therefore, the agent's conclusions should be checked against the original tool results rather than trusting every generated explanation.

## 4. Key Learning

This assignment helped me understand how an LLM can use external Python tools to retrieve information rather than relying entirely on its training data.

I learned how LangChain tool calling connects an LLM to Python functions, how Pydantic enforces structured responses, and why reliable data retrieval and validation are important when building financial AI agents.

I also learned that the choice of financial metric matters: profit margin is useful for comparing profitability, whereas debt-to-equity provides information about a company's financial leverage.

The main takeaway is that an LLM becomes more useful when it can access external data, but its answers still require verification and appropriate financial interpretation.

I learned how LangChain tool calling connects an LLM to Python functions, how Pydantic enforces structured responses, and why reliable data retrieval and validation are important when building financial AI agents.

The main takeaway is that an LLM becomes more useful when it can access external data, but its answers still require verification.
