import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { NativeModules } from 'react-native';
import {
  AiProfile,
  ApiEnvelope,
  Course,
  HomeStudyDashboard,
  LeaderboardEntry,
  Lesson,
  LessonExercise,
  LessonMaterial,
  StudyStatus,
  TeacherApplication,
  TeacherJob,
  User,
} from '../types';

const API_BASE_URL_KEY = 'api_base_url';
const AUTH_TOKEN_KEY = 'mobile_auth_token';

export function getDetectedExpoHostUrl(): string | null {
  try {
    const scriptURL: string | undefined = NativeModules?.SourceCode?.scriptURL;
    if (!scriptURL) return null;
    const match = scriptURL.match(/^https?:\/\/([^/:]+)(?::\d+)?\//i);
    if (!match || !match[1]) return null;
    const host = match[1].trim();
    if (!host || host === 'localhost' || host === '127.0.0.1' || host.endsWith('.exp.direct')) {
      return null;
    }
    return `http://${host}:5000`;
  } catch {
    return null;
  }
}

const DEFAULT_BASE_URL = process.env.EXPO_PUBLIC_API_BASE_URL || 'http://192.168.209.195:5000';
let runtimeBaseUrl = DEFAULT_BASE_URL;
let runtimeAuthToken: string | null = null;

export async function initializeApiBaseUrl() {
  const [storedUrl, storedToken] = await Promise.all([
    AsyncStorage.getItem(API_BASE_URL_KEY),
    AsyncStorage.getItem(AUTH_TOKEN_KEY),
  ]);
  if (storedUrl && storedUrl.trim()) {
    runtimeBaseUrl = storedUrl.trim();
  } else {
    const detected = getDetectedExpoHostUrl();
    if (detected) runtimeBaseUrl = detected;
  }
  if (storedToken && storedToken.trim()) {
    runtimeAuthToken = storedToken.trim();
  }
}

export function getApiBaseUrl() {
  return runtimeBaseUrl;
}

export async function setApiBaseUrl(nextUrl: string) {
  runtimeBaseUrl = nextUrl.trim().replace(/\/+$/, '');
  await AsyncStorage.setItem(API_BASE_URL_KEY, runtimeBaseUrl);
}

export async function setAuthToken(token: string | null) {
  runtimeAuthToken = token;
  if (token) {
    await AsyncStorage.setItem(AUTH_TOKEN_KEY, token);
  } else {
    await AsyncStorage.removeItem(AUTH_TOKEN_KEY);
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<ApiEnvelope<T>> {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 12000);
  try {
    const headers: Record<string, string> = {
      ...((options?.headers as Record<string, string>) || {}),
    };
    if (runtimeAuthToken && !headers.Authorization) {
      headers.Authorization = `Bearer ${runtimeAuthToken}`;
    }
    const resp = await fetch(`${runtimeBaseUrl}${path}`, {
      credentials: 'include',
      ...options,
      headers,
      signal: controller.signal,
    });
    const text = await resp.text();
    try {
      return JSON.parse(text);
    } catch {
      return {
        success: false,
        message: `Máy chủ trả về phản hồi không hợp lệ (HTTP ${resp.status}).`,
        error_code: 'INVALID_JSON',
      };
    }
  } catch {
    return {
      success: false,
      message: `Không kết nối được server API (${runtimeBaseUrl}). Kiểm tra Wi-Fi chung mạng và tường lửa cổng 5000.`,
      data: undefined,
      error_code: 'NETWORK_ERROR',
    };
  } finally {
    clearTimeout(timeout);
  }
}

export const api = {
  login(email: string, password: string) {
    const body = new URLSearchParams({ email, password }).toString();
    return request<{ user: User; token?: string }>('/api/mobile/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    });
  },
  register(name: string, email: string, password: string) {
    const body = new URLSearchParams({ name, email, password }).toString();
    return request<{ user: User; token?: string }>('/api/mobile/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    });
  },
  me() {
    return request<{ user: User }>('/api/mobile/auth/me');
  },
  logout() {
    return request<null>('/api/mobile/auth/logout', { method: 'POST' });
  },
  courses(sort = 'priority') {
    return request<{ courses: Course[] }>(`/api/mobile/courses?sort=${encodeURIComponent(sort)}`);
  },
  courseDetail(courseId: number) {
    return request<{ course: Course; lessons: Lesson[] }>(`/api/mobile/courses/${courseId}`);
  },
  enroll(courseId: number) {
    return request<{ first_lesson_id?: number }>(`/api/mobile/courses/${courseId}/enroll`, { method: 'POST' });
  },
  toggleCourseInterest(courseId: number) {
    return request<{ interested: boolean; interest_count: number }>(`/api/courses/${courseId}/interest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ type: 'bookmark' }),
    }) as Promise<any>;
  },
  selectProgram(programId: number) {
    return request<null>(`/api/programs/select/${programId}`, { method: 'POST' });
  },
  lessonDetail(lessonId: number) {
    return request<{
      lesson: Lesson;
      materials: LessonMaterial[];
      exercises: LessonExercise[];
      all_lessons: Lesson[];
      study_status?: StudyStatus;
      monitoring?: { focus_score: number; total_study_minutes: number; status_label: string };
      saved_note?: string;
      completed_lesson_ids?: number[];
    }>(`/api/mobile/lessons/${lessonId}`);
  },
  trackLessonStudy(lessonId: number, payload: { material_id?: number; video_watched?: boolean; video_progress_pct?: number; watch_seconds?: number }) {
    return request<{ study_status: StudyStatus }>(`/api/mobile/lessons/${lessonId}/track-study`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  },
  submitQuiz(lessonId: number, answers: Record<string, string>, elapsedSeconds?: number) {
    const params: Record<string, string> = {
      lesson_id: String(lessonId),
      answers_json: JSON.stringify(answers),
    };
    if (elapsedSeconds !== undefined) {
      params.elapsed_seconds = String(elapsedSeconds);
    }
    const body = new URLSearchParams(params).toString();
    return request<any>('/submit-lesson-quiz', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    });
  },
  markLessonComplete(lessonId: number) {
    const body = new URLSearchParams({ lesson_id: String(lessonId) }).toString();
    return request<any>('/mark-lesson-complete', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    }) as Promise<ApiEnvelope<any> & { progress_pct?: number }>;
  },
  monitoringHeartbeat(lessonId: number, durationSeconds = 20) {
    return request<{ focus_score: number; total_study_minutes: number; status_label: string }>('/api/monitoring/heartbeat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ lesson_id: lessonId, duration_seconds: durationSeconds }),
    });
  },
  monitoringEvent(lessonId: number, eventType: string, details: string) {
    return request<{ focus_score: number; status_label: string }>('/api/monitoring/event', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ lesson_id: lessonId, event_type: eventType, details }),
    });
  },
  saveLessonNote(lessonId: number, content: string) {
    return request<null>(`/api/lesson/${lessonId}/note`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content }),
    });
  },
  leaderboard(sort = 'total_score') {
    return request<{ leaderboard: LeaderboardEntry[]; sort_by: string }>(`/api/mobile/leaderboard?sort=${encodeURIComponent(sort)}`);
  },
  upgradeRank() {
    return request<any>('/api/mobile/student/upgrade-rank', { method: 'POST' });
  },
  homeStudy() {
    return request<{ home_study: HomeStudyDashboard }>('/api/mobile/home-study');
  },
  saveHomeSettings(dailyGoalMinutes: number, preferredStudyTime: string, homeReminderEnabled: boolean) {
    return request<HomeStudyDashboard>('/api/home-study/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        daily_goal_minutes: dailyGoalMinutes,
        preferred_study_time: preferredStudyTime,
        home_reminder_enabled: homeReminderEnabled ? 1 : 0,
      }),
    });
  },
  addHomeTask(title: string) {
    return request<HomeStudyDashboard>('/api/home-study/task', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title }),
    });
  },
  logHomeSession(title: string, studyMinutes = 30, taskId?: number) {
    return request<any>('/api/home-study/session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, study_minutes: studyMinutes, task_id: taskId || null }),
    });
  },
  makeupStudy(title = 'Học bù cải thiện cảnh báo AI', studyMinutes = 20) {
    return request<any>('/api/ai/makeup-study', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, study_minutes: studyMinutes }),
    });
  },
  submitCourseReview(courseId: number, reason: string) {
    return request<any>(`/api/courses/${courseId}/review-request`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason }),
    });
  },
  teacherJobs() {
    return request<{ jobs: TeacherJob[] }>('/api/mobile/teacher-jobs');
  },
  myTeacherApplications() {
    return request<{ applications: TeacherApplication[] }>('/api/mobile/my-teacher-applications');
  },
  aiProfile() {
    return request<{ profile: AiProfile }>('/api/mobile/ai-profile');
  },
  accountOverview() {
    return request<{
      user: User;
      enrolled_courses: Array<{
        id: number;
        title: string;
        level?: string;
        price?: number;
        instructor_name?: string;
        progress?: number;
        enrolled_at?: string;
        first_lesson_id?: number | null;
      }>;
      created_courses: Array<{
        id: number;
        title: string;
        status?: string;
        price?: number;
        total_students?: number;
      }>;
      wallet_txns: Array<{
        id: number;
        type: string;
        amount: number;
        description?: string;
        status?: string;
        created_at?: string;
      }>;
      notifications: Array<{
        id: number;
        title: string;
        message?: string;
        is_read: number;
        created_at?: string;
      }>;
      unread_notifications: number;
      warning_history: Array<{
        id?: number;
        course_title?: string;
        warning_level?: number;
        reason?: string;
        created_at?: string;
      }>;
    }>('/api/mobile/account/overview');
  },
  updateProfile(payload: { name: string; email: string; phone: string; bio: string }) {
    return request<{ name: string; email: string; phone: string; bio: string }>('/api/mobile/auth/profile', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  },
  changePassword(payload: { current_password: string; new_password: string; confirm_password: string }) {
    return request<null>('/api/mobile/auth/change-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  },
  walletDepositRequest(amount: number, bankName: string, transferContent: string) {
    const body = new URLSearchParams({
      amount: String(amount),
      bank_name: bankName,
      transfer_content: transferContent,
    }).toString();
    return request<null>('/wallet/deposit-request', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    });
  },
  walletWithdrawRequest(amount: number, bankInfo: string) {
    const body = new URLSearchParams({
      amount: String(amount),
      bank_info: bankInfo,
    }).toString();
    return request<null>('/wallet/withdraw-request', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body,
    });
  },
  markNotificationsRead() {
    return request<null>('/api/notifications/read', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({}),
    });
  },
  async applyTeacherJob(jobId: number, payload: { bio: string; experience_summary: string; contact_email: string; contact_phone: string }) {
    const form = new FormData();
    form.append('bio', payload.bio);
    form.append('experience_summary', payload.experience_summary);
    form.append('contact_email', payload.contact_email);
    form.append('contact_phone', payload.contact_phone);

    const cv = await DocumentPicker.getDocumentAsync({ type: ['application/pdf', 'application/msword'] });
    if (!cv.canceled && cv.assets.length > 0) {
      const file = cv.assets[0];
      form.append('cv_file', { uri: file.uri, name: file.name, type: file.mimeType || 'application/pdf' } as any);
    }
    const cert = await DocumentPicker.getDocumentAsync({ type: ['application/pdf', 'image/*'] });
    if (!cert.canceled && cert.assets.length > 0) {
      const file = cert.assets[0];
      form.append('certificate_file', { uri: file.uri, name: file.name, type: file.mimeType || 'application/pdf' } as any);
    }
    const image = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.8 });
    if (!image.canceled && image.assets.length > 0) {
      const file = image.assets[0];
      form.append('avatar_file', { uri: file.uri, name: file.fileName || 'avatar.jpg', type: file.mimeType || 'image/jpeg' } as any);
    }

    return request<null>(`/teacher-jobs/${jobId}/apply`, { method: 'POST', body: form as any });
  },
};
