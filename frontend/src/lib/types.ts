export type JobStatus = "Saved" | "Applied" | "OA" | "Interview" | "Offer" | "Rejected";

export interface User {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
}

export interface Job {
  id: number;
  user_id: number;
  company: string;
  role: string;
  location: string;
  employment_type: string;
  salary_range: string;
  job_url: string;
  status: JobStatus;
  position: number;
  description: string;
  applied_date: string | null;
  deadline: string | null;
  interview_date: string | null;
  recruiter_name: string;
  recruiter_email: string;
  next_action: string;
  notes: string;
  created_at: string;
  updated_at: string;
}

export interface PaginatedJobs {
  items: Job[];
  total: number;
  page: number;
  page_size: number;
}

export interface ApplicationEvent {
  id: number;
  job_id: number;
  event_type: string;
  from_status: string | null;
  to_status: string | null;
  summary: string;
  created_at: string;
}

export interface Reminder {
  id: number;
  job_id: number | null;
  title: string;
  reminder_type: string;
  due_at: string;
  is_completed: boolean;
  is_dismissed: boolean;
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

export interface Resume {
  id: number;
  title: string;
  filename: string;
  raw_text: string;
  extracted_skills: string[];
  created_at: string;
}

export interface MatchResult {
  id: number;
  resume_id: number;
  job_id: number | null;
  overall_score: number;
  semantic_similarity: number;
  skill_coverage: number;
  matched_skills: string[];
  missing_skills: string[];
  evidence: { skill: string; resume_snippet: string; jd_snippet: string }[];
  recommendations: string[];
  created_at: string;
}

export interface InterviewSession {
  id: number;
  job_id: number | null;
  resume_id: number | null;
  questions: { id: string; category: string; question: string; rubric: string[] }[];
  evaluations: {
    question_id: string;
    score: number;
    strengths: string[];
    improvements: string[];
    rubric_hits: string[];
  }[];
  weak_areas: string[];
  created_at: string;
}

export interface AnalyticsDashboard {
  date_range_days: number;
  total_applications: number;
  interviews_scheduled: number;
  offers_received: number;
  response_rate: number;
  status_breakdown: Record<string, number>;
  interview_conversion_rate: number;
  application_success_rate: number;
  top_missing_skills: { skill: string; count: number }[];
  weekly_activity: { week: string; applications: number }[];
}
