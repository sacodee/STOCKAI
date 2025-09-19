STOCK_ANALYSIS_PROMPT = """
Analyze the stock {stock_symbol} for the last {duration} and provide a detailed investment recommendation including:
- Current performance analysis
- Technical indicators
- Fundamental analysis
- Risk assessment
- Price targets
- Buy/Hold/Sell recommendation
"""


TECHNICAL_ANALYSIS_PROMPT = """
Provide technical analysis for {stock_symbol} focusing on:
- Moving averages
- RSI levels
- Support and resistance
- Volume analysis
- Chart patterns
"""