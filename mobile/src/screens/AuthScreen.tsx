import React, { useEffect, useState } from 'react';
import { KeyboardAvoidingView, Platform, Pressable, ScrollView, Text, TextInput, View } from 'react-native';
import { useAuth } from '../context/AuthContext';
import { useAppTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { getApiBaseUrl, getDetectedExpoHostUrl, initializeApiBaseUrl, setApiBaseUrl } from '../services/api';

export function AuthScreen() {
  const { login, register } = useAuth();
  const { theme } = useAppTheme();
  const { showToast } = useToast();
  const [isRegister, setIsRegister] = useState(false);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [apiUrl, setApiUrl] = useState(getApiBaseUrl());
  const detectedUrl = getDetectedExpoHostUrl();
  const [errorMsg, setErrorMsg] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    initializeApiBaseUrl().then(() => setApiUrl(getApiBaseUrl()));
  }, []);

  async function onSubmit() {
    setErrorMsg('');
    setSubmitting(true);
    const result = isRegister ? await register(name, email, password) : await login(email, password);
    setSubmitting(false);
    if (!result.ok) {
      const msg = result.message || 'Đăng nhập/đăng ký thất bại';
      setErrorMsg(msg);
      showToast(msg, 'error');
      return;
    }
    showToast(isRegister ? 'Đăng ký thành công!' : 'Đăng nhập thành công!', 'success');
  }

  async function onSaveApiUrl() {
    if (!apiUrl.trim().startsWith('http://') && !apiUrl.trim().startsWith('https://')) {
      showToast('API URL phải bắt đầu bằng http:// hoặc https://', 'error');
      return;
    }
    await setApiBaseUrl(apiUrl);
    showToast('Đã lưu API URL mới.', 'success');
  }

  return (
    <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined} style={{ flex: 1, backgroundColor: theme.bg }}>
      <ScrollView contentContainerStyle={{ flexGrow: 1, justifyContent: 'center', padding: 20, gap: 12 }}>
        <View style={{ alignItems: 'center', marginBottom: 8 }}>
          <Text style={{ fontSize: 34 }}>🎓</Text>
          <Text style={{ fontSize: 24, fontWeight: '800', color: theme.text }}>EduConnect Mobile</Text>
          <Text style={{ color: theme.subtext, marginTop: 4 }}>Học tập thông minh · AI Giám sát &amp; Lộ trình</Text>
        </View>

        <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 12, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
          <Text style={{ fontSize: 12, fontWeight: '700', color: theme.subtext }}>Địa chỉ máy chủ Flask API</Text>
          <TextInput
            placeholder="http://192.168.1.x:5000"
            placeholderTextColor={theme.subtext}
            value={apiUrl}
            onChangeText={setApiUrl}
            style={{ borderWidth: 1, borderColor: theme.border, padding: 10, borderRadius: 8, color: theme.text }}
            autoCapitalize="none"
            autoCorrect={false}
          />
          <Pressable onPress={onSaveApiUrl} style={{ backgroundColor: '#0f766e', padding: 10, borderRadius: 8 }}>
            <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Lưu API URL</Text>
          </Pressable>
          {detectedUrl ? (
            <Pressable
              onPress={async () => {
                setApiUrl(detectedUrl);
                await setApiBaseUrl(detectedUrl);
                showToast(`Đã chọn ${detectedUrl}`, 'success');
              }}
              style={{ backgroundColor: theme.bg, borderWidth: 1, borderColor: theme.border, padding: 8, borderRadius: 8 }}
            >
              <Text style={{ color: '#2563eb', textAlign: 'center', fontWeight: '600', fontSize: 12 }}>
                📡 Dùng IP từ Expo: {detectedUrl}
              </Text>
            </Pressable>
          ) : null}
        </View>

        <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 10 }}>
          <Text style={{ fontSize: 18, fontWeight: '700', color: theme.text }}>
            {isRegister ? 'Tạo tài khoản học viên' : 'Đăng nhập tài khoản'}
          </Text>

          {errorMsg ? (
            <View style={{ backgroundColor: '#fef2f2', borderColor: '#fca5a5', borderWidth: 1, borderRadius: 8, padding: 10 }}>
              <Text style={{ color: '#b91c1c', fontWeight: '600', fontSize: 13 }}>{errorMsg}</Text>
            </View>
          ) : null}

          {isRegister && (
            <TextInput
              placeholder="Họ và tên"
              placeholderTextColor={theme.subtext}
              value={name}
              onChangeText={setName}
              style={{ borderWidth: 1, borderColor: theme.border, padding: 10, borderRadius: 8, color: theme.text }}
            />
          )}
          <TextInput
            placeholder="Email"
            placeholderTextColor={theme.subtext}
            value={email}
            onChangeText={setEmail}
            style={{ borderWidth: 1, borderColor: theme.border, padding: 10, borderRadius: 8, color: theme.text }}
            autoCapitalize="none"
            keyboardType="email-address"
          />
          <TextInput
            placeholder="Mật khẩu"
            placeholderTextColor={theme.subtext}
            secureTextEntry
            value={password}
            onChangeText={setPassword}
            style={{ borderWidth: 1, borderColor: theme.border, padding: 10, borderRadius: 8, color: theme.text }}
          />
          <Pressable
            onPress={onSubmit}
            disabled={submitting}
            style={{ backgroundColor: submitting ? '#93c5fd' : '#2563eb', padding: 12, borderRadius: 8 }}
          >
            <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>
              {submitting ? 'Đang xử lý...' : isRegister ? 'Đăng ký' : 'Đăng nhập'}
            </Text>
          </Pressable>
          <Pressable onPress={() => setIsRegister((v) => !v)} style={{ paddingVertical: 4 }}>
            <Text style={{ textAlign: 'center', color: '#2563eb', fontWeight: '600' }}>
              {isRegister ? 'Đã có tài khoản? Đăng nhập' : 'Chưa có tài khoản? Đăng ký ngay'}
            </Text>
          </Pressable>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}
