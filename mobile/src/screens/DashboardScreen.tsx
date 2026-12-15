import { useNavigation } from '@react-navigation/native';
import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Alert, Pressable, RefreshControl, ScrollView, Text, TextInput, View } from 'react-native';
import { useAuth } from '../context/AuthContext';
import { useAppTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { api } from '../services/api';
import { AiProfile, HomeStudyDashboard } from '../types';

function riskColor(level?: string) {
  if (level === 'high') return '#dc2626';
  if (level === 'medium') return '#d97706';
  return '#16a34a';
}

function clampPercent(n?: number) {
  const v = Number(n || 0);
  return Math.max(0, Math.min(100, v));
}

export function DashboardScreen() {
  const nav = useNavigation<any>();
  const { user } = useAuth();
  const { theme } = useAppTheme();
  const { showToast } = useToast();
  const [profile, setProfile] = useState<AiProfile | null>(null);
  const [homeStudy, setHomeStudy] = useState<HomeStudyDashboard | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const [goalMinutes, setGoalMinutes] = useState('45');
  const [prefTime, setPrefTime] = useState('20:00');
  const [newTaskTitle, setNewTaskTitle] = useState('');

  const load = useCallback(async () => {
    setRefreshing(true);
    const [aiRes, hsRes] = await Promise.all([api.aiProfile(), api.homeStudy()]);
    if (aiRes.success && aiRes.data?.profile) {
      setProfile(aiRes.data.profile);
    }
    if (hsRes.success && hsRes.data?.home_study) {
      const hs = hsRes.data.home_study;
      setHomeStudy(hs);
      setGoalMinutes(String(hs.settings?.daily_goal_minutes ?? 45));
      setPrefTime(String(hs.settings?.preferred_study_time ?? '20:00'));
    }
    setLoading(false);
    setRefreshing(false);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function onUpgradeRank() {
    const res = await api.upgradeRank();
    Alert.alert('Nâng hạng học viên', res.message || 'Đã kiểm tra điều kiện nâng hạng.');
    load();
  }

  async function onSelectProgram(programId: number) {
    const res = await api.selectProgram(programId);
    showToast(res.message || 'Đã chuyển chương trình đào tạo', res.success ? 'success' : 'error');
    if (res.success) load();
  }

  async function onSaveHomeSettings() {
    const mins = Math.max(15, Math.min(240, Number(goalMinutes) || 45));
    const res = await api.saveHomeSettings(mins, prefTime || '20:00', true);
    showToast(res.message || 'Đã lưu lịch học ở nhà', res.success ? 'success' : 'error');
    if (res.success) load();
  }

  async function onAddHomeTask() {
    const t = newTaskTitle.trim();
    if (!t) {
      showToast('Nhập tên nhiệm vụ cần học ở nhà trước.', 'error');
      return;
    }
    const res = await api.addHomeTask(t);
    showToast(res.message || 'Đã thêm nhiệm vụ', res.success ? 'success' : 'error');
    if (res.success) {
      setNewTaskTitle('');
      load();
    }
  }

  async function onCompleteHomeSession(title: string, minutes: number, taskId?: number) {
    const res = await api.logHomeSession(title, minutes, taskId);
    showToast(res.message || 'Đã ghi nhận phiên học ở nhà!', res.success ? 'success' : 'error');
    if (res.success) load();
  }

  async function onMakeupStudy() {
    const res = await api.makeupStudy('Học bù cải thiện cảnh báo AI', 20);
    showToast(res.message || 'Đã ghi nhận học bù!', res.success ? 'success' : 'error');
    if (res.success) load();
  }

  const rank = profile?.rank_info;
  const ev = profile?.evaluation;
  const mon = profile?.monitoring;
  const rm = profile?.roadmap;
  const warnings = profile?.inactivity_status?.warnings ?? 0;

  return (
    <ScrollView
      contentContainerStyle={{ padding: 14, gap: 12, paddingBottom: 28 }}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={load} />}
      style={{ flex: 1, backgroundColor: theme.bg }}
    >
      {/* Hero Card */}
      <View style={{ backgroundColor: '#1e1b4b', padding: 16, borderRadius: 14 }}>
        <Text style={{ color: '#fff', fontSize: 19, fontWeight: '800' }}>Xin chào, {user?.name || 'bạn'} 👋</Text>
        <Text style={{ color: '#c7d2fe', marginTop: 4, fontSize: 13 }}>
          {rank?.current_rank?.badge || '🥉'} Hạng {rank?.current_rank?.name || 'Đồng'} · {rank?.xp ?? 0} XP · 🛡️ Tin cậy {ev?.reliability_score ?? 80}/100 · ⭐ Chất lượng {ev?.quality_score ?? 75}/100
        </Text>
      </View>

      {loading ? (
        <View style={{ paddingVertical: 20, alignItems: 'center' }}>
          <ActivityIndicator size="large" color="#2563eb" />
          <Text style={{ marginTop: 8, color: theme.subtext }}>Đang tải dữ liệu AI...</Text>
        </View>
      ) : null}

      {/* KPI Row */}
      <View style={{ flexDirection: 'row', gap: 10 }}>
        <View style={{ flex: 1, backgroundColor: theme.card, borderRadius: 12, padding: 12, borderWidth: 1, borderColor: theme.border }}>
          <Text style={{ color: theme.subtext, fontSize: 12 }}>Tiến độ TB</Text>
          <Text style={{ fontSize: 22, fontWeight: '800', color: theme.text }}>{profile?.avg_progress ?? 0}%</Text>
        </View>
        <View style={{ flex: 1, backgroundColor: theme.card, borderRadius: 12, padding: 12, borderWidth: 1, borderColor: theme.border }}>
          <Text style={{ color: theme.subtext, fontSize: 12 }}>Điểm tập trung</Text>
          <Text style={{ fontSize: 22, fontWeight: '800', color: '#2563eb' }}>{mon?.focus_score ?? 100}/100</Text>
        </View>
        <View style={{ flex: 1, backgroundColor: theme.card, borderRadius: 12, padding: 12, borderWidth: 1, borderColor: theme.border }}>
          <Text style={{ color: theme.subtext, fontSize: 12 }}>Cảnh báo AI</Text>
          <Text style={{ fontSize: 22, fontWeight: '800', color: warnings >= 2 ? '#dc2626' : riskColor(profile?.risk_level) }}>
            {warnings}/3
          </Text>
        </View>
      </View>

      {/* AI Reminder */}
      <View
        style={{
          backgroundColor: warnings >= 1 ? '#fef2f2' : theme.card,
          borderRadius: 12,
          padding: 12,
          borderWidth: 1,
          borderColor: warnings >= 1 ? '#fca5a5' : theme.border,
        }}
      >
        <Text style={{ fontWeight: '800', color: warnings >= 1 ? '#b91c1c' : theme.text, marginBottom: 4 }}>
          {profile?.reminder?.title || '🤖 Nhắc học AI'}
        </Text>
        <Text style={{ color: warnings >= 1 ? '#7f1d1d' : theme.subtext, fontSize: 13 }}>
          {profile?.reminder?.message || 'Đang cập nhật dữ liệu...'}
        </Text>
        {profile?.coach_message ? (
          <Text style={{ color: theme.subtext, fontSize: 12, marginTop: 8 }}>{profile.coach_message}</Text>
        ) : null}
        {profile?.cancelled_courses && profile.cancelled_courses.length > 0 ? (
          <View style={{ marginTop: 10, gap: 6 }}>
            {profile.cancelled_courses.map((cc) => (
              <Pressable
                key={cc.id}
                onPress={() => nav.navigate('CourseDetail', { courseId: cc.course_id })}
                style={{ backgroundColor: '#dc2626', paddingVertical: 9, paddingHorizontal: 12, borderRadius: 8, alignItems: 'center' }}
              >
                <Text style={{ color: '#fff', fontWeight: '700', fontSize: 13 }}>
                  📝 Xem &amp; gửi xem xét: {cc.course_title}
                </Text>
              </Pressable>
            ))}
          </View>
        ) : null}
        {warnings >= 1 ? (
          <Pressable
            onPress={onMakeupStudy}
            style={{ marginTop: 10, backgroundColor: '#d97706', paddingVertical: 9, paddingHorizontal: 12, borderRadius: 8, alignItems: 'center' }}
          >
            <Text style={{ color: '#fff', fontWeight: '700', fontSize: 13 }}>
              📚 Học bù cải thiện ngay (gỡ cảnh báo {warnings}/3)
            </Text>
          </Pressable>
        ) : null}
      </View>

      {/* Nâng hạng & Đánh giá */}
      <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 12, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
        <Text style={{ fontWeight: '800', fontSize: 15, color: theme.text }}>
          🏆 Nâng hạng học viên &amp; Đánh giá
        </Text>
        <Text style={{ color: theme.subtext, fontSize: 13 }}>
          Hạng hiện tại: {rank?.current_rank?.badge || '🥉'} {rank?.current_rank?.name || 'Đồng'} ({rank?.xp ?? 0} XP)
          {rank?.next_rank ? ` → Mốc kế tiếp: ${rank.next_rank.name} (${rank.next_rank.min_xp} XP)` : ' (Hạng tối đa)'}
        </Text>
        <View style={{ height: 8, borderRadius: 999, backgroundColor: theme.border, overflow: 'hidden' }}>
          <View style={{ width: `${clampPercent(rank?.progress_to_next_pct)}%`, height: '100%', backgroundColor: '#f59e0b' }} />
        </View>
        <Text style={{ color: theme.subtext, fontSize: 12 }}>
          Độ tin cậy: {ev?.reliability_score ?? 80}/100 · Chất lượng: {ev?.quality_score ?? 75}/100 ({ev?.tier_label || 'Ổn định'})
        </Text>
        <Pressable
          onPress={onUpgradeRank}
          style={{
            backgroundColor: rank?.can_upgrade ? '#d97706' : '#475569',
            padding: 10,
            borderRadius: 8,
          }}
        >
          <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>
            {rank?.can_upgrade ? '⬆️ Nâng hạng học viên ngay' : 'Kiểm tra điều kiện nâng hạng'}
          </Text>
        </Pressable>
      </View>

      {/* Các môn cần học & Tiên quyết & Chương trình đào tạo */}
      <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 12, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
        <Text style={{ fontWeight: '800', fontSize: 15, color: theme.text }}>🗺️ Các môn cần học (Tiên quyết &amp; Ưu tiên)</Text>
        {rm?.active_program ? (
          <Text style={{ color: '#4f46e5', fontWeight: '700', fontSize: 12 }}>
            {rm.active_program.badge_icon} Chương trình: {rm.active_program.title} ({rm.active_program.progress_pct}%)
          </Text>
        ) : null}

        {(rm?.required_subjects || []).slice(0, 5).map((s) => (
          <Pressable
            key={s.id}
            onPress={() => nav.navigate('CourseDetail', { courseId: s.id })}
            style={{
              padding: 10,
              borderRadius: 8,
              borderWidth: 1,
              borderColor: s.can_learn_now ? theme.border : '#fde68a',
              backgroundColor: s.can_learn_now ? theme.bg : '#fffbeb',
            }}
          >
            <Text style={{ fontWeight: '700', color: s.can_learn_now ? theme.text : '#92400e' }}>
              Bước {s.roadmap_order}: {s.title}
            </Text>
            <Text style={{ fontSize: 12, color: s.can_learn_now ? '#15803d' : '#b45309', marginTop: 2 }}>
              {s.can_learn_now ? `✅ Sẵn sàng học • ${s.priority_reason}` : `🔒 ${s.priority_reason}`}
            </Text>
          </Pressable>
        ))}

        {rm && (rm.all_courses_completed || rm.current_program_completed) && rm.alternative_programs?.length > 0 ? (
          <View style={{ marginTop: 6, padding: 10, borderRadius: 10, backgroundColor: '#f0fdf4', borderWidth: 1, borderColor: '#86efac', gap: 6 }}>
            <Text style={{ fontWeight: '800', color: '#166534' }}>🎓 Đã hoàn thành lộ trình! Đề xuất chương trình mới:</Text>
            {rm.alternative_programs.slice(0, 2).map((p) => (
              <View key={p.id} style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <Text style={{ flex: 1, color: '#14532d', fontSize: 12, fontWeight: '600' }}>
                  {p.badge_icon || '🎓'} {p.title} ({p.progress_pct}%)
                </Text>
                <Pressable onPress={() => onSelectProgram(p.id)} style={{ backgroundColor: '#16a34a', paddingHorizontal: 10, paddingVertical: 6, borderRadius: 6 }}>
                  <Text style={{ color: '#fff', fontSize: 11, fontWeight: '700' }}>Chọn</Text>
                </Pressable>
              </View>
            ))}
          </View>
        ) : null}
      </View>

      {/* Góc học tập khi về nhà */}
      <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 12, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
        <Text style={{ fontWeight: '800', fontSize: 15, color: theme.text }}>🏠 Góc học tập khi về nhà</Text>
        <Text style={{ color: theme.subtext, fontSize: 13 }}>
          🔥 Chuỗi ngày học ở nhà: <Text style={{ fontWeight: '800', color: theme.text }}>{homeStudy?.settings?.home_streak ?? 0} ngày</Text> · Hôm nay: {homeStudy?.today_minutes ?? 0}/{homeStudy?.settings?.daily_goal_minutes ?? 45} phút
        </Text>
        <View style={{ height: 8, borderRadius: 999, backgroundColor: theme.border, overflow: 'hidden' }}>
          <View style={{ width: `${clampPercent(homeStudy?.today_goal_pct)}%`, height: '100%', backgroundColor: '#22c55e' }} />
        </View>

        <View style={{ flexDirection: 'row', gap: 8 }}>
          <TextInput
            value={goalMinutes}
            onChangeText={setGoalMinutes}
            keyboardType="numeric"
            placeholder="Phút/ngày"
            placeholderTextColor={theme.subtext}
            style={{ flex: 1, borderWidth: 1, borderColor: theme.border, borderRadius: 8, padding: 8, color: theme.text }}
          />
          <TextInput
            value={prefTime}
            onChangeText={setPrefTime}
            placeholder="20:00"
            placeholderTextColor={theme.subtext}
            style={{ flex: 1, borderWidth: 1, borderColor: theme.border, borderRadius: 8, padding: 8, color: theme.text }}
          />
          <Pressable onPress={onSaveHomeSettings} style={{ backgroundColor: '#2563eb', paddingHorizontal: 12, justifyContent: 'center', borderRadius: 8 }}>
            <Text style={{ color: '#fff', fontWeight: '700', fontSize: 12 }}>Lưu lịch</Text>
          </Pressable>
        </View>

        <View style={{ flexDirection: 'row', gap: 8 }}>
          <TextInput
            value={newTaskTitle}
            onChangeText={setNewTaskTitle}
            placeholder="Thêm việc cần ôn ở nhà..."
            placeholderTextColor={theme.subtext}
            style={{ flex: 1, borderWidth: 1, borderColor: theme.border, borderRadius: 8, padding: 8, color: theme.text }}
          />
          <Pressable onPress={onAddHomeTask} style={{ backgroundColor: '#0f766e', paddingHorizontal: 12, justifyContent: 'center', borderRadius: 8 }}>
            <Text style={{ color: '#fff', fontWeight: '700', fontSize: 12 }}>+ Thêm</Text>
          </Pressable>
        </View>

        {(homeStudy?.tasks || []).slice(0, 4).map((t) => (
          <View key={t.id} style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingVertical: 6, borderBottomWidth: 1, borderColor: theme.border }}>
            <Text style={{ flex: 1, color: t.is_completed ? '#16a34a' : theme.text, textDecorationLine: t.is_completed ? 'line-through' : 'none', fontSize: 13 }}>
              {t.is_completed ? '✅ ' : '⏳ '}{t.title}
            </Text>
            {!t.is_completed ? (
              <Pressable onPress={() => onCompleteHomeSession(t.title, 25, t.id)} style={{ backgroundColor: '#16a34a', paddingHorizontal: 10, paddingVertical: 5, borderRadius: 6 }}>
                <Text style={{ color: '#fff', fontSize: 11, fontWeight: '700' }}>Xong</Text>
              </Pressable>
            ) : null}
          </View>
        ))}

        <Pressable
          onPress={() => onCompleteHomeSession('Tự ôn tập tại nhà (Mobile)', 30)}
          style={{ backgroundColor: '#16a34a', padding: 10, borderRadius: 8 }}
        >
          <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>🔥 Ghi nhận 30 phút học ở nhà</Text>
        </Pressable>

        {homeStudy?.synced_notes && homeStudy.synced_notes.length > 0 ? (
          <View style={{ marginTop: 4 }}>
            <Text style={{ fontWeight: '700', fontSize: 13, color: theme.text, marginBottom: 4 }}>📒 Ghi chú đã đồng bộ:</Text>
            {homeStudy.synced_notes.slice(0, 2).map((n) => (
              <Text key={n.lesson_id} style={{ color: theme.subtext, fontSize: 12, marginBottom: 3 }}>
                • {n.lesson_title}: {n.content.slice(0, 80)}
              </Text>
            ))}
          </View>
        ) : null}
      </View>
    </ScrollView>
  );
}
