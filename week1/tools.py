"""Week 1 tools: functions our agent can call instead of guessing."""
import yfinance as yf
from langchain_core.tools import tool


@tool
def get_price(ticker: str) -> dict:
    """Get the latest closing price and 1-month % change for an NSE stock.
    Use tickers like 'TCS.NS' or 'INFY.NS'."""
    hist = yf.Ticker(ticker).history(period="1mo")
    if hist.empty:
        return {"error": f"No data for {ticker}. Did you add .NS?"}
    last = float(hist["Close"].iloc[-1])
    first = float(hist["Close"].iloc[0])
    return {
        "ticker": ticker,
        "last_close": round(last, 2),
        "change_1m_pct": round((last / first - 1) * 100, 2),
    }


@tool
def get_ratios(ticker: str) -> dict:
    """Get key financial ratios for an NSE stock: P/E, profit margin and debt-to-equity."""
    # yfinance exposes these fields in the Ticker.info dictionary. Not every
    # company has every field, so preserve missing values as None rather than
    # inventing a number or failing the whole tool call.
    info = yf.Ticker(ticker).info or {}

    def finite_number(value):
        """Return a finite float, or None for absent/invalid values."""
        if value is None or isinstance(value, bool):
            return None
        try:
            number = float(value)
        except (TypeError, ValueError):
            return None
        if number != number or number in (float("inf"), float("-inf")):
            return None
        return number

    pe = finite_number(info.get("trailingPE"))
    margin = finite_number(info.get("profitMargins"))
    debt_to_equity = finite_number(info.get("debtToEquity"))

    return {
        "ticker": ticker.upper(),
        "pe_ratio": round(pe, 2) if pe is not None else None,
        "profit_margin_pct": round(margin * 100, 2) if margin is not None else None,
        # yfinance reports debtToEquity as a percentage (e.g. 25 means 25%).
        "debt_to_equity": round(debt_to_equity, 2) if debt_to_equity is not None else None,
        "currency": info.get("currency"),
        "data_source": "Yahoo Finance via yfinance",
        "missing_fields": [
            name for name, value in (
                ("trailingPE", pe),
                ("profitMargins", margin),
                ("debtToEquity", debt_to_equity),
            ) if value is None
        ],
    }


TOOLS = [get_price, get_ratios]
