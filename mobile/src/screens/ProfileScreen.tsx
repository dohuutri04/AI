import { useNavigation } from '@react-navigation/native';
import React, { useCallback, useEffect, useState } from 'react';
import {
  ActivityIndicator,
  Pressable,
  RefreshControl,
  ScrollView,
  Text,
  TextInput,
  View,
} from 'react-native';
import { useAuth } from '../context/AuthContext';
import { useAppTheme } from '../context/ThemeContext';
import { useToast } from '../context/ToastContext';
import { api, getApiBaseUrl, getDetectedExpoHostUrl, setApiBaseUrl } from '../services/api';

type SubTab = 'profile' | 'courses' | 'wallet' | 'security' | 'settings';

const SUB_TABS: { key: SubTab; label: string }[] = [
  { key: 'profile', label: '👤 Cá nhân' },
  { key: 'courses', label: '📚 Khóa học' },
  { key: 'wallet', label: '💰 Ví tiền' },
  { key: 'security', label: '🔒 Bảo mật' },
  { key: 'settings', label: '⚙️ Cài đặt' },
];

export function ProfileScreen() {
  const nav = useNavigation<any>();
  const { user, logout, updateLocalUser } = useAuth();
  const { theme, toggleTheme } = useAppTheme();
  const { showToast } = useToast();

  const [tab, setTab] = useState<SubTab>('profile');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  // Profile fields
  const [name, setName] = useState(user?.name || '');
  const [email, setEmail] = useState(user?.email || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [bio, setBio] = useState(user?.bio || '');
  const [walletBalance, setWalletBalance] = useState<number>(Number(user?.wallet_balance || 0));

  // Overview data
  const [enrolledCourses, setEnrolledCourses] = useState<any[]>([]);
  const [createdCourses, setCreatedCourses] = useState<any[]>([]);
  const [walletTxns, setWalletTxns] = useState<any[]>([]);
  const [notifications, setNotifications] = useState<any[]>([]);
  const [unreadNotifs, setUnreadNotifs] = useState(0);
  const [warningHistory, setWarningHistory] = useState<any[]>([]);

  // Wallet form
  const [depositAmount, setDepositAmount] = useState('');
  const [depositBank, setDepositBank] = useState('');
  const [depositNote, setDepositNote] = useState('');
  const [withdrawAmount, setWithdrawAmount] = useState('');
  const [withdrawBankInfo, setWithdrawBankInfo] = useState('');

  // Security form
  const [currentPw, setCurrentPw] = useState('');
  const [newPw, setNewPw] = useState('');
  const [confirmPw, setConfirmPw] = useState('');

  // Settings
  const [apiUrl, setApiUrl] = useState(getApiBaseUrl());
  const detectedUrl = getDetectedExpoHostUrl();

  const loadOverview = useCallback(async () => {
    setRefreshing(true);
    const res = await api.accountOverview();
    if (res.success && res.data) {
      const u = res.data.user;
      if (u) {
        setName(u.name || '');
        setEmail(u.email || '');
        setPhone(u.phone || '');
        setBio(u.bio || '');
        setWalletBalance(Number(u.wallet_balance || 0));
        await updateLocalUser(u);
      }
      setEnrolledCourses(res.data.enrolled_courses || []);
      setCreatedCourses(res.data.created_courses || []);
      setWalletTxns(res.data.wallet_txns || []);
      setNotifications(res.data.notifications || []);
      setUnreadNotifs(res.data.unread_notifications || 0);
      setWarningHistory(res.data.warning_history || []);
    }
    setLoading(false);
    setRefreshing(false);
  }, [updateLocalUser]);

  useEffect(() => {
    loadOverview();
  }, [loadOverview]);

  async function onSaveProfile() {
    const res = await api.updateProfile({ name, email, phone, bio });
    if (!res.success) {
      showToast(res.message || 'Cập nhật thất bại.', 'error');
      return;
    }
    await updateLocalUser({ name, email, phone, bio });
    showToast(res.message || 'Đã cập nhật thông tin cá nhân!', 'success');
  }

  async function onMarkNotifsRead() {
    const res = await api.markNotificationsRead();
    if (res.success) {
      setUnreadNotifs(0);
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: 1 })));
      showToast('Đã đánh dấu tất cả thông báo là đã đọc.', 'success');
    }
  }

  async function onDepositRequest() {
    const amt = Number(depositAmount);
    if (!amt || amt < 10000) {
      showToast('Số tiền nạp tối thiểu là 10.000₫.', 'error');
      return;
    }
    const res = await api.walletDepositRequest(amt, depositBank, depositNote);
    showToast(res.message || (res.success ? 'Đã gửi yêu cầu nạp tiền' : 'Gửi thất bại'), res.success ? 'success' : 'error');
    if (res.success) {
      setDepositAmount('');
      setDepositBank('');
      setDepositNote('');
      loadOverview();
    }
  }

  async function onWithdrawRequest() {
    const amt = Number(withdrawAmount);
    if (!amt || amt < 10000) {
      showToast('Số tiền rút tối thiểu là 10.000₫.', 'error');
      return;
    }
    if (!withdrawBankInfo.trim()) {
      showToast('Nhập thông tin ngân hàng nhận tiền.', 'error');
      return;
    }
    const res = await api.walletWithdrawRequest(amt, withdrawBankInfo.trim());
    showToast(res.message || (res.success ? 'Đã gửi yêu cầu rút tiền' : 'Gửi thất bại'), res.success ? 'success' : 'error');
    if (res.success) {
      setWithdrawAmount('');
      setWithdrawBankInfo('');
      loadOverview();
    }
  }

  async function onChangePassword() {
    const res = await api.changePassword({
      current_password: currentPw,
      new_password: newPw,
      confirm_password: confirmPw,
    });
    showToast(res.message || (res.success ? 'Đổi mật khẩu thành công!' : 'Đổi mật khẩu thất bại'), res.success ? 'success' : 'error');
    if (res.success) {
      setCurrentPw('');
      setNewPw('');
      setConfirmPw('');
    }
  }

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

  const inputStyle = {
    borderWidth: 1,
    borderColor: theme.border,
    borderRadius: 8,
    padding: 10,
    color: theme.text,
    backgroundColor: theme.bg,
  };

  return (
    <ScrollView
      contentContainerStyle={{ padding: 14, gap: 12, paddingBottom: 30 }}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={loadOverview} />}
      style={{ flex: 1, backgroundColor: theme.bg }}
    >
      {/* Header thẻ hồ sơ */}
      <View style={{ backgroundColor: '#1e293b', borderRadius: 14, padding: 14, gap: 4 }}>
        <Text style={{ fontSize: 18, fontWeight: '800', color: '#fff' }}>{name || user?.name || 'Học viên'}</Text>
        <Text style={{ color: '#cbd5e1', fontSize: 13 }}>{email || user?.email || ''}</Text>
        <Text style={{ color: '#86efac', fontSize: 13, fontWeight: '700', marginTop: 4 }}>
          💰 Số dư ví: {walletBalance.toLocaleString()}₫ · 📚 Đã ĐK: {enrolledCourses.length} khóa
        </Text>
      </View>

      {/* Thanh chọn mục */}
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 8 }}>
        {SUB_TABS.map((t) => (
          <Pressable
            key={t.key}
            onPress={() => setTab(t.key)}
            style={{
              paddingVertical: 8,
              paddingHorizontal: 13,
              borderRadius: 999,
              backgroundColor: tab === t.key ? '#2563eb' : theme.card,
              borderWidth: 1,
              borderColor: tab === t.key ? '#2563eb' : theme.border,
            }}
          >
            <Text style={{ color: tab === t.key ? '#fff' : theme.text, fontWeight: '700', fontSize: 12 }}>
              {t.label}{t.key === 'profile' && unreadNotifs > 0 ? ` (${unreadNotifs})` : ''}
            </Text>
          </Pressable>
        ))}
      </ScrollView>

      {loading ? <ActivityIndicator size="large" color="#2563eb" /> : null}

      {/* TAB 1: THÔNG TIN CÁ NHÂN & THÔNG BÁO */}
      {tab === 'profile' ? (
        <View style={{ gap: 12 }}>
          <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 10 }}>
            <Text style={{ fontSize: 16, fontWeight: '800', color: theme.text }}>👤 Thông tin cá nhân</Text>
            <Text style={{ fontSize: 12, fontWeight: '600', color: theme.subtext }}>Họ và tên</Text>
            <TextInput value={name} onChangeText={setName} style={inputStyle} placeholder="Họ và tên" placeholderTextColor={theme.subtext} />
            <Text style={{ fontSize: 12, fontWeight: '600', color: theme.subtext }}>Email</Text>
            <TextInput value={email} onChangeText={setEmail} autoCapitalize="none" keyboardType="email-address" style={inputStyle} placeholder="Email" placeholderTextColor={theme.subtext} />
            <Text style={{ fontSize: 12, fontWeight: '600', color: theme.subtext }}>Số điện thoại</Text>
            <TextInput value={phone} onChangeText={setPhone} keyboardType="phone-pad" style={inputStyle} placeholder="09xxxxxxxx" placeholderTextColor={theme.subtext} />
            <Text style={{ fontSize: 12, fontWeight: '600', color: theme.subtext }}>Giới thiệu bản thân</Text>
            <TextInput value={bio} onChangeText={setBio} multiline numberOfLines={3} style={[inputStyle, { minHeight: 72, textAlignVertical: 'top' }]} placeholder="Mục tiêu học tập, chuyên ngành..." placeholderTextColor={theme.subtext} />
            <Pressable onPress={onSaveProfile} style={{ backgroundColor: '#2563eb', borderRadius: 8, padding: 12 }}>
              <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>💾 Lưu thông tin cá nhân</Text>
            </Pressable>
          </View>

          <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
              <Text style={{ fontSize: 15, fontWeight: '800', color: theme.text }}>🔔 Thông báo ({unreadNotifs} chưa đọc)</Text>
              {unreadNotifs > 0 ? (
                <Pressable onPress={onMarkNotifsRead}>
                  <Text style={{ color: '#2563eb', fontSize: 12, fontWeight: '700' }}>Đánh dấu đã đọc</Text>
                </Pressable>
              ) : null}
            </View>
            {notifications.length === 0 ? (
              <Text style={{ color: theme.subtext, fontSize: 13 }}>Chưa có thông báo nào.</Text>
            ) : (
              notifications.slice(0, 8).map((n) => (
                <View
                  key={n.id}
                  style={{
                    padding: 10,
                    borderRadius: 8,
                    backgroundColor: n.is_read ? theme.bg : '#eff6ff',
                    borderWidth: 1,
                    borderColor: n.is_read ? theme.border : '#bfdbfe',
                  }}
                >
                  <Text style={{ fontWeight: '700', color: theme.text, fontSize: 13 }}>{n.title}</Text>
                  {n.message ? <Text style={{ color: theme.subtext, fontSize: 12, marginTop: 2 }}>{n.message}</Text> : null}
                </View>
              ))
            )}
          </View>
        </View>
      ) : null}

      {/* TAB 2: KHÓA HỌC ĐANG HỌC & KHÓA HỌC TÔI TẠO */}
      {tab === 'courses' ? (
        <View style={{ gap: 12 }}>
          <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
            <Text style={{ fontSize: 16, fontWeight: '800', color: theme.text }}>📚 Khóa học đang học ({enrolledCourses.length})</Text>
            {enrolledCourses.length === 0 ? (
              <Text style={{ color: theme.subtext, fontSize: 13 }}>Bạn chưa đăng ký khóa học nào.</Text>
            ) : (
              enrolledCourses.map((c) => (
                <View key={c.id} style={{ padding: 10, borderRadius: 10, borderWidth: 1, borderColor: theme.border, backgroundColor: theme.bg, gap: 6 }}>
                  <Text style={{ fontWeight: '700', color: theme.text }}>{c.title}</Text>
                  <Text style={{ fontSize: 12, color: theme.subtext }}>
                    👨‍🏫 {c.instructor_name || 'Giảng viên'} · Tiến độ: {c.progress || 0}%
                  </Text>
                  <View style={{ height: 7, borderRadius: 999, backgroundColor: theme.border, overflow: 'hidden' }}>
                    <View style={{ width: `${Math.min(100, Number(c.progress || 0))}%`, height: '100%', backgroundColor: '#22c55e' }} />
                  </View>
                  <View style={{ flexDirection: 'row', gap: 8, marginTop: 2 }}>
                    <Pressable
                      onPress={() => nav.navigate('Learning', { courseId: c.id, lessonId: c.first_lesson_id || undefined })}
                      style={{ flex: 1, backgroundColor: '#2563eb', paddingVertical: 8, borderRadius: 8 }}
                    >
                      <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700', fontSize: 12 }}>▶️ Tiếp tục học</Text>
                    </Pressable>
                    <Pressable
                      onPress={() => nav.navigate('CourseDetail', { courseId: c.id })}
                      style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 8, borderWidth: 1, borderColor: theme.border }}
                    >
                      <Text style={{ color: theme.text, fontWeight: '700', fontSize: 12 }}>Chi tiết</Text>
                    </Pressable>
                  </View>
                </View>
              ))
            )}
          </View>

          {createdCourses.length > 0 ? (
            <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
              <Text style={{ fontSize: 15, fontWeight: '800', color: theme.text }}>👑 Khóa học tôi tạo ({createdCourses.length})</Text>
              {createdCourses.map((c) => (
                <View key={c.id} style={{ padding: 10, borderRadius: 8, borderWidth: 1, borderColor: theme.border, backgroundColor: theme.bg }}>
                  <Text style={{ fontWeight: '700', color: theme.text }}>{c.title}</Text>
                  <Text style={{ fontSize: 12, color: theme.subtext, marginTop: 2 }}>
                    Trạng thái: {c.status} · 👥 {c.total_students || 0} học viên
                  </Text>
                </View>
              ))}
            </View>
          ) : null}

          {warningHistory.length > 0 ? (
            <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: '#fecaca', gap: 6 }}>
              <Text style={{ fontSize: 15, fontWeight: '800', color: '#dc2626' }}>⚠️ Lịch sử cảnh báo giám sát ({warningHistory.length})</Text>
              {warningHistory.slice(0, 5).map((w, idx) => (
                <Text key={idx} style={{ fontSize: 12, color: theme.text }}>
                  • {w.course_title || 'Khóa học'}: {w.reason || `Cảnh báo lần ${w.warning_level || 1}`}
                </Text>
              ))}
            </View>
          ) : null}
        </View>
      ) : null}

      {/* TAB 3: VÍ EDUCONNECT */}
      {tab === 'wallet' ? (
        <View style={{ gap: 12 }}>
          <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
            <Text style={{ fontSize: 16, fontWeight: '800', color: theme.text }}>💰 Số dư hiện tại: {walletBalance.toLocaleString()}₫</Text>
            <Text style={{ fontWeight: '700', fontSize: 13, color: theme.text, marginTop: 4 }}>Gửi yêu cầu nạp tiền</Text>
            <TextInput value={depositAmount} onChangeText={setDepositAmount} keyboardType="numeric" style={inputStyle} placeholder="Số tiền nạp (tối thiểu 10.000)" placeholderTextColor={theme.subtext} />
            <TextInput value={depositBank} onChangeText={setDepositBank} style={inputStyle} placeholder="Ngân hàng chuyển khoản" placeholderTextColor={theme.subtext} />
            <TextInput value={depositNote} onChangeText={setDepositNote} style={inputStyle} placeholder="Nội dung chuyển khoản" placeholderTextColor={theme.subtext} />
            <Pressable onPress={onDepositRequest} style={{ backgroundColor: '#16a34a', borderRadius: 8, padding: 11 }}>
              <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Gửi yêu cầu nạp tiền</Text>
            </Pressable>
          </View>

          <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
            <Text style={{ fontWeight: '700', fontSize: 14, color: theme.text }}>Gửi yêu cầu rút tiền</Text>
            <TextInput value={withdrawAmount} onChangeText={setWithdrawAmount} keyboardType="numeric" style={inputStyle} placeholder="Số tiền muốn rút" placeholderTextColor={theme.subtext} />
            <TextInput value={withdrawBankInfo} onChangeText={setWithdrawBankInfo} style={inputStyle} placeholder="Số TK + Tên ngân hàng + Chủ TK" placeholderTextColor={theme.subtext} />
            <Pressable onPress={onWithdrawRequest} style={{ backgroundColor: '#d97706', borderRadius: 8, padding: 11 }}>
              <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Gửi yêu cầu rút tiền</Text>
            </Pressable>
          </View>

          <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 8 }}>
            <Text style={{ fontSize: 15, fontWeight: '800', color: theme.text }}>📜 Lịch sử giao dịch</Text>
            {walletTxns.length === 0 ? (
              <Text style={{ color: theme.subtext, fontSize: 13 }}>Chưa có giao dịch nào.</Text>
            ) : (
              walletTxns.map((tx) => (
                <View key={tx.id} style={{ paddingVertical: 8, borderBottomWidth: 1, borderColor: theme.border, flexDirection: 'row', justifyContent: 'space-between', gap: 8 }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: theme.text, fontSize: 13 }}>{tx.description || tx.type}</Text>
                    <Text style={{ color: theme.subtext, fontSize: 11 }}>{tx.created_at || ''} {tx.status ? `· ${tx.status}` : ''}</Text>
                  </View>
                  <Text style={{ fontWeight: '800', color: tx.type === 'deposit' ? '#16a34a' : '#dc2626' }}>
                    {tx.type === 'deposit' ? '+' : '-'}{Number(tx.amount || 0).toLocaleString()}₫
                  </Text>
                </View>
              ))
            )}
          </View>
        </View>
      ) : null}

      {/* TAB 4: BẢO MẬT (ĐỔI MẬT KHẨU) */}
      {tab === 'security' ? (
        <View style={{ backgroundColor: theme.card, borderRadius: 12, padding: 14, borderWidth: 1, borderColor: theme.border, gap: 10 }}>
          <Text style={{ fontSize: 16, fontWeight: '800', color: theme.text }}>🔒 Đổi mật khẩu</Text>
          <TextInput value={currentPw} onChangeText={setCurrentPw} secureTextEntry style={inputStyle} placeholder="Mật khẩu hiện tại" placeholderTextColor={theme.subtext} />
          <TextInput value={newPw} onChangeText={setNewPw} secureTextEntry style={inputStyle} placeholder="Mật khẩu mới (tối thiểu 6 ký tự)" placeholderTextColor={theme.subtext} />
          <TextInput value={confirmPw} onChangeText={setConfirmPw} secureTextEntry style={inputStyle} placeholder="Nhập lại mật khẩu mới" placeholderTextColor={theme.subtext} />
          <Pressable onPress={onChangePassword} style={{ backgroundColor: '#2563eb', borderRadius: 8, padding: 12 }}>
            <Text style={{ color: '#fff', textAlign: 'center', fontWeight: '700' }}>Cập nhật mật khẩu</Text>
          </Pressable>
        </View>
      ) : null}

      {/* TAB 5: CÀI ĐẶT KẾT NỐI, GIAO DIỆN & ĐĂNG XUẤT */}
      {tab === 'settings' ? (
        <View style={{ gap: 12 }}>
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
              style={inputStyle}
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
        </View>
      ) : null}
    </ScrollView>
  );
}
