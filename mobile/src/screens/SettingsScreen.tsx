import React, { useState } from 'react';
import { Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { useAuth } from '../context/AuthContext';
import { useAppTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { api, getApiBaseUrl, getDetectedExpoHostUrl, setApiBaseUrl } from '../services/api';

export function SettingsScreen() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useAppTheme();
  const { showToast } = useToast();
  const [apiUrl, setApiUrl] = useState(getApiBaseUrl());
  const detectedUrl = getDetectedExpoHostUrl();

  async function saveApiUrl() {
    if (!apiUrl.trim().startsWith('http')) {
      showToast('API URL phải bắt đầu bằng http:// hoặc https://', 'error');
      return;
    }
    await setApiBaseUrl(apiUrl);
    showToast('Đã lưu API URL mới', 'success');
  }

  async function testConnection() {
    const res = await api.me();
    showToast(res.message || (res.success ? 'Kết nối máy chủ thành công!' : 'Kết nối thất bại'), res.success ? 'success' : 'error');
  }

  return (
    <ScrollView contentContainerStyle={{ padding: 14, gap: 12 }} style={{ flex: 1, backgroundColor: theme.bg }}>
      <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border }}>
        <Text style={{ fontSize: 18, fontWeight: '800', color: theme.text }}>{user?.name || 'Học viên'}</Text>
        <Text style={{ color: theme.subtext, marginTop: 2 }}>{user?.email || ''}</Text>
      </View>

      <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 10 }}>
        <Text style={{ fontSize: 16, fontWeight: '700', color: theme.text }}>Cấu hình kết nối API</Text>
        <Text style={{ color: theme.subtext, fontSize: 12 }}>
          Dùng IP LAN máy tính chạy Flask khi mở bằng điện thoại (ví dụ: http://192.168.1.10:5000).
        </Text>
        <TextInput
          value={apiUrl}
          onChangeText={setApiUrl}
          autoCapitalize="none"
          autoCorrect={false}
          style={{ borderWidth: 1, borderRadius: 8, borderColor: theme.border, padding: 10, color: theme.text, backgroundColor: theme.bg }}
          placeholder="http://127.0.0.1:5000"
          placeholderTextColor={theme.subtext}
        />
        <Pressable onPress={saveApiUrl} style={{ backgroundColor: theme.primary, borderRadius: 8, padding: 12 }}>
          <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Lưu API URL</Text>
        </Pressable>
        {detectedUrl ? (
          <Pressable
            onPress={async () => {
              setApiUrl(detectedUrl);
              await setApiBaseUrl(detectedUrl);
              showToast(`Đã chọn ${detectedUrl}`, 'success');
            }}
            style={{ backgroundColor: theme.bg, borderWidth: 1, borderColor: theme.border, borderRadius: 8, padding: 10 }}
          >
            <Text style={{ color: '#2563eb', textAlign: 'center', fontWeight: '600', fontSize: 12 }}>
              📡 Tự nhận IP từ Expo: {detectedUrl}
            </Text>
          </Pressable>
        ) : null}
        <Pressable onPress={testConnection} style={{ backgroundColor: '#0f766e', borderRadius: 8, padding: 12 }}>
          <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Kiểm tra kết nối backend</Text>
        </Pressable>
      </View>

      <Pressable onPress={toggleTheme} style={{ backgroundColor: '#334155', borderRadius: 10, padding: 13 }}>
        <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>
          Chuyển sang chế độ {theme.mode === 'light' ? 'Tối (Dark)' : 'Sáng (Light)'}
        </Text>
      </Pressable>

      <Pressable onPress={logout} style={{ backgroundColor: '#dc2626', borderRadius: 10, padding: 13 }}>
        <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Đăng xuất</Text>
      </Pressable>
    </ScrollView>
  );
}
