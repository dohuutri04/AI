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

const STATUS_FILTERS = [
  { key: 'all', label: 'Tất cả' },
  { key: 'enrolled', label: 'Đã đăng ký' },
  { key: 'not_enrolled', label: 'Chưa đăng ký' },
  { key: 'bookmarked', label: '❤️ Quan tâm' },
];

const PRICE_FILTERS = [
  { key: 'all', label: 'Mọi học phí' },
  { key: 'free', label: 'Miễn phí' },
  { key: 'paid', label: 'Có phí' },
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
  const [showFilters, setShowFilters] = useState(false);
  const [statusFilter, setStatusFilter] = useState('all');
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [levelFilter, setLevelFilter] = useState('all');
  const [priceFilter, setPriceFilter] = useState('all');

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

  const categories = useMemo(() => {
    const set = new Set<string>();
    courses.forEach((c) => {
      if (c.category_name) set.add(c.category_name);
    });
    return ['all', ...Array.from(set)];
  }, [courses]);

  const levels = useMemo(() => {
    const set = new Set<string>();
    courses.forEach((c) => {
      if (c.level) set.add(c.level);
    });
    return ['all', ...Array.from(set)];
  }, [courses]);

  const activeFilterCount =
    (statusFilter !== 'all' ? 1 : 0) +
    (categoryFilter !== 'all' ? 1 : 0) +
    (levelFilter !== 'all' ? 1 : 0) +
    (priceFilter !== 'all' ? 1 : 0);

  function resetFilters() {
    setStatusFilter('all');
    setCategoryFilter('all');
    setLevelFilter('all');
    setPriceFilter('all');
  }

  const filtered = useMemo(() => {
    const query = q.trim().toLowerCase();
    return courses.filter((c) => {
      if (query) {
        const matchText =
          (c.title || '').toLowerCase().includes(query) ||
          (c.category_name || '').toLowerCase().includes(query) ||
          (c.instructor_name || '').toLowerCase().includes(query);
        if (!matchText) return false;
      }
      if (statusFilter === 'enrolled' && !c.is_enrolled) return false;
      if (statusFilter === 'not_enrolled' && c.is_enrolled) return false;
      if (statusFilter === 'bookmarked' && !c.is_bookmarked) return false;
      if (categoryFilter !== 'all' && (c.category_name || '') !== categoryFilter) return false;
      if (levelFilter !== 'all' && (c.level || '') !== levelFilter) return false;
      const priceVal = Number(c.price || 0);
      if (priceFilter === 'free' && priceVal > 0) return false;
      if (priceFilter === 'paid' && priceVal <= 0) return false;
      return true;
    });
  }, [courses, q, statusFilter, categoryFilter, levelFilter, priceFilter]);

  return (
    <View style={{ flex: 1, padding: 12, backgroundColor: theme.bg }}>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
        <Text style={{ fontSize: 20, fontWeight: '800', color: theme.text }}>Danh sách khóa học</Text>
        <Pressable
          onPress={() => setShowFilters((v) => !v)}
          style={{
            paddingVertical: 6,
            paddingHorizontal: 12,
            borderRadius: 999,
            backgroundColor: showFilters || activeFilterCount > 0 ? '#2563eb' : theme.card,
            borderWidth: 1,
            borderColor: showFilters || activeFilterCount > 0 ? '#2563eb' : theme.border,
          }}
        >
          <Text style={{ color: showFilters || activeFilterCount > 0 ? '#fff' : theme.text, fontWeight: '700', fontSize: 12 }}>
            🎛️ Bộ lọc{activeFilterCount > 0 ? ` (${activeFilterCount})` : ''}
          </Text>
        </Pressable>
      </View>
      <TextInput
        value={q}
        onChangeText={setQ}
        placeholder="Tìm theo tên, giảng viên hoặc danh mục..."
        style={{ borderWidth: 1, borderColor: theme.border, borderRadius: 10, padding: 10, marginBottom: 10, color: theme.text, backgroundColor: theme.card }}
        placeholderTextColor={theme.subtext}
      />
      {showFilters ? (
        <View style={{ backgroundColor: theme.card, borderWidth: 1, borderColor: theme.border, borderRadius: 12, padding: 10, marginBottom: 10, gap: 8 }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
            <Text style={{ fontWeight: '700', fontSize: 12, color: theme.text }}>Trạng thái &amp; Học phí</Text>
            {activeFilterCount > 0 ? (
              <Pressable onPress={resetFilters}>
                <Text style={{ color: '#dc2626', fontSize: 12, fontWeight: '700' }}>Xóa bộ lọc</Text>
              </Pressable>
            ) : null}
          </View>
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6 }}>
            {STATUS_FILTERS.map((f) => (
              <Pressable
                key={f.key}
                onPress={() => setStatusFilter(f.key)}
                style={{
                  paddingVertical: 5,
                  paddingHorizontal: 10,
                  borderRadius: 999,
                  backgroundColor: statusFilter === f.key ? '#2563eb' : theme.bg,
                  borderWidth: 1,
                  borderColor: statusFilter === f.key ? '#2563eb' : theme.border,
                }}
              >
                <Text style={{ color: statusFilter === f.key ? '#fff' : theme.text, fontSize: 12, fontWeight: '600' }}>{f.label}</Text>
              </Pressable>
            ))}
            {PRICE_FILTERS.map((f) => (
              <Pressable
                key={`price_${f.key}`}
                onPress={() => setPriceFilter(f.key)}
                style={{
                  paddingVertical: 5,
                  paddingHorizontal: 10,
                  borderRadius: 999,
                  backgroundColor: priceFilter === f.key ? '#0f766e' : theme.bg,
                  borderWidth: 1,
                  borderColor: priceFilter === f.key ? '#0f766e' : theme.border,
                }}
              >
                <Text style={{ color: priceFilter === f.key ? '#fff' : theme.text, fontSize: 12, fontWeight: '600' }}>{f.label}</Text>
              </Pressable>
            ))}
          </ScrollView>
          {categories.length > 1 ? (
            <>
              <Text style={{ fontWeight: '700', fontSize: 12, color: theme.text }}>Danh mục</Text>
              <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6 }}>
                {categories.map((cat) => (
                  <Pressable
                    key={cat}
                    onPress={() => setCategoryFilter(cat)}
                    style={{
                      paddingVertical: 5,
                      paddingHorizontal: 10,
                      borderRadius: 999,
                      backgroundColor: categoryFilter === cat ? '#4f46e5' : theme.bg,
                      borderWidth: 1,
                      borderColor: categoryFilter === cat ? '#4f46e5' : theme.border,
                    }}
                  >
                    <Text style={{ color: categoryFilter === cat ? '#fff' : theme.text, fontSize: 12, fontWeight: '600' }}>
                      {cat === 'all' ? 'Tất cả danh mục' : cat}
                    </Text>
                  </Pressable>
                ))}
              </ScrollView>
            </>
          ) : null}
          {levels.length > 1 ? (
            <>
              <Text style={{ fontWeight: '700', fontSize: 12, color: theme.text }}>Trình độ</Text>
              <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6 }}>
                {levels.map((lv) => (
                  <Pressable
                    key={lv}
                    onPress={() => setLevelFilter(lv)}
                    style={{
                      paddingVertical: 5,
                      paddingHorizontal: 10,
                      borderRadius: 999,
                      backgroundColor: levelFilter === lv ? '#b45309' : theme.bg,
                      borderWidth: 1,
                      borderColor: levelFilter === lv ? '#b45309' : theme.border,
                    }}
                  >
                    <Text style={{ color: levelFilter === lv ? '#fff' : theme.text, fontSize: 12, fontWeight: '600' }}>
                      {lv === 'all' ? 'Mọi trình độ' : lv}
                    </Text>
                  </Pressable>
                ))}
              </ScrollView>
            </>
          ) : null}
        </View>
      ) : null}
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
