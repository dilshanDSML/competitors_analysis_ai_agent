from fpdf import FPDF
import datetime
import io


class CompetitorReport(FPDF):

    def header(self):
        # Logo area / Title bar
        self.set_fill_color(102, 126, 234)
        self.rect(0, 0, 210, 20, 'F')
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(255, 255, 255)
        self.cell(0, 20, "AI Competitor Analysis Report", align="C", ln=True)
        self.set_text_color(0, 0, 0)
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Generated on {datetime.datetime.now().strftime('%B %d, %Y')} | AI Competitor Analysis Tool | Page {self.page_no()}", align="C")

    def chapter_title(self, title):
        self.set_font("Helvetica", "B", 14)
        self.set_fill_color(102, 126, 234)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, self.sanitize(title), ln=True, fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(3)

    def section_title(self, title):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(102, 126, 234)
        self.cell(0, 8, self.sanitize(title), ln=True)
        self.set_text_color(0, 0, 0)
        self.set_draw_color(102, 126, 234)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(3)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(50, 50, 50)
        # Clean text for PDF
        clean_text = self.sanitize(text)
        self.multi_cell(0, 6, clean_text)
        self.ln(3)

    def info_box(self, label, value):
        self.set_font("Helvetica", "B", 10)
        self.set_fill_color(240, 242, 255)
        self.set_text_color(50, 50, 50)
        self.cell(50, 8, self.sanitize(label), fill=True)
        self.set_font("Helvetica", "", 10)
        self.cell(0, 8, self.sanitize(value), ln=True)
        self.ln(1)

    def sanitize(self, text):
        """Strip characters the core Helvetica font can't encode (Latin-1 only).
        Every string written with .cell()/.multi_cell() must go through this,
        since fpdf2's built-in fonts only support Latin-1."""
        return text.encode('latin-1', 'replace').decode('latin-1')


def generate_report(
    our_company: str,
    analysis_results: dict,
    chat_history: list = None
) -> bytes:

    pdf = CompetitorReport()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # ============================================================
    # COVER PAGE INFO
    # ============================================================
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(30, 30, 30)
    pdf.ln(10)
    pdf.cell(0, 15, "Competitor Analysis", align="C", ln=True)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(102, 126, 234)
    pdf.cell(0, 10, pdf.sanitize(f"for {our_company}"), align="C", ln=True)
    pdf.ln(5)

    # Date and summary box
    pdf.set_fill_color(240, 242, 255)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, f"Generated: {datetime.datetime.now().strftime('%B %d, %Y at %H:%M')}", align="C", ln=True, fill=True)
    pdf.ln(5)

    # Competitors analyzed
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 8, f"Competitors Analyzed: {len(analysis_results)}", ln=True)
    pdf.set_font("Helvetica", "", 10)
    for competitor in analysis_results.keys():
        pdf.cell(10)
        # FIX: "•" (U+2022) is not valid Latin-1 and crashed fpdf2 here.
        # Use a plain ASCII dash and sanitize, in case the name itself
        # contains any non-Latin-1 characters (accents, curly quotes, etc.)
        pdf.cell(0, 6, pdf.sanitize(f"- {competitor}"), ln=True)
    pdf.ln(10)

    # ============================================================
    # EXECUTIVE SUMMARY
    # ============================================================
    pdf.chapter_title("  EXECUTIVE SUMMARY")
    pdf.ln(2)

    summary_text = f"""This report provides a comprehensive competitive analysis for {our_company}.
Our AI-powered research agents conducted real-time web searches to gather information about {len(analysis_results)} competitor(s): {', '.join(analysis_results.keys())}.

The analysis covers each competitor's company overview, product offerings, pricing strategy, customer reviews, strengths, weaknesses, and recent developments. This intelligence will help {our_company} understand its competitive landscape and identify strategic opportunities."""

    pdf.body_text(summary_text)
    pdf.ln(5)

    # ============================================================
    # INDIVIDUAL COMPETITOR ANALYSES
    # ============================================================
    for i, (competitor, analysis) in enumerate(analysis_results.items()):
        pdf.add_page()
        pdf.chapter_title(f"  COMPETITOR {i+1}: {competitor.upper()}")
        pdf.ln(2)
        pdf.body_text(analysis)

    # ============================================================
    # STRATEGIC RECOMMENDATIONS
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("  STRATEGIC RECOMMENDATIONS")
    pdf.ln(2)

    recommendations = f"""Based on the competitive analysis conducted for {our_company}, here are key strategic considerations:

1. MARKET POSITIONING
   Review how {our_company} differentiates itself from {', '.join(analysis_results.keys())}.
   Focus on unique value propositions that competitors lack.

2. PRICING STRATEGY
   Analyze competitor pricing models identified in this report.
   Consider whether {our_company}'s pricing is competitive and sustainable.

3. PRODUCT DEVELOPMENT
   Use competitor weaknesses identified in this analysis as opportunities.
   Prioritize features that competitors are missing or doing poorly.

4. MARKETING & MESSAGING
   Study competitor strengths to understand what resonates with customers.
   Craft messaging that highlights {our_company}'s advantages over competitors.

5. MONITORING
   Regularly update this competitive analysis as the market evolves.
   Pay special attention to recent developments highlighted for each competitor.

Note: This analysis is based on publicly available information gathered at the time of report generation. Market conditions may change rapidly."""

    pdf.body_text(recommendations)

    # ============================================================
    # CHAT HISTORY (if any)
    # ============================================================
    if chat_history and len(chat_history) > 0:
        pdf.add_page()
        pdf.chapter_title("  AI ANALYST CONVERSATION")
        pdf.ln(2)

        pdf.set_font("Helvetica", "I", 10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 6, "Follow-up questions and answers from the analysis session:", ln=True)
        pdf.ln(3)

        for message in chat_history:
            if message["role"] == "user":
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_fill_color(230, 234, 255)
                pdf.set_text_color(50, 50, 100)
                pdf.cell(20, 7, "You:", fill=True)
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(30, 30, 30)
                clean_content = pdf.sanitize(message["content"])
                pdf.multi_cell(0, 7, clean_content, fill=True)
                pdf.ln(2)
            else:
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_fill_color(240, 255, 240)
                pdf.set_text_color(0, 100, 50)
                pdf.cell(20, 7, "AI:", fill=True)
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(30, 30, 30)
                clean_content = pdf.sanitize(message["content"])
                pdf.multi_cell(0, 7, clean_content)
                pdf.ln(3)

    # ============================================================
    # DISCLAIMER
    # ============================================================
    pdf.add_page()
    pdf.chapter_title("  DISCLAIMER")
    pdf.ln(2)

    disclaimer = """This report was generated using AI-powered research agents that searched publicly available information on the internet.

The information contained in this report:
- Is based on publicly available data at the time of generation
- May not reflect the most current market conditions
- Should be verified with additional research before making business decisions
- Is intended for informational purposes only

AI Competitor Analysis Tool is not responsible for business decisions made based on this report. Always conduct additional due diligence before making strategic business decisions.

This report was automatically generated using LangChain AI agents with real-time web search capabilities."""

    pdf.body_text(disclaimer)

    # ============================================================
    # OUTPUT AS BYTES
    # ============================================================
    pdf_output = pdf.output(dest='S')

    if isinstance(pdf_output, str):
        return pdf_output.encode('latin-1')
    return bytes(pdf_output)