import React, { useCallback, useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, RefreshControl, ScrollView, Text, View } from 'react-native';
import { useAppTheme } from '../context/ThemeContext';
import { api } from '../services/api';
import { LeaderboardEntry } from '../types';

const SORTS = [
  { key: 'total_score', label: '🏆 Tổng điểm' },
  { key: 'xp', label: '⚡ XP' },
  { key: 'quality', label: '⭐ Chất lượng' },
  { key: 'reliability', label: '🛡️ Tin cậy' },
  { key: 'courses', label: '📚 Khóa xong' },
];

export function LeaderboardScreen() {
  const { theme } = useAppTheme();
  const [items, setItems] = useState<LeaderboardEntry[]>([]);
  const [sortBy, setSortBy] = useState('total_score');
  const [loading, setLoading] = useState(true);

  const load = useCallback(async (sort = sortBy) => {
    setLoading(true);
    const res = await api.leaderboard(sort);
    if (res.success && res.data?.leaderboard) {
      setItems(res.data.leaderboard);
    }
    setLoading(false);
  }, [sortBy]);

  useEffect(() => {
    load(sortBy);
  }, [sortBy, load]);

  return (
    <ScrollView
      contentContainerStyle={{ padding: 14, gap: 10 }}
      refreshControl={<RefreshControl refreshing={loading} onRefresh={() => load(sortBy)} />}
      style={{ flex: 1, backgroundColor: theme.bg }}
    >
      <Text style={{ fontSize: 20, fontWeight: '800', color: theme.text }}>🏆 Bảng xếp hạng học viên</Text>

      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
        {SORTS.map((s) => (
          <Pressable
            key={s.key}
            onPress={() => setSortBy(s.key)}
            style={{
              paddingVertical: 7,
              paddingHorizontal: 12,
              borderRadius: 999,
              backgroundColor: sortBy === s.key ? '#4f46e5' : theme.card,
              borderWidth: 1,
              borderColor: sortBy === s.key ? '#4f46e5' : theme.border,
            }}
          >
            <Text style={{ color: sortBy === s.key ? '#fff' : theme.text, fontSize: 12, fontWeight: '700' }}>{s.label}</Text>
          </Pressable>
        ))}
      </ScrollView>

      {loading ? <ActivityIndicator size="large" color="#2563eb" /> : null}

      {items.slice(0, 3).length > 0 ? (
        <View style={{ flexDirection: 'row', gap: 8 }}>
          {items.slice(0, 3).map((top, idx) => (
            <View
              key={top.user_id}
              style={{
                flex: 1,
                backgroundColor: theme.card,
                borderRadius: 12,
                padding: 10,
                borderWidth: 1.5,
                borderColor: idx === 0 ? '#f59e0b' : theme.border,
                alignItems: 'center',
              }}
            >
              <Text style={{ fontSize: 22 }}>{['🥇', '🥈', '🥉'][idx]}</Text>
              <Text numberOfLines={1} style={{ fontWeight: '700', color: theme.text, marginTop: 4, fontSize: 13 }}>
                {top.name}
              </Text>
              <Text style={{ fontSize: 11, color: theme.subtext }}>{top.rank_badge} {top.rank_name}</Text>
              <Text style={{ fontWeight: '800', color: '#4f46e5', marginTop: 4 }}>{top.total_score} đ</Text>
            </View>
          ))}
        </View>
      ) : null}

      {items.map((row) => (
        <View
          key={row.user_id}
          style={{
            backgroundColor: theme.card,
            borderRadius: 10,
            padding: 12,
            borderWidth: 1,
            borderColor: theme.border,
            flexDirection: 'row',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: '700', color: theme.text }}>
              #{row.position} {row.rank_badge} {row.name} ({row.rank_name})
            </Text>
            <Text style={{ color: theme.subtext, fontSize: 12, marginTop: 4 }}>
              {row.xp} XP · 🛡️ {row.reliability_score}/100 · ⭐ {row.quality_score}/100 · 📚 {row.completed_courses} khóa
            </Text>
          </View>
          <Text style={{ fontWeight: '800', color: '#2563eb' }}>{row.total_score} đ</Text>
        </View>
      ))}
    </ScrollView>
  );
}
