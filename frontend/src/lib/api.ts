import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const api = axios.create({ baseURL: API_BASE });

/* ======================== TYPES ======================== */

export interface ColumnInfo {
  name: string;
  dtype: string;
  non_null: number;
  null_count: number;
  unique_count: number;
  sample_values: string[];
}

export interface Metadata {
  filename: string;
  row_count: number;
  column_count: number;
  columns: ColumnInfo[];
  party_name?: string;
}

export interface ColumnMapping {
  [column: string]: {
    category: string;
    confidence: number;
    reasoning: string;
    source: string;
  };
}

export interface AreaScore {
  area_name: string;
  row_count: number;
  support_score: number | null;
  sentiment_score: number | null;
  mobilization_score: number | null;
  org_strength_score: number | null;
  finance_score: number | null;
  political_health_index: number | null;
  health_label?: string;
}

export interface PoliticalScores {
  area_scores: AreaScore[];
  available_scores: string[];
  geo_column: string;
  total_areas: number;
  warnings: string[];
}

export interface PatternTag {
  area_name: string;
  name: string;
  type: string;
  severity: string;
  description: string;
  recommendation: string;
  icon: string;
}

export interface OpportunityItem {
  area_name: string;
  effort_required: number;
  gain_potential: number;
  quadrant: string;
}

export interface StrategicPatterns {
  area_tags: { [area: string]: PatternTag[] };
  all_risks: PatternTag[];
  all_opportunities: PatternTag[];
  opportunity_matrix: OpportunityItem[];
  total_risks: number;
  total_opportunities: number;
}

export interface TacticalRec {
  title: string;
  description: string;
  priority: string;
  target_zones: string[];
  expected_impact: string;
}

export interface Strategy {
  executive_summary: string;
  overall_health_assessment: string;
  risk_analysis: any[];
  opportunity_analysis: any[];
  tactical_recommendations: TacticalRec[];
  resource_allocation: any[];
  messaging_strategy: any[];
  source: string;
  scenario: string;
}

export interface AnalysisResults {
  session_id: string;
  metadata: Metadata;
  column_mapping: ColumnMapping;
  column_groups: { [category: string]: string[] };
  political_scores: PoliticalScores;
  strategic_patterns: StrategicPatterns;
  strategy: Strategy;
}

export interface SimulationComparison {
  area: string;
  phi_before: number;
  phi_after: number;
  change: number;
}

export interface SimulationResult {
  turnout_change_pct: number;
  original: AreaScore[];
  simulated: AreaScore[];
  comparison: SimulationComparison[];
}

/* ======================== API CALLS ======================== */

export const uploadFile = (file: File, partyName?: string) => {
  const formData = new FormData();
  formData.append('file', file);
  if (partyName) formData.append('party_name', partyName);
  return api.post<AnalysisResults>('/api/upload', formData);
};

export const uploadDemo = (partyName?: string) =>
  api.post<AnalysisResults>('/api/upload-demo', { party_name: partyName || '' });

export const analyzeScenario = (sessionId: string, scenario: string) =>
  api.post<{ strategy: Strategy; scenario: string }>('/api/scenario', {
    session_id: sessionId,
    scenario,
  });

export const simulate = (sessionId: string, turnoutChangePct: number) =>
  api.post<SimulationResult>('/api/simulate', {
    session_id: sessionId,
    turnout_change_pct: turnoutChangePct,
  });

export const getExportUrl = (sessionId: string, format: 'pdf' | 'ppt') =>
  `${API_BASE}/api/session/${sessionId}/export/${format}`;


