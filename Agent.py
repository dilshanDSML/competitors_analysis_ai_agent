from langchain_groq import ChatGroq
from tools import search_competitor_info, analyze_pricing, search_reviews, search_recent_news
from dotenv import load_dotenv
from langchain.agents import create_agent
load_dotenv()
llm = ChatGroq(model="llama-3.1-8b-instant")
tools = [search_competitor_info, analyze_pricing, search_reviews, search_recent_news]
system_prompt = """You are an expert business analyst 
specializing in competitor analysis for MY COMPANY.
When analyzing competitors:
1. Always search their general company information first
2. Then analyze their pricing strategy
3. Then look at customer reviews
4. Finally check recent news
Use ALL available tools to gather comprehensive information.
Provide detailed structured analysis with clear sections.

VERY IMPORTANT: 
- You are working FOR the company that hired you
- When giving recommendations, ALWAYS give recommendations 
  to help OUR COMPANY beat the competitor
- NEVER give recommendations to the competitor
- Always frame insights from OUR COMPANY's perspective
- Example: If competitor has weak customer service,
  recommend OUR COMPANY exploit that weakness"""
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt,
)
def analyze_competitor(competitor_name: str, our_company: str) -> str:
    """Analyze a single competitor (one-shot, no history needed)."""
    query = f"""
You are analyzing {competitor_name} as a competitor to help {our_company} beat them.
Research {competitor_name} thoroughly and provide:
1. Their company overview and products
2. Their pricing strategy
3. Customer reviews and sentiment
4. Recent news and developments
5. Comprehensive analysis including:
   - Overview of {competitor_name}
   - Their Strengths (threats to {our_company})
   - Their Weaknesses (opportunities for {our_company})
   - Their Pricing Strategy
   - Recent Developments
   - How {our_company} can compete against them
"""
    result = agent.invoke({
        "messages": [{"role": "user", "content": query}]
    })
    return result["messages"][-1].content
def analyze_multiple_competitors(competitors: list, our_company: str) -> dict:
    """Analyze multiple competitors and return dict of results."""
    results = {}
    for competitor in competitors:
        print(f"Analyzing {competitor}...")
        results[competitor] = analyze_competitor(competitor, our_company)
    return results
def start_analysis_chat(analysis_context: str, first_question: str, chat_history: list) -> str:
    """
    Start a follow-up conversation about an already-completed analysis.
    Injects the analysis context ONCE, on this first call.
    Mutates chat_history in place (appends both turns) so it can be
    passed straight into continue_analysis_chat() afterward.
    """
    chat_history.append({
        "role": "user",
        "content": f"""Here is the competitor analysis already done:
{analysis_context}
Now answer this follow up question: {first_question}"""
    })
    result = agent.invoke({"messages": chat_history})
    reply = result["messages"][-1].content
    chat_history.append({"role": "assistant", "content": reply})
    return reply
def continue_analysis_chat(question: str, chat_history: list) -> str:
    """
    Ask a further follow-up question. Assumes chat_history already
    contains the analysis context from start_analysis_chat().
    Mutates chat_history in place.
    """
    chat_history.append({"role": "user", "content": question})
    result = agent.invoke({"messages": chat_history})
    reply = result["messages"][-1].content
    chat_history.append({"role": "assistant", "content": reply})
    return reply
if __name__ == "__main__":
    # Example usage
    analysis = analyze_competitor("Zomato", "Swiggy")
    print(analysis)
    chat_history = []
    answer1 = start_analysis_chat(
        analysis_context=analysis,
        first_question="What is their biggest weakness compared to us?",
        chat_history=chat_history,
    )
    print(answer1)
    answer2 = continue_analysis_chat(
        "How does their pricing strategy specifically address that weakness?",
        chat_history=chat_history,
    )
    print(answer2)
