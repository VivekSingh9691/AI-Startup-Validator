export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_verified: boolean;
  avatar_url?: string;
  bio?: string;
  dark_mode: boolean;
  notifications_enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface UserProfile extends User {
  startup_count: number;
  report_count: number;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Startup {
  id: string;
  user_id: string;
  name: string;
  industry: string;
  target_audience: string;
  problem_statement: string;
  solution: string;
  revenue_model: string;
  funding_stage: string;
  team_size: number;
  status: string;
  investor_readiness_score?: number;
  created_at: string;
  updated_at: string;
}

export interface StartupListResponse {
  items: Startup[];
  total: number;
  page: number;
  page_size: number;
}

export interface Analysis {
  id: string;
  startup_id: string;
  analysis_type: string;
  title: string;
  summary?: string;
  content: Record<string, unknown>;
  score?: number;
  model_used?: string;
  created_at: string;
}

export interface Report {
  id: string;
  startup_id: string;
  title: string;
  description?: string;
  file_path?: string;
  file_size?: number;
  report_data: Record<string, unknown>;
  created_at: string;
}

export interface ReportListResponse {
  items: Report[];
  total: number;
  page: number;
  page_size: number;
}

export interface DashboardStats {
  total_startups: number;
  total_reports: number;
  total_analyses: number;
  average_investor_score: number | null;
  startups_by_industry: Record<string, number>;
  analyses_by_type: Record<string, number>;
  recent_activity: Array<{
    type: string;
    id: string;
    name: string;
    status: string;
    created_at: string;
  }>;
}

export type AnalysisType =
  | "competitor_analysis"
  | "swot_analysis"
  | "market_analysis"
  | "revenue_model_suggestions"
  | "customer_persona"
  | "go_to_market_strategy"
  | "mvp_roadmap"
  | "pricing_strategy"
  | "funding_suggestions"
  | "risk_analysis"
  | "scaling_strategy"
  | "investor_readiness_score";

export const ANALYSIS_MODULES: { type: AnalysisType; label: string; icon: string }[] = [
  { type: "competitor_analysis", label: "Competitor Analysis", icon: "Users" },
  { type: "swot_analysis", label: "SWOT Analysis", icon: "Grid" },
  { type: "market_analysis", label: "Market Analysis", icon: "TrendingUp" },
  { type: "revenue_model_suggestions", label: "Revenue Model", icon: "DollarSign" },
  { type: "customer_persona", label: "Customer Persona", icon: "UserCircle" },
  { type: "go_to_market_strategy", label: "Go-To-Market", icon: "Rocket" },
  { type: "mvp_roadmap", label: "MVP Roadmap", icon: "Map" },
  { type: "pricing_strategy", label: "Pricing Strategy", icon: "Tag" },
  { type: "funding_suggestions", label: "Funding Suggestions", icon: "PiggyBank" },
  { type: "risk_analysis", label: "Risk Analysis", icon: "AlertTriangle" },
  { type: "scaling_strategy", label: "Scaling Strategy", icon: "LineChart" },
  { type: "investor_readiness_score", label: "Investor Readiness", icon: "Award" },
];

export const FUNDING_STAGES = [
  { value: "pre_seed", label: "Pre-Seed" },
  { value: "seed", label: "Seed" },
  { value: "series_a", label: "Series A" },
  { value: "series_b", label: "Series B" },
  { value: "series_c", label: "Series C" },
  { value: "bootstrapped", label: "Bootstrapped" },
  { value: "revenue_funded", label: "Revenue Funded" },
];
