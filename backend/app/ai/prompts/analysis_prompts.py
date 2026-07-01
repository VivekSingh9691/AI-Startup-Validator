"""Prompt templates for each AI analysis module."""

from app.models.analysis import AnalysisType


def _startup_context(startup: dict) -> str:
    """Format startup data for prompt injection."""
    return f"""
Startup Name: {startup['name']}
Industry: {startup['industry']}
Target Audience: {startup['target_audience']}
Problem Statement: {startup['problem_statement']}
Solution: {startup['solution']}
Revenue Model: {startup['revenue_model']}
Funding Stage: {startup['funding_stage']}
Team Size: {startup['team_size']}
""".strip()


JSON_INSTRUCTION = """
Respond ONLY with valid JSON. No markdown, no code fences, no extra text.
Use this exact structure where applicable:
{
  "title": "string",
  "summary": "string (2-3 sentences)",
  "score": number or null,
  "content": { ... module-specific structured data ... }
}
"""


PROMPTS: dict[str, str] = {
    AnalysisType.COMPETITOR.value: """
You are an expert startup analyst. Analyze competitors for this startup.
Identify 5-8 direct and indirect competitors with strengths, weaknesses, and differentiation opportunities.
{context}
{json_instruction}
Content should include: competitors (array with name, description, strengths, weaknesses, market_share_estimate),
differentiation_strategy, competitive_advantages, threats.
""",
    AnalysisType.SWOT.value: """
Perform a comprehensive SWOT analysis for this startup.
{context}
{json_instruction}
Content should include: strengths (array), weaknesses (array), opportunities (array), threats (array),
priority_actions (array of 3-5 items).
""",
    AnalysisType.MARKET.value: """
Analyze the market opportunity for this startup.
{context}
{json_instruction}
Content should include: market_size (tam, sam, som with estimates), growth_rate, trends (array),
target_segments (array), market_timing, barriers_to_entry.
Include score 0-100 for market attractiveness.
""",
    AnalysisType.REVENUE_MODEL.value: """
Suggest optimized revenue models and monetization strategies.
{context}
{json_instruction}
Content should include: current_model_assessment, suggested_models (array with name, description, pros, cons),
pricing_recommendations, revenue_streams (array), projected_mrr_range.
""",
    AnalysisType.CUSTOMER_PERSONA.value: """
Create detailed customer personas for this startup.
{context}
{json_instruction}
Content should include: personas (array of 2-4 with name, demographics, pain_points, goals, behaviors, channels).
""",
    AnalysisType.GTM.value: """
Design a go-to-market strategy for this startup.
{context}
{json_instruction}
Content should include: launch_phases (array), channels (array with priority), messaging,
acquisition_tactics, timeline_months, budget_estimate_range, kpis (array).
""",
    AnalysisType.MVP_ROADMAP.value: """
Create an MVP roadmap for this startup.
{context}
{json_instruction}
Content should include: mvp_features (array with priority, effort, impact), phases (array),
tech_stack_suggestions, timeline_weeks, success_metrics (array).
""",
    AnalysisType.PRICING.value: """
Recommend a pricing strategy for this startup.
{context}
{json_instruction}
Content should include: pricing_model, tiers (array with name, price_range, features),
competitor_pricing_comparison, pricing_psychology_tips, recommended_price_point.
Include score 0-100 for pricing competitiveness.
""",
    AnalysisType.FUNDING.value: """
Suggest funding options and strategy for this startup.
{context}
{json_instruction}
Content should include: recommended_sources (array), funding_amount_range, use_of_funds (array),
investor_types (array), pitch_recommendations, timeline_to_raise.
""",
    AnalysisType.RISK.value: """
Perform a comprehensive risk analysis for this startup.
{context}
{json_instruction}
Content should include: risks (array with category, description, severity, likelihood, mitigation),
overall_risk_level, critical_risks (array).
Include score 0-100 where higher means lower risk (better).
""",
    AnalysisType.SCALING.value: """
Design a scaling strategy for this startup.
{context}
{json_instruction}
Content should include: scaling_phases (array), infrastructure_needs, team_growth_plan,
operational_challenges, automation_opportunities, international_expansion (if applicable).
""",
    AnalysisType.INVESTOR_READINESS.value: """
Evaluate investor readiness for this startup. Score 0-100.
{context}
{json_instruction}
Content should include: readiness_breakdown (team, product, market, traction, financials each 0-100),
strengths_for_investors (array), gaps_to_address (array), recommended_next_steps (array),
estimated_time_to_investor_ready.
The top-level score field MUST be the overall investor readiness score 0-100.
""",
}


def build_prompt(analysis_type: str, startup: dict) -> str:
    """Build the full prompt for a given analysis type."""
    template = PROMPTS.get(analysis_type)
    if not template:
        raise ValueError(f"Unknown analysis type: {analysis_type}")
    return template.format(
        context=_startup_context(startup),
        json_instruction=JSON_INSTRUCTION,
    ).strip()


ANALYSIS_TITLES: dict[str, str] = {
    AnalysisType.COMPETITOR.value: "Competitor Analysis",
    AnalysisType.SWOT.value: "SWOT Analysis",
    AnalysisType.MARKET.value: "Market Analysis",
    AnalysisType.REVENUE_MODEL.value: "Revenue Model Suggestions",
    AnalysisType.CUSTOMER_PERSONA.value: "Customer Persona",
    AnalysisType.GTM.value: "Go-To-Market Strategy",
    AnalysisType.MVP_ROADMAP.value: "MVP Roadmap",
    AnalysisType.PRICING.value: "Pricing Strategy",
    AnalysisType.FUNDING.value: "Funding Suggestions",
    AnalysisType.RISK.value: "Risk Analysis",
    AnalysisType.SCALING.value: "Scaling Strategy",
    AnalysisType.INVESTOR_READINESS.value: "Investor Readiness Score",
}
