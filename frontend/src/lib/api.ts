/* ─── API client for Django backend ─────────────────────────────────── */

import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

// Attach JWT token to requests
api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Auto-refresh expired tokens
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      try {
        const refresh = localStorage.getItem('refresh_token');
        if (refresh) {
          const res = await axios.post(`${API_BASE}/auth/token/refresh/`, {
            refresh,
          });
          localStorage.setItem('access_token', res.data.access);
          if (res.data.refresh) {
            localStorage.setItem('refresh_token', res.data.refresh);
          }
          original.headers.Authorization = `Bearer ${res.data.access}`;
          return api(original);
        }
      } catch {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        if (typeof window !== 'undefined') {
          window.location.href = '/login';
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;

/* ─── Auth ───────────────────────────────────────────────────────────── */
export const authApi = {
  register: (data: { email: string; password1: string; password2: string; first_name: string; last_name: string; role?: string }) =>
    api.post('/auth/register/', data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login/', data),
  logout: () => api.post('/auth/logout/'),
  refreshToken: (refresh: string) =>
    api.post('/auth/token/refresh/', { refresh }),
};

/* ─── Users ──────────────────────────────────────────────────────────── */
export const usersApi = {
  getMe: () => api.get('/users/me/'),
  updateMe: (data: Record<string, unknown>) => api.patch('/users/me/', data),
  changePassword: (data: { old_password: string; new_password: string }) =>
    api.post('/users/me/password/', data),
  getUser: (id: number) => api.get(`/users/${id}/`),
  getInstructors: () => api.get('/users/instructors/'),
};

/* ─── Courses ────────────────────────────────────────────────────────── */
export const coursesApi = {
  list: (params?: Record<string, string | number>) =>
    api.get('/courses/', { params }),
  getBySlug: (slug: string) => api.get(`/courses/${slug}/`),
  create: (data: Record<string, unknown>) => api.post('/courses/', data),
  update: (slug: string, data: Record<string, unknown>) =>
    api.patch(`/courses/${slug}/`, data),
  enroll: (slug: string) => api.post(`/courses/${slug}/enroll/`),
  unenroll: (slug: string) => api.post(`/courses/${slug}/unenroll/`),
  publish: (slug: string) => api.post(`/courses/${slug}/publish/`),
  getCategories: () => api.get('/courses/categories/'),
  getMyEnrollments: () => api.get('/courses/my/enrollments/'),
  getMyTeaching: () => api.get('/courses/my/teaching/'),
  getReviews: (slug: string) => api.get(`/courses/${slug}/reviews/`),
  createReview: (slug: string, data: { rating: number; title?: string; content?: string }) =>
    api.post(`/courses/${slug}/reviews/`, data),
};

/* ─── Interactive ────────────────────────────────────────────────────── */
export const interactiveApi = {
  getLessonElements: (lessonId: number) =>
    api.get(`/interactive/lessons/${lessonId}/elements/`),
  getMyResponses: (lessonId: number) =>
    api.get(`/interactive/lessons/${lessonId}/my-responses/`),
  submitQuiz: (elementId: number, data: { question_id: number; answer: string | string[]; time_spent_seconds?: number }) =>
    api.post(`/interactive/elements/${elementId}/submit/quiz/`, data),
  submitCode: (elementId: number, data: { code: string; language: string; time_spent_seconds?: number }) =>
    api.post(`/interactive/elements/${elementId}/submit/code/`, data),
  submitPause: (elementId: number, data: { reflection: string; time_spent_seconds?: number }) =>
    api.post(`/interactive/elements/${elementId}/submit/pause/`, data),
};

/* ─── Progress ───────────────────────────────────────────────────────── */
export const progressApi = {
  getStats: () => api.get('/progress/stats/'),
  getStreak: () => api.get('/progress/streak/'),
  getAchievements: () => api.get('/progress/achievements/'),
  getCourseProgress: () => api.get('/progress/courses/'),
  getCourseDetail: (courseId: number) => api.get(`/progress/courses/${courseId}/`),
  getLessonProgress: (courseId: number) => api.get(`/progress/courses/${courseId}/lessons/`),
  updateWatchPosition: (data: { lesson_id: number; position_seconds: number; total_duration_seconds?: number }) =>
    api.post('/progress/watch/', data),
  markLessonComplete: (lessonId: number) =>
    api.post(`/progress/lessons/${lessonId}/complete/`),
};

/* ─── Payments ───────────────────────────────────────────────────────── */
export const paymentsApi = {
  getPlans: () => api.get('/payments/plans/'),
  getMySubscription: () => api.get('/payments/subscription/'),
  createCheckout: (data: { plan_slug?: string; billing_interval?: string; course_id?: number }) =>
    api.post('/payments/checkout/', data),
  getBillingPortal: () => api.post('/payments/billing-portal/'),
  getPaymentHistory: () => api.get('/payments/history/'),
};

/* ─── Certificates ───────────────────────────────────────────────────── */
export const certificatesApi = {
  getMyCertificates: () => api.get('/certificates/'),
  generate: (courseId: number) => api.post(`/certificates/generate/${courseId}/`),
  verify: (certNumber: string) => api.get(`/certificates/verify/${certNumber}/`),
};
