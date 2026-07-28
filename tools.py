from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

search = DuckDuckGoSearchRun()

@tool
def search_competitor_info(competitor_name: str) -> str:
    """Search for general information about a competitor company
    including their products, services, and market position."""
    result = search.run(f"{competitor_name} company overview products services market position 2024 2025")
    return result

@tool
def analyze_pricing(competitor_name: str) -> str:
    """Analyze the pricing strategy of a competitor company
    including their pricing plans, costs, and pricing model."""
    result = search.run(f"{competitor_name} pricing plans cost subscription fees 2024 2025")
    return result

@tool
def search_reviews(competitor_name: str) -> str:
    """Search for customer reviews and feedback about a competitor
    to understand their strengths and weaknesses."""
    result = search.run(f"{competitor_name} customer reviews pros cons complaints feedback")
    return result

@tool
def search_recent_news(competitor_name: str) -> str:
    """Search for recent news about a competitor company
    including latest developments, launches, and announcements."""
    result = search.run(f"{competitor_name} latest news announcements 2024 2025 2026")
    return result