/* ─── API Types matching Django backend ─────────────────────────────── */

// Users
export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  role: 'student' | 'instructor' | 'admin';
  avatar: string | null;
  bio: string;
  timezone: string;
  is_email_verified: boolean;
  date_joined: string;
  profile?: UserProfile;
  instructor_profile?: InstructorProfile;
}

export interface UserProfile {
  phone: string;
  website: string;
  linkedin_url: string;
  github_url: string;
  twitter_url: string;
  learning_goals: string;
  preferred_categories: string[];
  weekly_learning_goal_hours: number;
}

export interface InstructorProfile {
  headline: string;
  specializations: string[];
  total_students: number;
  total_courses: number;
  avg_rating: number;
  is_verified: boolean;
}

// Courses
export interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  icon: string;
  parent: number | null;
  subcategories: Category[];
  course_count: number;
}

export interface Course {
  id: number;
  slug: string;
  title: string;
  description: string;
  short_description: string;
  instructor: number;
  instructor_name?: string;
  instructor_info?: User;
  category: number;
  category_name?: string;
  category_info?: Category;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  language: string;
  thumbnail: string | null;
  promo_video_url: string;
  price: string;
  is_free: boolean;
  status: 'draft' | 'review' | 'published' | 'archived';
  is_featured: boolean;
  requirements: string[];
  what_youll_learn: string[];
  tags: string[];
  avg_rating: string;
  total_reviews: number;
  total_students: number;
  total_duration_minutes: number;
  section_count?: number;
  lesson_count?: number;
  sections?: Section[];
  is_enrolled?: boolean;
  created_at: string;
  updated_at?: string;
}

export interface Section {
  id: number;
  title: string;
  description: string;
  order: number;
  is_published: boolean;
  lessons: Lesson[];
}

export interface Lesson {
  id: number;
  slug: string;
  title: string;
  description: string;
  video_url: string | null;
  video_duration_seconds: number;
  order: number;
  is_free_preview: boolean;
  is_published: boolean;
  resources: Resource[];
  interactive_count?: number;
}

export interface Resource {
  name: string;
  url: string;
  type: string;
}

export interface Enrollment {
  id: number;
  course: number;
  course_info: Course;
  payment_type: 'subscription' | 'one_time' | 'free';
  is_active: boolean;
  enrolled_at: string;
}

export interface Review {
  id: number;
  user: number;
  user_name: string;
  course: number;
  rating: number;
  title: string;
  content: string;
  is_verified: boolean;
  helpful_count: number;
  created_at: string;
}

// Interactive
export interface InteractiveElement {
  id: number;
  lesson: number;
  element_type: 'quiz' | 'code_challenge' | 'pause_question' | 'poll';
  trigger_timestamp_seconds: number;
  title: string;
  description: string;
  order: number;
  is_required: boolean;
  points: number;
  quiz_questions?: QuizQuestion[];
  code_challenge?: CodeChallenge;
  pause_question?: PauseQuestion;
}

export interface QuizQuestion {
  id: number;
  question_text: string;
  question_type: 'multiple_choice' | 'true_false' | 'fill_blank' | 'multi_select';
  options: QuizOption[];
  correct_answer?: string | string[];
  explanation?: string;
  order: number;
}

export interface QuizOption {
  id: string;
  text: string;
}

export interface CodeChallenge {
  id: number;
  language: string;
  instructions: string;
  starter_code: string;
  test_cases: TestCase[];
  hints: string[];
  time_limit_seconds: number;
}

export interface TestCase {
  input: string;
  expected_output: string;
  is_hidden?: boolean;
}

export interface PauseQuestion {
  id: number;
  question_text: string;
  discussion_prompt: string;
}

// Progress
export interface CourseProgress {
  id: number;
  course: number;
  course_title: string;
  course_slug: string;
  completed_lessons_count: number;
  total_lessons_count: number;
  completion_percentage: string;
  is_completed: boolean;
  completed_at: string | null;
  started_at: string;
  last_activity_at: string;
}

export interface LessonProgress {
  id: number;
  lesson: number;
  lesson_title: string;
  watch_position_seconds: number;
  total_watch_time_seconds: number;
  is_completed: boolean;
  completed_at: string | null;
  last_watched_at: string;
}

export interface LearningStreak {
  current_streak_days: number;
  longest_streak_days: number;
  last_activity_date: string | null;
}

export interface LearningStats {
  total_courses_enrolled: number;
  total_courses_completed: number;
  total_lessons_completed: number;
  total_watch_time_minutes: number;
  current_streak: number;
  longest_streak: number;
  achievements_count: number;
  total_points: number;
}

export interface Achievement {
  id: number;
  name: string;
  slug: string;
  description: string;
  icon: string;
  criteria_type: string;
  criteria_value: number;
}

export interface UserAchievement {
  id: number;
  achievement: Achievement;
  earned_at: string;
}

// Payments
export interface SubscriptionPlan {
  id: number;
  name: string;
  slug: string;
  description: string;
  price_monthly: string;
  price_annual: string;
  features: string[];
  max_courses: number;
  trial_days: number;
}

export interface UserSubscription {
  id: number;
  plan: number;
  plan_info: SubscriptionPlan;
  status: 'active' | 'cancelled' | 'past_due' | 'trialing' | 'expired';
  billing_interval: 'monthly' | 'annual';
  current_period_start: string;
  current_period_end: string;
  cancel_at_period_end: boolean;
  trial_end: string | null;
  is_active_subscription: boolean;
}

// Certificates
export interface Certificate {
  id: number;
  certificate_number: string;
  course: number;
  course_title: string;
  student_name: string;
  instructor_name: string;
  completion_date: string;
  quiz_average_score: string;
  issued_at: string;
  pdf_url: string;
  verification_url: string;
  is_valid: boolean;
}

// API Response wrappers
export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ApiError {
  success: false;
  status_code: number;
  errors: Record<string, string | string[]>;
}
