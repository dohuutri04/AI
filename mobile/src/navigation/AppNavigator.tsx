import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import Ionicons from '@expo/vector-icons/Ionicons';
import { DefaultTheme, DarkTheme } from '@react-navigation/native';
import React from 'react';
import { ActivityIndicator, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useAuth } from '../context/AuthContext';
import { useAppTheme } from '../context/ThemeContext';
import { AuthScreen } from '../screens/AuthScreen';
import { CourseDetailScreen } from '../screens/CourseDetailScreen';
import { CoursesScreen } from '../screens/CoursesScreen';
import { DashboardScreen } from '../screens/DashboardScreen';
import { LeaderboardScreen } from '../screens/LeaderboardScreen';
import { LearningScreen } from '../screens/LearningScreen';
import { RecruitmentScreen } from '../screens/RecruitmentScreen';
import { ProfileScreen } from '../screens/ProfileScreen';

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

function tabIcon(routeName: string, focused: boolean) {
  const color = focused ? '#2563eb' : '#64748b';
  const size = 20;
  if (routeName === 'Dashboard') return <Ionicons name={focused ? 'grid' : 'grid-outline'} color={color} size={size} />;
  if (routeName === 'Courses') return <Ionicons name={focused ? 'book' : 'book-outline'} color={color} size={size} />;
  if (routeName === 'Learning') return <Ionicons name={focused ? 'school' : 'school-outline'} color={color} size={size} />;
  if (routeName === 'Leaderboard') return <Ionicons name={focused ? 'trophy' : 'trophy-outline'} color={color} size={size} />;
  if (routeName === 'Recruitment') return <Ionicons name={focused ? 'briefcase' : 'briefcase-outline'} color={color} size={size} />;
  return <Ionicons name={focused ? 'person' : 'person-outline'} color={color} size={size} />;
}

function MainTabs() {
  const insets = useSafeAreaInsets();
  const bottomPad = Math.max(8, insets.bottom);
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        headerStyle: { backgroundColor: '#f8fafc' },
        headerTitleStyle: { fontWeight: '700' },
        tabBarStyle: {
          height: 58 + bottomPad,
          paddingBottom: bottomPad,
          paddingTop: 6,
          backgroundColor: '#ffffff',
          borderTopWidth: 1,
          borderTopColor: '#e2e8f0',
        },
        tabBarHideOnKeyboard: true,
        tabBarAllowFontScaling: false,
        tabBarLabelStyle: { fontSize: 11, fontWeight: '600' },
        tabBarActiveTintColor: '#2563eb',
        tabBarInactiveTintColor: '#64748b',
        tabBarIcon: ({ focused }) => tabIcon(route.name, focused),
      })}
    >
      <Tab.Screen name="Dashboard" component={DashboardScreen} options={{ title: 'Tổng quan' }} />
      <Tab.Screen name="Courses" component={CoursesScreen} options={{ title: 'Khóa học' }} />
      <Tab.Screen name="Learning" component={LearningScreen} options={{ title: 'Học tập' }} />
      <Tab.Screen name="Leaderboard" component={LeaderboardScreen} options={{ title: 'Xếp hạng' }} />
      <Tab.Screen name="Recruitment" component={RecruitmentScreen} options={{ title: 'Tuyển GV' }} />
      <Tab.Screen name="Profile" component={ProfileScreen} options={{ title: 'Hồ sơ' }} />
    </Tab.Navigator>
  );
}

export function AppNavigator() {
  const { user, loading } = useAuth();
  const { theme } = useAppTheme();
  const navTheme = theme.mode === 'dark' ? DarkTheme : DefaultTheme;
  if (loading) {
    return (
      <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: theme.bg }}>
        <ActivityIndicator size="large" color={theme.primary} />
      </View>
    );
  }
  return (
    <NavigationContainer theme={navTheme}>
      <Stack.Navigator>
        {!user ? (
          <Stack.Screen name="Auth" component={AuthScreen} options={{ headerShown: false }} />
        ) : (
          <>
            <Stack.Screen name="Main" component={MainTabs} options={{ headerShown: false }} />
            <Stack.Screen name="CourseDetail" component={CourseDetailScreen} options={{ title: 'Chi tiết khóa học' }} />
          </>
        )}
      </Stack.Navigator>
    </NavigationContainer>
  );
}
