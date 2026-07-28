import streamlit as st
import time
from Agent import analyze_competitor, analyze_multiple_competitors, start_analysis_chat, continue_analysis_chat
from report import generate_report

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="AI Competitor Analysis Tool",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# CUSTOM CSS
# ============================================================
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #0f1117;
        color: #ffffff;
    }
    
    /* Header */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
    }
    
    .main-header h1 {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
    }
    
    .main-header p {
        color: rgba(255,255,255,0.8);
        font-size: 1.1rem;
        margin-top: 0.5rem;
    }
    
    /* Cards */
    .analysis-card {
        background: #1e2130;
        border: 1px solid #2d3250;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.3);
    }
    
    /* Competitor badge */
    .competitor-badge {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 0.3rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 1rem;
    }
    
    /* Chat messages */
    .chat-user {
        background: #2d3250;
        border-radius: 12px 12px 0 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        margin-left: 2rem;
        color: white;
    }
    
    .chat-assistant {
        background: #1a1f35;
        border: 1px solid #667eea;
        border-radius: 12px 12px 12px 0;
        padding: 1rem;
        margin: 0.5rem 0;
        margin-right: 2rem;
        color: white;
    }
    
    /* Status box */
    .status-box {
        background: #1a2744;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin: 0.5rem 0;
    }
    
    /* Metric cards */
    .metric-card {
        background: #1e2130;
        border: 1px solid #2d3250;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    
    /* Input fields */
    .stTextInput > div > div > input {
        background-color: #1e2130;
        color: white;
        border: 1px solid #2d3250;
        border-radius: 8px;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #1e2130;
        border-radius: 10px;
        padding: 0.3rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        color: #aaa;
        border-radius: 8px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
    }

    /* Divider */
    hr {
        border-color: #2d3250;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = {}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "our_company" not in st.session_state:
    st.session_state.our_company = ""
if "competitors_list" not in st.session_state:
    st.session_state.competitors_list = []
if "analysis_context" not in st.session_state:
    st.session_state.analysis_context = ""

# ============================================================
# HEADER
# ============================================================
st.markdown("""
<div class="main-header">
    <h1>🔍 AI Competitor Analysis Tool</h1>
    <p>Powered by AI Agents • Real-time Web Search • Multi-turn Conversation</p>
</div>
""", unsafe_allow_html=True)

# ============================================================
# SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown("### ⚙️ Analysis Setup")
    st.markdown("---")
    
    our_company = st.text_input(
        "🏢 Your Company Name",
        placeholder="e.g. Obsidian",
        help="Enter your company name for comparison"
    )
    
    our_description = st.text_area(
        "📝 Your Company Description",
        placeholder="Brief description of your product/service...",
        height=100
    )
    
    st.markdown("### 🎯 Competitors to Analyze")
    st.markdown("*Add up to 4 competitors*")
    
    competitor1 = st.text_input("Competitor 1", placeholder="e.g. Notion")
    competitor2 = st.text_input("Competitor 2", placeholder="e.g. Roam Research")
    competitor3 = st.text_input("Competitor 3", placeholder="e.g. Logseq")
    competitor4 = st.text_input("Competitor 4", placeholder="e.g. Obsidian (optional)")
    
    competitors = [c for c in [competitor1, competitor2, competitor3, competitor4] if c.strip()]
    
    st.markdown("---")
    
    analyze_button = st.button(
        "🚀 Start Analysis",
        use_container_width=True,
        disabled=not (our_company and competitors)
    )
    
    if st.session_state.analysis_done:
        st.markdown("---")
        st.markdown("### 📊 Analysis Status")
        st.success(f"✅ Analyzed {len(st.session_state.analysis_results)} competitors")
        
        if st.button("🔄 New Analysis", use_container_width=True):
            st.session_state.analysis_done = False
            st.session_state.analysis_results = {}
            st.session_state.chat_history = []
            st.session_state.analysis_context = ""
            st.rerun()

# ============================================================
# MAIN CONTENT
# ============================================================
if not st.session_state.analysis_done:
    
    # Welcome screen
    if not analyze_button:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div class="analysis-card">
                <h3>🔍 Deep Research</h3>
                <p>AI agents search the web in real-time to gather comprehensive competitor information including products, pricing, and reviews.</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="analysis-card">
                <h3>💬 Multi-turn Chat</h3>
                <p>Ask follow-up questions about the analysis. Compare competitors, dig deeper into specific areas, or get strategic recommendations.</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="analysis-card">
                <h3>📄 Export Report</h3>
                <p>Download a complete professional PDF report with all competitor analyses, SWOT analysis, and strategic recommendations.</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 🚀 How to Use")
        st.markdown("""
        1. **Enter your company name** in the sidebar
        2. **Add competitors** you want to analyze (up to 4)
        3. **Click Start Analysis** — AI agents will research each competitor
        4. **Ask follow-up questions** in the chat after analysis
        5. **Download PDF report** when done
        """)
    
    # Run analysis
    if analyze_button and our_company and competitors:
        st.session_state.our_company = our_company
        st.session_state.competitors_list = competitors
        
        st.markdown("### 🔄 Analysis in Progress...")
        
        progress_bar = st.progress(0)
        status_container = st.container()
        results = {}
        
        for i, competitor in enumerate(competitors):
            with status_container:
                st.markdown(f"""
                <div class="status-box">
                    🔍 Analyzing <strong>{competitor}</strong>... 
                    ({i+1}/{len(competitors)})
                </div>
                """, unsafe_allow_html=True)
            
            with st.spinner(f"Researching {competitor}..."):
                try:
                    result = analyze_competitor(competitor, our_company)
                    results[competitor] = result
                    st.success(f"✅ {competitor} analysis complete!")
                except Exception as e:
                    results[competitor] = f"Error analyzing {competitor}: {str(e)}"
                    st.error(f"❌ Error analyzing {competitor}")
            
            progress_bar.progress((i + 1) / len(competitors))
        
        # Build context for chat
        context = f"Company being analyzed against: {our_company}\n\n"
        for comp, analysis in results.items():
            context += f"=== {comp} Analysis ===\n{analysis}\n\n"
        
        st.session_state.analysis_results = results
        st.session_state.analysis_context = context
        st.session_state.analysis_done = True
        
        st.success("🎉 All analyses complete!")
        time.sleep(1)
        st.rerun()

else:
    # ============================================================
    # RESULTS PAGE
    # ============================================================
    
    tab1, tab2, tab3 = st.tabs([
        "📊 Analysis Results",
        "💬 Chat & Follow-up",
        "📄 Download Report"
    ])
    
    # ============================================================
    # TAB 1 — ANALYSIS RESULTS
    # ============================================================
    with tab1:
        st.markdown(f"### 🏢 Competitor Analysis for **{st.session_state.our_company}**")
        st.markdown(f"*Analyzed {len(st.session_state.analysis_results)} competitors*")
        st.markdown("---")
        
        for competitor, analysis in st.session_state.analysis_results.items():
            st.markdown(f"""
            <div class="competitor-badge">🎯 {competitor}</div>
            """, unsafe_allow_html=True)
            
            with st.expander(f"View Full Analysis — {competitor}", expanded=True):
                st.markdown(analysis)
            
            st.markdown("---")
    
    # ============================================================
    # TAB 2 — CHAT
    # ============================================================
    with tab2:
        st.markdown("### 💬 Ask Follow-up Questions")
        st.markdown("*Ask anything about the competitor analysis*")
        
        # Example questions
        st.markdown("**💡 Try asking:**")
        col1, col2, col3 = st.columns(3)
        
        example_questions = [
            "Which competitor has the best pricing?",
            "What are the biggest threats?",
            "Which competitor should I worry about most?",
            "Compare all competitors side by side",
            "What are the key opportunities?",
            "Give me strategic recommendations"
        ]
        
        for i, question in enumerate(example_questions):
            col = [col1, col2, col3][i % 3]
            with col:
                if st.button(f"💬 {question}", key=f"example_{i}", use_container_width=True):
                    with st.spinner("Thinking..."):
                        if len(st.session_state.chat_history) == 0:
                            resp = start_analysis_chat(
                                analysis_context=st.session_state.analysis_context,
                                first_question=question,
                                chat_history=st.session_state.chat_history
                            )
                        else:
                            resp = continue_analysis_chat(
                                question=question,
                                chat_history=st.session_state.chat_history
                            )
                    st.rerun()
        
        st.markdown("---")
        
        # Display chat history
        if st.session_state.chat_history:
            st.markdown("### 💬 Conversation")
            
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    st.markdown(f"""
                    <div class="chat-user">
                        <strong>👤 You:</strong><br>{message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-assistant">
                        <strong>🤖 AI Analyst:</strong><br>{message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
            
            st.markdown("---")
        
        # Chat input
        user_question = st.text_input(
            "Ask a question...",
            placeholder="e.g. Which competitor has the weakest pricing strategy?",
            key="chat_input"
        )
        
        col1, col2 = st.columns([4, 1])
        with col2:
            send_button = st.button("Send 📤", use_container_width=True)
        
        if send_button and user_question:
            with st.spinner("AI Analyst is thinking..."):
                if len(st.session_state.chat_history) == 0:
                    start_analysis_chat(
                        analysis_context=st.session_state.analysis_context,
                        first_question=user_question,
                        chat_history=st.session_state.chat_history
                    )
                else:
                    continue_analysis_chat(
                        question=user_question,
                        chat_history=st.session_state.chat_history
                    )
            st.rerun()
        
        if st.session_state.chat_history:
            if st.button("🗑️ Clear Chat History"):
                st.session_state.chat_history = []
                st.rerun()
    
    # ============================================================
    # TAB 3 — DOWNLOAD REPORT
    # ============================================================
    with tab3:
        st.markdown("### 📄 Download Analysis Report")
        st.markdown("Generate a complete PDF report with all analyses and recommendations.")
        
        st.markdown("""
        **Report includes:**
        - Executive Summary
        - Individual competitor analyses
        - Strengths & Weaknesses comparison
        - Strategic recommendations
        - Complete chat conversation (if any)
        """)
        
        st.markdown("---")
        
        if st.button("📄 Generate PDF Report", use_container_width=True):
            with st.spinner("Generating PDF report..."):
                try:
                    pdf_bytes = generate_report(
                        our_company=st.session_state.our_company,
                        analysis_results=st.session_state.analysis_results,
                        chat_history=st.session_state.chat_history
                    )
                    
                    st.download_button(
                        label="⬇️ Download PDF Report",
                        data=pdf_bytes,
                        file_name=f"{st.session_state.our_company}_competitor_analysis.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    
                    st.success("✅ Report generated successfully!")
                    
                except Exception as e:
                    st.error(f"Error generating report: {str(e)}")
                    st.info("Make sure fpdf2 is installed: pip install fpdf2")