import { useNavigation } from '@react-navigation/native';
import React, { useCallback, useMemo, useState } from 'react';
import { ActivityIndicator, FlatList, Pressable, RefreshControl, ScrollView, Text, TextInput, View } from 'react-native';
import { useAppTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { api } from '../services/api';
import { Course } from '../types';

const SORTS = [
  { key: 'priority', label: '🔥 Ưu tiên & Quan tâm' },
  { key: 'popular', label: '👥 Phổ biến' },
  { key: 'interest', label: '❤️ Quan tâm' },
  { key: 'rating', label: '⭐ Đánh giá' },
];

export function CoursesScreen() {
  const nav = useNavigation<any>();
  const { theme } = useAppTheme();
  const { showToast } = useToast();
  const [courses, setCourses] = useState<Course[]>([]);
  const [sortBy, setSortBy] = useState('priority');
  const [refreshing, setRefreshing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [q, setQ] = useState('');

  const loadCourses = useCallback(async (sort = sortBy) => {
    setRefreshing(true);
    const res = await api.courses(sort);
    if (res.success && res.data?.courses) setCourses(res.data.courses);
    setLoading(false);
    setRefreshing(false);
  }, [sortBy]);

  React.useEffect(() => {
    loadCourses(sortBy);
  }, [sortBy, loadCourses]);

  async function onToggleInterest(courseId: number) {
    const res = await api.toggleCourseInterest(courseId);
    if (!res?.success) {
      showToast(res?.message || 'Không thể cập nhật quan tâm.', 'error');
      return;
    }
    setCourses((prev) =>
      prev.map((c) =>
        c.id === courseId
          ? { ...c, is_bookmarked: res.interested, interest_count: res.interest_count }
          : c
      )
    );
    showToast(res.message || 'Đã cập nhật quan tâm.', 'success');
  }

  const filtered = useMemo(() => {
    const query = q.trim().toLowerCase();
    if (!query) return courses;
    return courses.filter(
      (c) =>
        (c.title || '').toLowerCase().includes(query) ||
        (c.category_name || '').toLowerCase().includes(query)
    );
  }, [courses, q]);

  return (
    <View style={{ flex: 1, padding: 12, backgroundColor: theme.bg }}>
      <Text style={{ fontSize: 20, fontWeight: '800', marginBottom: 10, color: theme.text }}>Danh sách khóa học</Text>
      <TextInput
        value={q}
        onChangeText={setQ}
        placeholder="Tìm theo tên hoặc danh mục..."
        style={{ borderWidth: 1, borderColor: theme.border, borderRadius: 10, padding: 10, marginBottom: 10, color: theme.text, backgroundColor: theme.card }}
        placeholderTextColor={theme.subtext}
      />
      <View style={{ marginBottom: 10 }}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
          {SORTS.map((s) => (
            <Pressable
              key={s.key}
              onPress={() => setSortBy(s.key)}
              style={{
                paddingVertical: 7,
                paddingHorizontal: 12,
                borderRadius: 999,
                backgroundColor: sortBy === s.key ? '#2563eb' : theme.card,
                borderWidth: 1,
                borderColor: sortBy === s.key ? '#2563eb' : theme.border,
              }}
            >
              <Text style={{ color: sortBy === s.key ? '#fff' : theme.text, fontWeight: '600', fontSize: 12 }}>{s.label}</Text>
            </Pressable>
          ))}
        </ScrollView>
      </View>

      {loading ? (
        <View style={{ paddingVertical: 24, alignItems: 'center' }}>
          <ActivityIndicator size="large" color="#2563eb" />
          <Text style={{ marginTop: 8, color: theme.subtext }}>Đang tải khóa học...</Text>
        </View>
      ) : (
        <FlatList
          data={filtered}
          keyExtractor={(i) => String(i.id)}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => loadCourses(sortBy)} />}
          ListEmptyComponent={<Text style={{ color: theme.subtext, textAlign: 'center', marginTop: 24 }}>Không có khóa học phù hợp</Text>}
          renderItem={({ item }) => (
            <Pressable
              onPress={() => nav.navigate('CourseDetail', { courseId: item.id })}
              style={({ pressed }) => ({
                borderWidth: 1,
                borderColor: theme.border,
                borderRadius: 12,
                padding: 12,
                marginBottom: 10,
                backgroundColor: theme.card,
                opacity: pressed ? 0.92 : 1,
              })}
            >
              <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'flex-start', gap: 8 }}>
                <Text style={{ fontSize: 16, fontWeight: '700', color: theme.text, flex: 1 }}>{item.title}</Text>
                {item.is_enrolled ? (
                  <View style={{ backgroundColor: '#dcfce7', paddingHorizontal: 8, paddingVertical: 3, borderRadius: 999 }}>
                    <Text style={{ color: '#166534', fontSize: 11, fontWeight: '700' }}>Đã ĐK ({item.progress || 0}%)</Text>
                  </View>
                ) : null}
              </View>
              <Text style={{ color: theme.subtext, marginTop: 4, fontSize: 12 }}>
                👨‍🏫 {item.instructor_name || 'Giảng viên'} · 📂 {item.category_name || 'Chung'} · ⭐ {Number(item.rating || 0).toFixed(1)} · 👥 {item.total_students || 0} HV
              </Text>
              {item.prerequisites && item.prerequisites.length > 0 ? (
                <Text style={{ color: '#b45309', marginTop: 4, fontSize: 12, fontWeight: '600' }}>
                  📌 Tiên quyết: {item.prerequisites.map((p) => p.prereq_title).join(', ')}
                </Text>
              ) : null}
              <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 10 }}>
                <Text style={{ color: theme.text, fontWeight: '800' }}>{Number(item.price || 0).toLocaleString()}₫</Text>
                <View style={{ flexDirection: 'row', gap: 8, alignItems: 'center' }}>
                  <Pressable
                    onPress={() => onToggleInterest(item.id)}
                    style={{
                      paddingHorizontal: 10,
                      paddingVertical: 5,
                      borderRadius: 999,
                      borderWidth: 1,
                      borderColor: item.is_bookmarked ? '#fca5a5' : theme.border,
                      backgroundColor: item.is_bookmarked ? '#fef2f2' : theme.bg,
                    }}
                  >
                    <Text style={{ fontSize: 12, fontWeight: '700', color: item.is_bookmarked ? '#dc2626' : theme.text }}>
                      {item.is_bookmarked ? '❤️' : '🤍'} {item.interest_count || 0}
                    </Text>
                  </Pressable>
                  <Text style={{ color: '#2563eb', fontWeight: '700' }}>Chi tiết →</Text>
                </View>
              </View>
            </Pressable>
          )}
        />
      )}
    </View>
  );
}
