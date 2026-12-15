import { RouteProp, useNavigation, useRoute } from '@react-navigation/native';
import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { useAppTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { api } from '../services/api';
import { Course, Lesson } from '../types';

export function CourseDetailScreen() {
  const route = useRoute<RouteProp<{ params: { courseId: number } }, 'params'>>();
  const nav = useNavigation<any>();
  const { theme } = useAppTheme();
  const [course, setCourse] = useState<Course | null>(null);
  const [lessons, setLessons] = useState<Lesson[]>([]);
  const [enrolled, setEnrolled] = useState(false);
  const [loading, setLoading] = useState(true);
  const [appealReason, setAppealReason] = useState('');
  const [submittingAppeal, setSubmittingAppeal] = useState(false);
  const { showToast } = useToast();

  const loadCourse = useCallback(() => {
    api.courseDetail(route.params.courseId).then((res) => {
      if (res.success && res.data) {
        setCourse(res.data.course);
        setLessons(res.data.lessons);
        setEnrolled(Boolean(res.data.course?.is_enrolled));
        if (res.data.course?.review_request?.student_reason) {
          setAppealReason(res.data.course.review_request.student_reason);
        }
      }
      setLoading(false);
    });
  }, [route.params.courseId]);

  useEffect(() => {
    loadCourse();
  }, [loadCourse]);

  async function onSubmitAppeal() {
    if (!course) return;
    const text = appealReason.trim();
    if (text.length < 5) {
      showToast('Vui lòng điền lý do rõ ràng (ít nhất 5 ký tự).', 'error');
      return;
    }
    setSubmittingAppeal(true);
    const res = await api.submitCourseReview(course.id, text);
    setSubmittingAppeal(false);
    showToast(res.message || (res.success ? 'Đã gửi xem xét!' : 'Không gửi được'), res.success ? 'success' : 'error');
    if (res.success) loadCourse();
  }

  async function onEnroll() {
    const res = await api.enroll(route.params.courseId);
    if (res.success) {
      setEnrolled(true);
      loadCourse();
    }
    showToast(res.message || (res.success ? 'Đăng ký thành công!' : 'Đăng ký thất bại'), res.success ? 'success' : 'error');
  }

  async function onToggleInterest() {
    if (!course) return;
    const res = await api.toggleCourseInterest(course.id);
    if (res?.success) {
      setCourse({ ...course, is_bookmarked: res.interested, interest_count: res.interest_count });
      showToast(res.message || 'Đã cập nhật quan tâm', 'success');
    }
  }

  function openLessonInLearning(lesson: Lesson) {
    const rr = course?.review_request;
    if (rr && (rr.status === 'awaiting_appeal' || rr.status === 'pending')) {
      showToast('Môn học đang bị hủy kết quả — vui lòng gửi xem xét cho giảng viên trước.', 'error');
      return;
    }
    if (!enrolled && !lesson.is_free) {
      showToast('Vui lòng đăng ký khóa học để mở khóa bài học này.', 'error');
      return;
    }
    nav.navigate('Main', {
      screen: 'Learning',
      params: { courseId: course?.id, lessonId: lesson.id },
    });
  }

  if (loading) {
    return (
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: theme.bg }}>
        <ActivityIndicator size="large" color="#2563eb" />
      </View>
    );
  }
  if (!course) return <View style={{ flex: 1, backgroundColor: theme.bg }} />;

  return (
    <ScrollView contentContainerStyle={{ padding: 12, gap: 10 }} style={{ flex: 1, backgroundColor: theme.bg }}>
      <View style={{ backgroundColor: '#0f172a', padding: 14, borderRadius: 12 }}>
        <Text style={{ fontSize: 20, fontWeight: '800', color: '#fff' }}>{course.title}</Text>
        <Text style={{ color: '#cbd5e1', marginTop: 6 }}>{course.description}</Text>
        <Text style={{ color: '#e2e8f0', marginTop: 8, fontSize: 12 }}>
          Học phí: {Number(course.price || 0).toLocaleString()}₫ · Cấp độ: {course.level || 'beginner'} · 👥 {course.total_students || 0} HV
        </Text>
      </View>

      {course.review_request && (course.review_request.status === 'awaiting_appeal' || course.review_request.status === 'pending') ? (
        <View style={{ backgroundColor: '#fef2f2', borderColor: '#ef4444', borderWidth: 1, borderRadius: 12, padding: 12, gap: 8 }}>
          <Text style={{ color: '#991b1b', fontWeight: '800', fontSize: 15 }}>
            ⛔ Kết quả môn học bị hủy sau 3 lần nhắc
          </Text>
          <Text style={{ color: '#7f1d1d', fontSize: 13 }}>{course.review_request.cancel_reason}</Text>
          {course.review_request.status === 'pending' ? (
            <Text style={{ color: '#92400e', fontWeight: '700', fontSize: 12 }}>
              ⏳ Đã gửi lý do: "{course.review_request.student_reason}" — Đang chờ giảng viên duyệt.
            </Text>
          ) : null}
          <TextInput
            value={appealReason}
            onChangeText={setAppealReason}
            placeholder="Điền lý do gửi giảng viên xem xét để được học lại..."
            placeholderTextColor="#94a3b8"
            multiline
            style={{
              backgroundColor: '#fff',
              borderWidth: 1,
              borderColor: '#cbd5e1',
              borderRadius: 8,
              padding: 10,
              minHeight: 76,
              color: '#0f172a',
              textAlignVertical: 'top',
            }}
          />
          <Pressable
            onPress={onSubmitAppeal}
            disabled={submittingAppeal}
            style={{ backgroundColor: '#dc2626', paddingVertical: 10, borderRadius: 8, alignItems: 'center' }}
          >
            <Text style={{ color: '#fff', fontWeight: '700' }}>
              {submittingAppeal ? 'Đang gửi...' : course.review_request.status === 'pending' ? '📩 Cập nhật lý do xem xét' : '📩 Gửi xem xét cho giảng viên'}
            </Text>
          </Pressable>
        </View>
      ) : course.review_request?.status === 'rejected' ? (
        <View style={{ backgroundColor: '#fffbeb', borderColor: '#f59e0b', borderWidth: 1, borderRadius: 12, padding: 12, gap: 4 }}>
          <Text style={{ color: '#92400e', fontWeight: '800' }}>❌ Đơn xem xét không được duyệt</Text>
          <Text style={{ color: '#78350f', fontSize: 13 }}>
            Bạn buộc phải bấm "Đăng ký lại khóa học" bên dưới để học lại từ đầu môn này.
          </Text>
        </View>
      ) : course.review_request?.status === 'approved' ? (
        <View style={{ backgroundColor: '#f0fdf4', borderColor: '#22c55e', borderWidth: 1, borderRadius: 12, padding: 10 }}>
          <Text style={{ color: '#166534', fontWeight: '700' }}>
            ✅ Giảng viên đã duyệt cho bạn học lại môn học này!
          </Text>
        </View>
      ) : null}

      {course.prerequisites && course.prerequisites.length > 0 ? (
        <View style={{ backgroundColor: '#fffbeb', borderColor: '#fde68a', borderWidth: 1, borderRadius: 10, padding: 10 }}>
          <Text style={{ color: '#92400e', fontWeight: '700' }}>📌 Môn học tiên quyết nên học trước:</Text>
          {course.prerequisites.map((p) => (
            <Text key={p.prerequisite_course_id} style={{ color: '#78350f', marginTop: 3 }}>
              • {p.prereq_title} ({p.is_mandatory ? 'Bắt buộc' : 'Khuyến nghị'})
            </Text>
          ))}
        </View>
      ) : null}

      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Pressable
          onPress={onEnroll}
          disabled={enrolled}
          style={{ flex: 1, backgroundColor: enrolled ? '#0f766e' : '#16a34a', padding: 12, borderRadius: 8 }}
        >
          <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>
            {enrolled ? `✓ Đã đăng ký (${course.progress || 0}%)` : 'Đăng ký khóa học'}
          </Text>
        </Pressable>
        <Pressable
          onPress={onToggleInterest}
          style={{
            paddingHorizontal: 14,
            justifyContent: 'center',
            borderRadius: 8,
            borderWidth: 1,
            borderColor: course.is_bookmarked ? '#fca5a5' : theme.border,
            backgroundColor: course.is_bookmarked ? '#fef2f2' : theme.card,
          }}
        >
          <Text style={{ fontWeight: '700', color: course.is_bookmarked ? '#dc2626' : theme.text }}>
            {course.is_bookmarked ? '❤️' : '🤍'} {course.interest_count || 0}
          </Text>
        </Pressable>
      </View>

      <Text style={{ marginTop: 6, fontWeight: '800', fontSize: 16, color: theme.text }}>
        Danh sách bài học ({lessons.length})
      </Text>
      {lessons.map((lesson, idx) => (
        <Pressable
          key={lesson.id}
          onPress={() => openLessonInLearning(lesson)}
          style={{
            borderWidth: 1,
            borderColor: theme.border,
            borderRadius: 10,
            padding: 12,
            backgroundColor: theme.card,
            flexDirection: 'row',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: '700', color: theme.text }}>
              {idx + 1}. {lesson.title}
            </Text>
            <Text style={{ color: theme.subtext, marginTop: 4, fontSize: 12 }}>
              ⏱ {lesson.duration_minutes || 0} phút {lesson.is_free ? '· 🆓 Miễn phí' : ''}
            </Text>
          </View>
          <Text style={{ color: enrolled || lesson.is_free ? '#2563eb' : theme.subtext, fontWeight: '700' }}>
            {enrolled || lesson.is_free ? 'Học ▶' : '🔒'}
          </Text>
        </Pressable>
      ))}
    </ScrollView>
  );
}
