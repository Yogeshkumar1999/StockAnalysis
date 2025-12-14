"""AI-powered analysis service using LLM adapters."""
from typing import Dict, Any, Optional
from llm.factory import LLMFactory
from utils.timing import timed
from utils.json_extractor import extract_json, extract_json_array


class AIAnalyzer:
    """Service for AI-powered stock analysis."""

    def __init__(self, llm_factory: LLMFactory):
        """Initialize with LLM factory."""
        self.llm_factory = llm_factory

    @timed()
    def analyze_company_overview(
        self,
        company_info: Dict[str, Any],
        provider: str = None
    ) -> str:
        """
        Generate company overview analysis.

        Args:
            company_info: Company information dictionary.
            provider: LLM provider to use.

        Returns:
            Generated overview text.
        """
        llm = self.llm_factory.create(provider)

        prompt = """Write company overview. Follow this EXACT format:

## Business Overview

[5-6 sentences describing what the company does, its core products/services, and target customers]

## Revenue Streams

- **[Segment 1]**: [X]% - [brief description]
- **[Segment 2]**: [X]% - [brief description]
- **[Segment 3]**: [X]% - [brief description]

## Key Highlights

- [Highlight 1]
- [Highlight 2]
- [Highlight 3]

OUTPUT IN THIS EXACT FORMAT. Start with "## Business Overview"."""

        return llm.generate(prompt, context={"company_data": str(company_info)})

    @timed()
    def analyze_pros_cons(
        self,
        stock_data: Dict[str, Any],
        screener_data: Dict[str, Any] = None,
        provider: str = None
    ) -> Dict[str, Any]:
        """
        Generate pros and cons analysis.

        Args:
            stock_data: Stock financial data.
            screener_data: Data from Screener.in (if available).
            provider: LLM provider to use.

        Returns:
            Dictionary with pros and cons lists.
        """
        llm = self.llm_factory.create(provider)

        # Include Screener.in pros/cons if available
        existing_pros = ""
        existing_cons = ""
        if screener_data:
            if screener_data.get("pros"):
                existing_pros = "\n".join(screener_data["pros"])
            if screener_data.get("cons"):
                existing_cons = "\n".join(screener_data["cons"])

        prompt = f"""Generate a balanced list of pros and cons for this stock.

IMPORTANT: Respond with ONLY the JSON object. No explanations, no thinking - just JSON.

Existing pros from Screener.in:
{existing_pros if existing_pros else "Not available"}

Existing cons from Screener.in:
{existing_cons if existing_cons else "Not available"}

Provide 5-6 PROS and 5-6 CONS. Be specific and data-driven.

Return ONLY this JSON:
```json
{{"pros": ["pro1", "pro2", "pro3", "pro4", "pro5"], "cons": ["con1", "con2", "con3", "con4", "con5"]}}
```"""

        context = {
            "financial_metrics": str(stock_data.get("financial_metrics", {})),
            "earnings": str(stock_data.get("earnings", {})),
        }

        response = llm.generate(prompt, context=context)

        # Use robust JSON extraction
        default = {"pros": [], "cons": []}
        return extract_json(response, default)

    @timed()
    def analyze_competitors(
        self,
        company_info: Dict[str, Any],
        peers: list = None,
        provider: str = None
    ) -> str:
        """
        Generate competitor analysis.

        Args:
            company_info: Company information.
            peers: List of peer companies from Screener.in.
            provider: LLM provider to use.

        Returns:
            Competitor analysis text.
        """
        llm = self.llm_factory.create(provider)

        peers_str = ""
        if peers:
            for peer in peers[:6]:
                peers_str += f"- {peer.get('name', '')}: PE {peer.get('pe', 'N/A')}, "
                peers_str += f"MCap {peer.get('market_cap', 'N/A')}\n"

        company_name = company_info.get("name", "Company")
        industry = company_info.get("industry", "the industry")

        # Build competitor list from peer data - no LLM needed
        competitor_lines = []
        for peer in (peers or [])[:5]:
            name = peer.get("name", "")
            pe = peer.get("pe", "N/A")
            mcap = peer.get("market_cap", "")

            if name:
                # Build description from available data
                desc_parts = []
                if pe and pe != "N/A":
                    desc_parts.append(f"PE: {pe}")
                if mcap:
                    desc_parts.append(f"MCap: {mcap}")

                desc = ", ".join(desc_parts) if desc_parts else "Industry peer"
                competitor_lines.append(f"- **{name}**: {desc}")

        if not competitor_lines:
            competitor_lines = [
                "- **Industry peers**: Data not available"
            ]

        competitors_section = "\n".join(competitor_lines)

        return f"""## Direct Competitors

{competitors_section}

## Competitive Positioning

{company_name} operates in {industry}, competing on specialized capabilities and customer relationships.

## Key Differentiators

- Focused product portfolio
- Established market presence
- Operational expertise"""

    @timed()
    def generate_peer_names(
        self,
        company_info: Dict[str, Any],
        num_peers: int = 6,
        provider: str = None
    ) -> list:
        """
        Generate peer company names when scraping fails.

        Args:
            company_info: Company information.
            num_peers: Number of peers to generate.
            provider: LLM provider to use.

        Returns:
            List of peer dictionaries with names.
        """
        llm = self.llm_factory.create(provider)

        prompt = f"""List {num_peers} main competitors/peers for this company.

IMPORTANT: Respond with ONLY the JSON array. No explanations, no thinking.

Company: {company_info.get('name', 'Unknown')}
Sector: {company_info.get('sector', 'Unknown')}
Industry: {company_info.get('industry', 'Unknown')}

Return ONLY this JSON array:
```json
[{{"name": "Competitor 1"}}, {{"name": "Competitor 2"}}]
```

List only well-known, publicly traded companies in the same industry."""

        try:
            response = llm.generate(prompt)
            peers = extract_json_array(response, [])
            return peers[:num_peers]
        except Exception:
            pass

        return []

    @timed()
    def analyze_earnings(
        self,
        earnings_data: Dict[str, Any],
        provider: str = None
    ) -> str:
        """
        Generate earnings analysis.

        Args:
            earnings_data: Earnings data dictionary.
            provider: LLM provider to use.

        Returns:
            Earnings analysis text.
        """
        llm = self.llm_factory.create(provider)

        # Pre-process the earnings data into a clean format
        quarters = earnings_data.get("quarterly_earnings", [])[:4]

        if not quarters:
            return "No quarterly earnings data available."

        # Build the table rows
        table_rows = []
        for i, q in enumerate(quarters):
            rev = q.get("revenue", 0)
            earn = q.get("earnings", 0)
            quarter_date = q.get("quarter", "")

            # Convert to Cr
            rev_cr = rev / 10000000 if rev else 0
            earn_cr = earn / 10000000 if earn else 0

            # Calculate QoQ change (compare with next item which is previous quarter)
            qoq = ""
            if i < len(quarters) - 1:
                prev_earn = quarters[i + 1].get("earnings", 0)
                if prev_earn:
                    change = ((earn - prev_earn) / prev_earn) * 100
                    qoq = f"{change:+.0f}%"

            # Format quarter label
            q_label = quarter_date[:7] if quarter_date else f"Q{i+1}"

            table_rows.append(
                f"| {q_label} | ₹{rev_cr:,.0f} Cr | ₹{earn_cr:,.0f} Cr | {qoq} |"
            )

        table = "\n".join(table_rows)

        # Determine trend from data
        revenues = [q.get("revenue", 0) for q in quarters]
        earnings = [q.get("earnings", 0) for q in quarters]

        # Calculate trends (compare first vs last)
        rev_trend = "Stable"
        if len(revenues) >= 2:
            if revenues[0] > revenues[-1] * 1.05:
                rev_trend = "Growing"
            elif revenues[0] < revenues[-1] * 0.95:
                rev_trend = "Declining"

        earn_trend = "Stable"
        if len(earnings) >= 2:
            if earnings[0] > earnings[-1] * 1.05:
                earn_trend = "Improving"
            elif earnings[0] < earnings[-1] * 0.95:
                earn_trend = "Declining"

        # Build the complete response ourselves - no LLM needed
        return f"""## Quarterly Performance

| Quarter | Revenue | Earnings | QoQ Change |
|---------|---------|----------|------------|
{table}

## Trend Analysis

- **Revenue**: {rev_trend} over last 4 quarters
- **Profitability**: {earn_trend} margins

## Quality Assessment

Earnings show moderate volatility with QoQ fluctuations. Monitor for consistent growth patterns."""

    @timed()
    def analyze_forensics(
        self,
        stock_data: Dict[str, Any],
        shareholding: Dict[str, Any] = None,
        provider: str = None
    ) -> Dict[str, Any]:
        """
        Generate forensics/red-flag analysis.

        Args:
            stock_data: Complete stock data.
            shareholding: Shareholding pattern data.
            provider: LLM provider to use.

        Returns:
            Forensics analysis with risk rating.
        """
        llm = self.llm_factory.create(provider)

        prompt = """Perform a forensics analysis (fundamental red-flag check).

IMPORTANT: Respond with ONLY the JSON object below. No explanations, no thinking, no reasoning - just the JSON.

Analyze:
1. Earnings quality & accrual ratio
2. Cash conversion (OCF vs Net Income ratio)
3. Cash flow trends (OCF/FCF growth)
4. Balance sheet & leverage
5. Red flags & governance concerns

Return ONLY this JSON structure:
```json
{{
    "earnings_quality": "1-2 sentence assessment",
    "cash_conversion": "1-2 sentence assessment",
    "cash_flow_trends": "1-2 sentence assessment",
    "balance_sheet": "1-2 sentence assessment",
    "red_flags": ["flag1", "flag2"],
    "risk_rating": "Low|Low-Moderate|Moderate|High",
    "summary": "2-3 sentence summary"
}}
```"""

        context = {
            "financial_metrics": str(stock_data.get("financial_metrics", {})),
            "cash_flow": str(stock_data.get("cash_flow", [])),
            "balance_sheet": str(stock_data.get("balance_sheet", [])),
            "shareholding": str(shareholding or {}),
        }

        response = llm.generate(prompt, context=context)

        # Use robust JSON extraction
        default = {"risk_rating": "Unknown", "extraction_failed": True}
        return extract_json(response, default)

    @timed()
    def generate_presentation_highlights(
        self,
        company_info: Dict[str, Any],
        provider: str = None
    ) -> str:
        """
        Generate investor presentation highlights based on available data.

        Args:
            company_info: Company information.
            provider: LLM provider to use.

        Returns:
            Presentation highlights text.
        """
        llm = self.llm_factory.create(provider)

        prompt = """Generate investor highlights. Follow this EXACT format:

## Market Position

[2-3 sentences on market position and industry standing]

## Growth Drivers

- [Driver 1]
- [Driver 2]
- [Driver 3]

## Financial Highlights

- [Metric 1]: [Value/Trend]
- [Metric 2]: [Value/Trend]

## Strategic Initiatives

- [Initiative 1]
- [Initiative 2]

## Outlook

[2-3 sentences on future outlook]

OUTPUT IN THIS EXACT FORMAT. Start with "## Market Position"."""

        return llm.generate(prompt, context={"company": str(company_info)})

    @timed()
    def analyze_company_from_presentation(
        self,
        company_info: Dict[str, Any],
        presentation_content: str,
        provider: str = None
    ) -> str:
        """
        Generate comprehensive company overview from actual presentation content.

        Args:
            company_info: Basic company information.
            presentation_content: Extracted text from investor presentation/transcript.
            provider: LLM provider to use.

        Returns:
            Detailed company overview text.
        """
        llm = self.llm_factory.create(provider)

        prompt = """Analyze presentation and create overview. Follow this EXACT format:

## Business Model

[5-6 sentences on core business, products/services, target customers]

## Revenue Breakdown

- **[Segment 1]**: [X]% - [description]
- **[Segment 2]**: [X]% - [description]

## Key Highlights

- [Achievement/metric 1]
- [Achievement/metric 2]
- [Achievement/metric 3]

## Competitive Position

[2-3 sentences on market share and differentiators]

OUTPUT IN THIS EXACT FORMAT. Start with "## Business Model". Use data from presentation."""

        # Limit presentation content to avoid token limits
        max_content = 12000
        truncated_content = presentation_content[:max_content]
        if len(presentation_content) > max_content:
            truncated_content += "\n\n[Content truncated...]"

        context = {
            "company_name": company_info.get("name", ""),
            "sector": company_info.get("sector", ""),
            "industry": company_info.get("industry", ""),
            "presentation_content": truncated_content,
        }

        return llm.generate(prompt, context=context)

    @timed()
    def analyze_presentation_highlights(
        self,
        company_info: Dict[str, Any],
        presentation_content: str,
        provider: str = None
    ) -> str:
        """
        Extract key highlights from actual investor presentation.

        Args:
            company_info: Basic company information.
            presentation_content: Extracted text from investor presentation.
            provider: LLM provider to use.

        Returns:
            Structured presentation highlights.
        """
        llm = self.llm_factory.create(provider)

        prompt = """Extract presentation highlights. Follow this EXACT format:

## Financial Highlights

- Revenue: [value] ([X]% growth)
- EBITDA/PAT: [value] ([X]% margin)
- [Other key metric]: [value]

## Operational Highlights

- [Update 1]
- [Update 2]

## Strategic Initiatives

- [Initiative 1]
- [Initiative 2]

## Management Commentary

> "[Key quote from management]"

[1-2 sentences on guidance/outlook]

## Key Takeaways

1. [Takeaway 1]
2. [Takeaway 2]
3. [Takeaway 3]

OUTPUT IN THIS EXACT FORMAT. Start with "## Financial Highlights"."""

        # Limit content
        max_content = 10000
        truncated_content = presentation_content[:max_content]

        context = {
            "company": company_info.get("name", ""),
            "presentation": truncated_content,
        }

        return llm.generate(prompt, context=context)

    @timed()
    def analyze_single_concall(
        self,
        company_info: Dict[str, Any],
        transcript_content: str,
        quarter: str,
        provider: str = None
    ) -> str:
        """
        Analyze a single earnings call transcript.

        Args:
            company_info: Basic company information.
            transcript_content: Extracted text from concall transcript.
            quarter: Quarter identifier (e.g., "Q2 FY25").
            provider: LLM provider to use.

        Returns:
            Structured concall summary.
        """
        llm = self.llm_factory.create(provider)

        prompt = f"""You are analyzing the {quarter} earnings call transcript. 
Provide a comprehensive, detailed analysis.

## Financial Performance

| Metric | Value | YoY Growth | Commentary |
|--------|-------|------------|------------|
| Revenue | [value] | [%] | [brief note on drivers] |
| Net Profit | [value] | [%] | [margin commentary] |
| EBITDA | [value] | [%] | [operating leverage note] |
| EPS | [value] | [%] | - |

### Segment-wise Performance
[If mentioned, break down revenue/profit by business segments, geographies, or product lines. 2-3 sentences per segment.]

## Business Updates & Developments

### Operational Updates
[3-5 bullet points on capacity, production, efficiency improvements]

### New Initiatives
[Products launched, markets entered, partnerships signed]

### Order Book / Pipeline
[Current order book size, key wins, pipeline visibility]

## Management Commentary & Outlook

### Key Statements
> "[Direct quote 1 from management - most important statement]"

> "[Direct quote 2 - on future outlook]"

### Guidance for Next Quarter/Year
- Revenue guidance: [specific target if mentioned]
- Margin guidance: [target]
- Capex plans: [amount and purpose]
- Other commitments: [any specific promises made]

### Management Tone
[1-2 sentences on whether management sounded confident, cautious, optimistic, defensive]

## Risks & Challenges Discussed

- **[Risk 1]**: [Detailed explanation of the challenge and management's mitigation plan]
- **[Risk 2]**: [Explanation]
- **[Risk 3]**: [Explanation]

## Analyst Q&A - Key Discussions

### Question 1: [Topic]
**Q**: [Full question from analyst]
**A**: [Management's response - capture the key points]

### Question 2: [Topic]  
**Q**: [Question]
**A**: [Response]

### Question 3: [Topic]
**Q**: [Question]
**A**: [Response]

## Investment Implications

### Positives
- [Bullish point 1 with reasoning]
- [Bullish point 2]
- [Bullish point 3]

### Concerns
- [Bearish point 1 with reasoning]
- [Bearish point 2]

### Key Metrics to Watch
- [Metric 1 and why it matters]
- [Metric 2]

## Summary

[3-4 sentence executive summary of the call - what investors should know]

---
Analyze the transcript thoroughly. Extract specific numbers, quotes, and insights.
Start your response with "## Financial Performance"."""

        # Increased content limit for deeper analysis
        max_content = 25000
        truncated_content = transcript_content[:max_content]

        context = {
            "company": company_info.get("name", ""),
            "quarter": quarter,
            "transcript": truncated_content,
        }

        # Request more tokens for comprehensive analysis
        return llm.generate(prompt, context=context, max_tokens=8000)

    @timed()
    def analyze_concall_comparison(
        self,
        company_info: Dict[str, Any],
        latest_transcript: str,
        latest_quarter: str,
        previous_transcript: str,
        previous_quarter: str,
        provider: str = None
    ) -> str:
        """
        Compare two consecutive earnings calls to track promises vs achievements.

        Args:
            company_info: Basic company information.
            latest_transcript: Latest quarter's transcript content.
            latest_quarter: Latest quarter identifier.
            previous_transcript: Previous quarter's transcript content.
            previous_quarter: Previous quarter identifier.
            provider: LLM provider to use.

        Returns:
            Comparison analysis showing promises made vs achieved.
        """
        llm = self.llm_factory.create(provider)

        prompt = f"""You are comparing TWO earnings calls to evaluate management execution.
Previous: {previous_quarter} | Latest: {latest_quarter}

Provide a comprehensive analysis tracking what was promised vs what was delivered.

## Executive Summary

[3-4 sentences summarizing whether management delivered on promises and overall execution quality]

## Promises vs Achievements Scorecard

| What Management Promised ({previous_quarter}) | What Actually Happened ({latest_quarter}) | Verdict |
|-----------------------------------------------|-------------------------------------------|---------|
| [Specific commitment with numbers if available] | [Actual outcome with numbers] | ✅ Delivered / ⚠️ Partial / ❌ Missed |
| [Promise 2] | [Outcome 2] | [Verdict] |
| [Promise 3] | [Outcome 3] | [Verdict] |
| [Promise 4] | [Outcome 4] | [Verdict] |
| [Promise 5] | [Outcome 5] | [Verdict] |

**Delivery Score**: [X out of Y promises met] ([percentage]%)

## Financial Performance: Guidance vs Actual

| Metric | {previous_quarter} Guidance | {latest_quarter} Actual | Variance | Assessment |
|--------|----------------------------|------------------------|----------|------------|
| Revenue | [guided amount] | [actual] | [+/- %] | [Beat/Met/Missed] |
| EBITDA Margin | [guided %] | [actual %] | [bps change] | [Assessment] |
| Net Profit | [guided] | [actual] | [+/- %] | [Assessment] |
| Volume/Capacity | [guided] | [actual] | [variance] | [Assessment] |

### Commentary
[2-3 sentences explaining the variances - what drove beats or misses]

## Strategic Initiatives Tracker

### Initiative 1: [Name]
- **{previous_quarter} Plan**: [What they said they would do]
- **{latest_quarter} Progress**: [What actually happened]
- **Status**: [On Track / Delayed / Ahead / Cancelled]

### Initiative 2: [Name]
- **{previous_quarter} Plan**: [Plan]
- **{latest_quarter} Progress**: [Progress]
- **Status**: [Status]

### Initiative 3: [Name]
- **{previous_quarter} Plan**: [Plan]
- **{latest_quarter} Progress**: [Progress]
- **Status**: [Status]

## Changes in Management Narrative

### Tone Shift
[How has management's tone changed between the two calls? More confident? More cautious? Any notable changes in language?]

### New Themes Introduced
- [New topic/focus area in latest call that wasn't in previous]
- [Another new theme]

### Topics No Longer Discussed
- [What was prominent in previous call but absent now - could be concerning]

## Updated Guidance & New Commitments

### New Targets for Next Quarter
| Metric | New Guidance | Previous Guidance | Change |
|--------|--------------|-------------------|--------|
| Revenue | [new target] | [old target] | [raised/maintained/lowered] |
| Margins | [new target] | [old target] | [change] |

### New Strategic Commitments
- [New promise 1 with timeline]
- [New promise 2 with timeline]

## Management Credibility Assessment

### Track Record Score
**Overall Rating**: [High / Medium / Low]

| Criteria | Score (1-5) | Notes |
|----------|-------------|-------|
| Financial guidance accuracy | [X] | [brief note] |
| Strategic execution | [X] | [brief note] |
| Transparency about challenges | [X] | [brief note] |
| Consistency in messaging | [X] | [brief note] |

### Red Flags (if any)
- [Any concerning patterns, excuses, goal-post moving]

### Green Flags
- [Positive credibility indicators]

## Investment Implications

### What This Means for Investors
[3-4 sentences on how this execution track record should inform investment decisions]

### Key Questions for Next Quarter
1. [Question investors should watch for]
2. [Question 2]
3. [Question 3]

## Key Takeaways

1. **[Takeaway 1 Title]**: [Detailed explanation]
2. **[Takeaway 2 Title]**: [Detailed explanation]
3. **[Takeaway 3 Title]**: [Detailed explanation]
4. **[Takeaway 4 Title]**: [Detailed explanation]
5. **[Takeaway 5 Title]**: [Detailed explanation]

---
Analyze both transcripts carefully. Extract specific numbers, quotes, and compare them.
Start your response with "## Executive Summary"."""

        # Increased content for comprehensive comparison
        max_per_transcript = 15000
        latest_truncated = latest_transcript[:max_per_transcript]
        previous_truncated = previous_transcript[:max_per_transcript]

        context = {
            "company": company_info.get("name", ""),
            "latest_quarter": latest_quarter,
            "previous_quarter": previous_quarter,
            "latest_transcript": latest_truncated,
            "previous_transcript": previous_truncated,
        }

        # Request more tokens for comprehensive comparison
        return llm.generate(prompt, context=context, max_tokens=10000)

