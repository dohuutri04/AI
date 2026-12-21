export type ApiEnvelope<T> = {
  success: boolean;
  message?: string;
  data?: T;
  error_code?: string;
};

export type User = {
  id: number;
  name: string;
  email: string;
  phone?: string;
  bio?: string;
  wallet_balance?: number;
  student_rank?: string;
};

export type CoursePrerequisite = {
  prerequisite_course_id: number;
  prereq_title: string;
  is_mandatory: number;
};

export type CourseReviewRequest = {
  id: number;
  course_id: number;
  course_title?: string;
  status: 'awaiting_appeal' | 'pending' | 'approved' | 'rejected' | 're_enrolled';
  cancel_reason?: string;
  student_reason?: string;
  reviewer_note?: string;
  reviewer_name?: string;
  previous_progress?: number;
};

export type Course = {
  id: number;
  title: string;
  description?: string;
  price?: number;
  instructor_name?: string;
  category_name?: string;
  level?: string;
  total_lessons?: number;
  total_students?: number;
  rating?: number;
  interest_count?: number;
  is_enrolled?: boolean;
  progress?: number;
  is_bookmarked?: boolean;
  prerequisites?: CoursePrerequisite[];
  review_request?: CourseReviewRequest | null;
};

export type Lesson = {
  id: number;
  title: string;
  course_id: number;
  duration_minutes?: number;
  video_url?: string;
  is_free?: number;
};

export type LessonMaterial = {
  id: number;
  lesson_id: number;
  title: string;
  content?: string;
  material_type?: string;
  order_num?: number;
};

export type LessonExercise = {
  id: number;
  lesson_id: number;
  question: string;
  option_a?: string;
  option_b?: string;
  option_c?: string;
  option_d?: string;
  correct_answer?: string;
  explanation?: string;
};

export type StudyStatus = {
  lesson_id: number;
  has_video: boolean;
  video_watched: boolean;
  video_progress_pct?: number;
  watch_seconds?: number;
  video_ok: boolean;
  total_materials: number;
  viewed_material_ids?: number[];
  viewed_materials_count: number;
  materials_ok: boolean;
  can_take_quiz: boolean;
};

export type LeaderboardEntry = {
  position: number;
  user_id: number;
  name: string;
  rank_key?: string;
  rank_name: string;
  rank_badge: string;
  rank_color?: string;
  xp: number;
  reliability_score: number;
  quality_score: number;
  completed_courses: number;
  lessons_done?: number;
  total_score: number;
  is_blocked?: boolean;
};

export type TeacherJob = {
  id: number;
  course_id: number;
  course_title?: string;
  title: string;
  description: string;
  requirements?: string;
  status?: string;
  owner_name?: string;
};

export type TeacherApplication = {
  id: number;
  job_title: string;
  course_title: string;
  owner_name: string;
  status: 'pending' | 'shortlisted' | 'accepted' | 'rejected';
  review_note?: string;
  created_at?: string;
  reviewed_at?: string;
};

export type HomeStudyDashboard = {
  settings: {
    daily_goal_minutes: number;
    preferred_study_time: string;
    home_reminder_enabled: number;
    home_streak: number;
    last_home_study_date?: string | null;
  };
  today_minutes: number;
  today_goal_pct: number;
  tasks: Array<{
    id: number;
    title: string;
    is_completed: number;
    study_minutes: number;
  }>;
  homework_lessons: Array<{
    course_id: number;
    course_title: string;
    lesson_id: number;
    lesson_title: string;
    duration_minutes?: number;
  }>;
  synced_notes: Array<{
    lesson_id: number;
    lesson_title: string;
    course_title: string;
    content: string;
    updated_at?: string;
  }>;
};

export type AiProfile = {
  segment: string;
  avg_progress: number;
  completed_count?: number;
  risk_level: 'low' | 'medium' | 'high';
  risk_score: number;
  inactivity_days?: number;
  next_steps: string[];
  coach_message?: string;
  reminder?: { level?: string; title: string; message: string };
  next_lessons?: Array<{ lesson_id: number; lesson_title: string; course_title: string; progress: number }>;
  rank_info?: {
    xp: number;
    completed_courses: number;
    can_upgrade: boolean;
    progress_to_next_pct: number;
    current_rank: { key: string; name: string; badge: string; color?: string };
    next_rank?: { key: string; name: string; badge: string; min_xp: number; min_courses: number; min_reliability: number } | null;
    all_ranks?: Array<{ key: string; name: string; badge: string; min_xp: number; min_courses: number }>;
  };
  evaluation?: {
    reliability_score: number;
    quality_score: number;
    overall_score?: number;
    tier_label: string;
    avg_quiz_score?: number;
    pass_rate?: number;
  };
  monitoring?: {
    focus_score: number;
    total_study_minutes: number;
    tab_switch_count?: number;
    status: string;
    status_label: string;
  };
  inactivity_status?: {
    warnings: number;
    is_blocked: boolean;
    blocked_reason?: string;
    notifications?: Array<{ id: number; notif_type: string; title: string; message: string; warning_step: number }>;
  };
  cancelled_courses?: CourseReviewRequest[];
  rejected_courses?: CourseReviewRequest[];
  roadmap?: {
    all_courses_completed: boolean;
    current_program_completed?: boolean;
    active_program?: {
      id: number;
      title: string;
      badge_icon: string;
      progress_pct: number;
      completed_courses: number;
      total_courses: number;
    } | null;
    required_subjects: Array<{
      id: number;
      title: string;
      roadmap_order: number;
      can_learn_now: boolean;
      is_enrolled?: boolean;
      progress?: number;
      total_students?: number;
      interest_count?: number;
      priority_score?: number;
      priority_reason: string;
      unmet_mandatory?: Array<{ prerequisite_course_id: number; prereq_title: string }>;
    }>;
    alternative_programs: Array<{
      id: number;
      title: string;
      badge_icon?: string;
      description?: string;
      career_outcome?: string;
      total_courses?: number;
      completed_courses?: number;
      progress_pct: number;
    }>;
    external_next_programs?: Array<{
      id: string;
      title: string;
      badge_icon: string;
      career_outcome: string;
      description: string;
    }>;
  };
  home_study?: {
    today_minutes: number;
    today_goal_pct?: number;
    daily_goal_minutes: number;
    preferred_study_time?: string;
    home_streak: number;
    pending_homework_count: number;
  };
};
