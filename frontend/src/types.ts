export type Department = 'Water' | 'Roads' | 'Electricity' | 'Sanitation' | 'Health' | 'Police';
export type Urgency = 'Critical' | 'High' | 'Medium' | 'Low';
export type PetitionStatus = 'Submitted' | 'Under Review' | 'Assigned' | 'In Progress' | 'Resolved' | 'Rejected';

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'citizen' | 'clerk' | 'admin';
  department?: string | null;
}

export interface DuplicateMatch {
  petition_id: string;
  summary: string;
  location: string;
  department: string;
  status: string;
  raw_similarity: number;
  adjusted_score: number;
  same_location: boolean;
  same_department: boolean;
}

export interface ActionHistoryItem {
  id: number;
  actor_email: string;
  actor_role: string;
  action_type: string;
  old_value?: string | null;
  new_value?: string | null;
  note?: string | null;
  created_at: string;
}

export interface NotificationItem {
  id: number;
  channel: string;
  message: string;
  created_at: string;
}

export interface PetitionCitizenTrack {
  petition_id: string;
  original_text: string;
  detected_language: string;
  language_name: string;
  language_confidence: number;
  is_supported_language: boolean;
  location: string;
  predicted_department: Department;
  department_confidence: number;
  assigned_department: Department;
  predicted_urgency: Urgency;
  final_urgency: Urgency;
  urgency_reason: string;
  summary: string;
  status: PetitionStatus;
  assigned_officer?: string | null;
  needs_human_review: boolean;
  review_reasons: string[];
  model_mode: string;
  duplicates: DuplicateMatch[];
  actions: ActionHistoryItem[];
  notifications: NotificationItem[];
  created_at: string;
  updated_at: string;
}

export interface PetitionListItem {
  petition_id: string;
  summary: string;
  location: string;
  detected_language: string;
  language_name: string;
  predicted_department: Department;
  department_confidence: number;
  assigned_department: Department;
  predicted_urgency: Urgency;
  final_urgency: Urgency;
  status: PetitionStatus;
  needs_human_review: boolean;
  duplicate_count: number;
  assigned_officer?: string | null;
  created_at: string;
}

export interface PetitionListResponse {
  items: PetitionListItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface PetitionDetail extends PetitionCitizenTrack {
  cleaned_text: string;
  department_probabilities: Record<string, number>;
  urgency_confidence: number;
  citizen_name?: string | null;
  citizen_contact?: string | null;
  duplicate_of_id?: string | null;
  lat?: number | null;
  lng?: number | null;
}

export interface AnalyticsOverview {
  kpis: {
    total: number;
    pending_review: number;
    critical_active: number;
    in_progress: number;
    resolved: number;
    ai_agreement_rate: number;
  };
  department_distribution: { name: string; count: number }[];
  urgency_distribution: { name: string; count: number }[];
  status_distribution: { name: string; count: number }[];
  language_distribution: { name: string; count: number }[];
  trends: { date: string; count: number }[];
  hotspots: {
    area: string;
    location: string;
    lat: number;
    lng: number;
    count: number;
    critical_count: number;
    top_department: string;
  }[];
}
