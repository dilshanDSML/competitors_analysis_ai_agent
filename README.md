# 🔍 AI Competitor Analysis Tool

An AI-powered competitor analysis app built with **Streamlit** 🚀. Give it your company name 🏢 and up to 4 competitors 🎯, and it uses AI agents 🤖 with real-time web search 🌐 to research each one, then lets you chat 💬 with the results and export a polished PDF report 📄.

## ✨ Features

- 🔎 **Automated competitor research** — AI agents search the web to gather up-to-date information on products, pricing, positioning, and reviews for each competitor.
- 💬 **Multi-turn chat** — Ask follow-up questions about the analysis (pricing comparisons, threats, opportunities, strategic recommendations) with full conversation context.
- 📊 **Results dashboard** — Quick-glance comparison cards plus expandable full write-ups for each competitor.
- ⏳ **Live progress feedback** — See which competitor is currently being analyzed while agents run in the background.
- 📄 **PDF export** — Generate a complete report with an executive summary, per-competitor analysis, strengths/weaknesses, strategic recommendations, and the chat transcript.
- 🔁 **Error handling with retry** — If a competitor's analysis fails, retry just that one instead of restarting the whole run.

## 🛠️ Tech Stack

- 🎈 [Streamlit](https://streamlit.io/) — UI framework
- 🐍 Python
- 🤖 AI agent framework for research (see `Agent.py`)
- 📑 `fpdf2` for PDF report generation (see `report.py`)

## 📂 Project Structure

```
.
├── app.py            # 🎈 Streamlit UI — setup, analysis flow, results, chat, export
├── Agent.py          # 🤖 AI agent logic: competitor research and chat functions
├── report.py         # 📄 PDF report generation
└── requirements.txt  # 📦 Dependencies
```

## 🚦 Getting Started

### ✅ Prerequisites

- 🐍 Python 3.9+
- 🔑 An API key for whichever LLM/search provider `Agent.py` is configured to use (set as an environment variable, e.g. in a `.env` file)

## 🧭 Usage

1. 🏢 Enter **your company name** and a short description.
2. 🎯 Add up to **4 competitors** you want analyzed.
3. 🚀 Click **Start Analysis** — AI agents research each competitor in turn, with live progress shown.
4. 📊 Review results in the **Results** section — quick comparison cards plus full expandable analyses.
5. 💬 Switch to **Chat** to ask follow-up questions about the findings.
6. 📄 Go to **Export** to generate and download a PDF report.





## 🙏 Acknowledgements

Built with 🎈 Streamlit and 🤖 AI agents for automated web research.
