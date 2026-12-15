import { RouteProp, useRoute } from '@react-navigation/native';
import React, { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Alert, AppState, Linking, Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { useAppTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { api } from '../services/api';
import { Course, Lesson, LessonExercise, LessonMaterial, StudyStatus } from '../types';

export function LearningScreen() {
  const route = useRoute<RouteProp<{ params?: { courseId?: number; lessonId?: number } }, 'params'>>();
  const { theme } = useAppTheme();
  const { showToast } = useToast();

  const [courses, setCourses] = useState<Course[]>([]);
  const [selectedCourseId, setSelectedCourseId] = useState<number | null>(null);
  const [courseLessons, setCourseLessons] = useState<Lesson[]>([]);
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [materials, setMaterials] = useState<LessonMaterial[]>([]);
  const [exercises, setExercises] = useState<LessonExercise[]>([]);
  const [studyStatus, setStudyStatus] = useState<StudyStatus | null>(null);
  const [focusScore, setFocusScore] = useState<number>(100);
  const [completedIds, setCompletedIds] = useState<number[]>([]);

  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [quizResult, setQuizResult] = useState<any>(null);
  const [noteText, setNoteText] = useState('');
  const [loading, setLoading] = useState(true);
  const [expandedMatId, setExpandedMatId] = useState<number | null>(null);

  const quizStartRef = useRef<number>(Date.now());
  const lessonIdRef = useRef<number | null>(null);

  useEffect(() => {
    api.courses('priority').then((res) => {
      if (res.success && res.data?.courses) {
        setCourses(res.data.courses);
        const paramCid = route.params?.courseId;
        if (paramCid) {
          setSelectedCourseId(paramCid);
        } else if (res.data.courses.length > 0) {
          setSelectedCourseId(res.data.courses[0].id);
        }
      }
      setLoading(false);
    });
  }, [route.params?.courseId]);

  useEffect(() => {
    if (!selectedCourseId) return;
    api.courseDetail(selectedCourseId).then((res) => {
      if (res.success && res.data?.lessons) {
        setCourseLessons(res.data.lessons);
        const paramLid = route.params?.lessonId;
        const target = paramLid
          ? res.data.lessons.find((l) => l.id === paramLid) || res.data.lessons[0]
          : res.data.lessons[0];
        if (target) setLesson(target);
      }
    });
  }, [selectedCourseId, route.params?.lessonId]);

  useEffect(() => {
    if (!lesson?.id) return;
    lessonIdRef.current = lesson.id;
    setAnswers({});
    setQuizResult(null);
    quizStartRef.current = Date.now();
    api.lessonDetail(lesson.id).then((res) => {
      if (res.success && res.data?.lesson) {
        setLesson(res.data.lesson);
        setMaterials(res.data.materials || []);
        setExercises(res.data.exercises || []);
        setStudyStatus(res.data.study_status || null);
        setNoteText(res.data.saved_note || '');
        setCompletedIds(res.data.completed_lesson_ids || []);
        if (res.data.monitoring?.focus_score !== undefined) {
          setFocusScore(res.data.monitoring.focus_score);
        }
      }
    });
  }, [lesson?.id]);

  // Cơ chế giám sát người học trên mobile: heartbeat 20s + phát hiện chuyển ứng dụng
  useEffect(() => {
    const interval = setInterval(() => {
      const lid = lessonIdRef.current;
      if (!lid || AppState.currentState !== 'active') return;
      api.monitoringHeartbeat(lid, 20).then((res) => {
        if (res.success && res.data?.focus_score !== undefined) {
          setFocusScore(res.data.focus_score);
        }
      });
    }, 20000);

    const sub = AppState.addEventListener('change', (nextState) => {
      const lid = lessonIdRef.current;
      if (lid && (nextState === 'background' || nextState === 'inactive')) {
        api.monitoringEvent(lid, 'tab_switch', 'Người học chuyển sang ứng dụng khác trong lúc học/làm bài').then((res) => {
          if (res.success && res.data?.focus_score !== undefined) {
            setFocusScore(res.data.focus_score);
          }
        });
      }
    });

    return () => {
      clearInterval(interval);
      sub.remove();
    };
  }, []);

  async function markMaterialRead(matId: number) {
    if (!lesson) return;
    const res = await api.trackLessonStudy(lesson.id, { material_id: matId });
    if (res.success && res.data?.study_status) {
      setStudyStatus(res.data.study_status);
      showToast(
        res.data.study_status.can_take_quiz ? '🔓 Đã mở khóa bài tập!' : '✅ Đã ghi nhận đọc tài liệu.',
        'success'
      );
    }
  }

  async function markVideoWatched() {
    if (!lesson) return;
    const res = await api.trackLessonStudy(lesson.id, { video_watched: true, video_progress_pct: 100, watch_seconds: 30 });
    if (res.success && res.data?.study_status) {
      setStudyStatus(res.data.study_status);
      showToast(
        res.data.study_status.can_take_quiz ? '🔓 Đã mở khóa bài tập!' : '✅ Đã xác nhận xem video.',
        'success'
      );
    }
  }

  async function submitQuiz() {
    if (!lesson) return;
    if (studyStatus && !studyStatus.can_take_quiz) {
      Alert.alert('Chưa mở khóa', 'Bạn cần xem hết tài liệu và video bài giảng trước khi làm bài tập.');
      return;
    }
    if (exercises.length === 0) {
      Alert.alert('Thông báo', 'Bài học này chưa có câu hỏi trắc nghiệm.');
      return;
    }
    const elapsedSec = Math.max(1, Math.round((Date.now() - quizStartRef.current) / 1000));
    const response = await api.submitQuiz(lesson.id, answers, elapsedSec);
    if (!response.success) {
      Alert.alert('Không thể nộp bài', response.message || 'Nộp quiz thất bại');
      return;
    }
    setQuizResult(response.data);
    if (response.data?.auto_marked_complete && !completedIds.includes(lesson.id)) {
      setCompletedIds((prev) => [...prev, lesson.id]);
    }
    showToast(`Điểm bài kiểm tra: ${response.data?.score_pct ?? 0}%`, 'success');
  }

  async function onMarkComplete() {
    if (!lesson) return;
    const res = await api.markLessonComplete(lesson.id);
    if (res.success) {
      if (!completedIds.includes(lesson.id)) setCompletedIds((p) => [...p, lesson.id]);
      showToast(`Đã hoàn thành bài học! Tiến độ khóa: ${res.progress_pct ?? 0}%`, 'success');
    } else {
      showToast(res.message || 'Không thể đánh dấu hoàn thành.', 'error');
    }
  }

  async function onSaveNote() {
    if (!lesson) return;
    const res = await api.saveLessonNote(lesson.id, noteText);
    showToast(res.message || 'Đã đồng bộ ghi chú về nhà!', res.success ? 'success' : 'error');
  }

  const viewedMatIds = new Set(studyStatus?.viewed_material_ids || []);

  return (
    <ScrollView contentContainerStyle={{ padding: 12, gap: 12, paddingBottom: 30 }} style={{ flex: 1, backgroundColor: theme.bg }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
        <Text style={{ fontSize: 19, fontWeight: '800', color: theme.text }}>📖 Học bài &amp; Giám sát</Text>
        <View style={{ backgroundColor: '#eef2ff', paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999 }}>
          <Text style={{ color: '#3730a3', fontWeight: '700', fontSize: 12 }}>🛡️ Tập trung: {focusScore}/100</Text>
        </View>
      </View>

      {loading ? <ActivityIndicator size="large" color="#2563eb" /> : null}

      <Text style={{ fontWeight: '700', color: theme.text }}>Chọn khóa học</Text>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
        {courses.map((course) => (
          <Pressable
            key={course.id}
            onPress={() => setSelectedCourseId(course.id)}
            style={{
              borderWidth: 1,
              borderColor: selectedCourseId === course.id ? '#2563eb' : theme.border,
              backgroundColor: selectedCourseId === course.id ? '#eff6ff' : theme.card,
              borderRadius: 999,
              paddingVertical: 8,
              paddingHorizontal: 12,
            }}
          >
            <Text style={{ color: selectedCourseId === course.id ? '#1d4ed8' : theme.text, fontWeight: '600', fontSize: 12 }}>
              {course.title}
            </Text>
          </Pressable>
        ))}
      </ScrollView>

      <Text style={{ fontWeight: '700', color: theme.text }}>Danh sách bài học</Text>
      <View style={{ gap: 6 }}>
        {courseLessons.map((item, idx) => {
          const isDone = completedIds.includes(item.id);
          return (
            <Pressable
              key={item.id}
              onPress={() => setLesson(item)}
              style={{
                borderWidth: 1,
                borderColor: lesson?.id === item.id ? '#2563eb' : theme.border,
                backgroundColor: lesson?.id === item.id ? '#eff6ff' : theme.card,
                borderRadius: 8,
                padding: 10,
                flexDirection: 'row',
                justifyContent: 'space-between',
                alignItems: 'center',
              }}
            >
              <Text style={{ color: theme.text, fontWeight: lesson?.id === item.id ? '700' : '500', flex: 1 }}>
                {isDone ? '✅ ' : `${idx + 1}. `}{item.title}
              </Text>
              <Text style={{ color: theme.subtext, fontSize: 12 }}>{item.duration_minutes || 0}p</Text>
            </Pressable>
          );
        })}
      </View>

      {lesson ? (
        <View style={{ gap: 12 }}>
          {/* Video & Study Gate */}
          <View style={{ backgroundColor: theme.card, borderWidth: 1, borderColor: theme.border, borderRadius: 12, padding: 12, gap: 8 }}>
            <Text style={{ fontWeight: '800', fontSize: 16, color: theme.text }}>{lesson.title}</Text>
            <Text style={{ color: theme.subtext, fontSize: 12 }}>
              🔐 Điều kiện làm bài: {studyStatus?.video_ok ? '✅ Video' : '⏳ Video'} · {studyStatus?.materials_ok ? '✅' : '⏳'} Tài liệu ({studyStatus?.viewed_materials_count ?? 0}/{studyStatus?.total_materials ?? 0})
            </Text>
            {lesson.video_url ? (
              <View style={{ gap: 6 }}>
                <Pressable onPress={() => Linking.openURL(lesson.video_url!)} style={{ backgroundColor: '#0f172a', padding: 10, borderRadius: 8 }}>
                  <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>▶ Mở video bài giảng</Text>
                </Pressable>
                <Pressable onPress={markVideoWatched} style={{ backgroundColor: studyStatus?.video_ok ? '#16a34a' : '#0284c7', padding: 10, borderRadius: 8 }}>
                  <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>
                    {studyStatus?.video_ok ? '✓ Đã xem video bài giảng' : '✓ Xác nhận đã xem xong video'}
                  </Text>
                </Pressable>
              </View>
            ) : (
              <Text style={{ color: theme.subtext, fontSize: 12 }}>Bài học này không có video, hãy đọc tài liệu bên dưới.</Text>
            )}
          </View>

          {/* Tài liệu */}
          <View style={{ backgroundColor: theme.card, borderWidth: 1, borderColor: theme.border, borderRadius: 12, padding: 12, gap: 8 }}>
            <Text style={{ fontWeight: '800', fontSize: 15, color: theme.text }}>📄 Tài liệu học tập ({materials.length})</Text>
            {materials.map((m) => {
              const isRead = viewedMatIds.has(m.id);
              const expanded = expandedMatId === m.id;
              return (
                <View key={m.id} style={{ borderWidth: 1, borderColor: isRead ? '#86efac' : theme.border, borderRadius: 8, padding: 10, gap: 6, backgroundColor: theme.bg }}>
                  <Pressable onPress={() => setExpandedMatId(expanded ? null : m.id)}>
                    <Text style={{ fontWeight: '700', color: theme.text }}>
                      {isRead ? '✅ ' : '📖 '}{m.title} {expanded ? '▴' : '▾'}
                    </Text>
                  </Pressable>
                  {expanded ? (
                    <Text style={{ color: theme.subtext, fontSize: 13, lineHeight: 19 }}>{m.content || 'Không có nội dung chi tiết.'}</Text>
                  ) : null}
                  <Pressable onPress={() => markMaterialRead(m.id)} style={{ backgroundColor: isRead ? '#16a34a' : '#2563eb', padding: 8, borderRadius: 6 }}>
                    <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700', fontSize: 12 }}>
                      {isRead ? '✓ Đã đọc tài liệu này' : '✓ Xác nhận đã đọc tài liệu'}
                    </Text>
                  </Pressable>
                </View>
              );
            })}
          </View>

          {/* Bài tập Quiz */}
          <View style={{ backgroundColor: theme.card, borderWidth: 1, borderColor: theme.border, borderRadius: 12, padding: 12, gap: 10 }}>
            <Text style={{ fontWeight: '800', fontSize: 15, color: theme.text }}>✏️ Bài tập kiểm tra ({exercises.length} câu)</Text>
            {studyStatus && !studyStatus.can_take_quiz ? (
              <View style={{ backgroundColor: '#fffbeb', borderColor: '#fde68a', borderWidth: 1, borderRadius: 8, padding: 10 }}>
                <Text style={{ color: '#92400e', fontWeight: '700' }}>
                  🔒 Bạn cần xem tài liệu và video bài giảng ở trên để mở khóa phần làm bài tập.
                </Text>
              </View>
            ) : null}

            {exercises.map((ex, qIdx) => {
              const opts: Array<[string, string | undefined]> = [
                ['A', ex.option_a],
                ['B', ex.option_b],
                ['C', ex.option_c],
                ['D', ex.option_d],
              ];
              const chosen = answers[String(ex.id)];
              return (
                <View key={ex.id} style={{ borderWidth: 1, borderColor: theme.border, borderRadius: 10, padding: 10, gap: 6, backgroundColor: theme.bg }}>
                  <Text style={{ fontWeight: '700', color: theme.text }}>
                    Câu {qIdx + 1}: {ex.question}
                  </Text>
                  {opts.map(([letter, text]) =>
                    text ? (
                      <Pressable
                        key={letter}
                        onPress={() => setAnswers((prev) => ({ ...prev, [String(ex.id)]: letter }))}
                        style={{
                          borderWidth: 1,
                          borderColor: chosen === letter ? '#2563eb' : theme.border,
                          backgroundColor: chosen === letter ? '#dbeafe' : theme.card,
                          padding: 9,
                          borderRadius: 8,
                        }}
                      >
                        <Text style={{ color: chosen === letter ? '#1e3a8a' : theme.text, fontWeight: chosen === letter ? '700' : '500' }}>
                          {letter}. {text}
                        </Text>
                      </Pressable>
                    ) : null
                  )}
                </View>
              );
            })}

            {exercises.length > 0 ? (
              <Pressable
                onPress={submitQuiz}
                style={{
                  backgroundColor: studyStatus && !studyStatus.can_take_quiz ? '#94a3b8' : '#2563eb',
                  padding: 12,
                  borderRadius: 8,
                }}
              >
                <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Nộp bài kiểm tra</Text>
              </Pressable>
            ) : null}

            {quizResult ? (
              <View style={{ backgroundColor: '#eef2ff', borderColor: '#c7d2fe', borderWidth: 1, borderRadius: 10, padding: 10, gap: 4 }}>
                <Text style={{ fontWeight: '800', color: '#3730a3' }}>
                  Kết quả: {quizResult.score_pct}% ({quizResult.passed ? 'Đạt ✅' : 'Chưa đạt ❌'}) · Tiến độ khóa: {quizResult.course_progress_pct}%
                </Text>
                <Text style={{ color: '#312e81', fontSize: 13 }}>{quizResult.ai_feedback}</Text>
              </View>
            ) : null}
          </View>

          {/* Ghi chú đồng bộ khi về nhà */}
          <View style={{ backgroundColor: theme.card, borderWidth: 1, borderColor: theme.border, borderRadius: 12, padding: 12, gap: 8 }}>
            <Text style={{ fontWeight: '800', fontSize: 15, color: theme.text }}>📝 Ghi chú (Đồng bộ xem lại khi về nhà)</Text>
            <TextInput
              value={noteText}
              onChangeText={setNoteText}
              multiline
              numberOfLines={4}
              placeholder="Ghi chú ý chính của bài học..."
              placeholderTextColor={theme.subtext}
              style={{ borderWidth: 1, borderColor: theme.border, borderRadius: 8, padding: 10, minHeight: 85, color: theme.text, textAlignVertical: 'top', backgroundColor: theme.bg }}
            />
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Pressable onPress={onSaveNote} style={{ flex: 1, backgroundColor: '#0f766e', padding: 11, borderRadius: 8 }}>
                <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>💾 Lưu ghi chú</Text>
              </Pressable>
              <Pressable onPress={onMarkComplete} style={{ flex: 1, backgroundColor: '#16a34a', padding: 11, borderRadius: 8 }}>
                <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>☑️ Hoàn thành bài</Text>
              </Pressable>
            </View>
          </View>
        </View>
      ) : null}
    </ScrollView>
  );
}
