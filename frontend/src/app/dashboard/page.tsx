'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { useAuthStore } from '@/stores/auth';
import { progressApi, coursesApi } from '@/lib/api';
import type { LearningStats, Enrollment, CourseProgress } from '@/types';
import { BookOpen, Flame, Clock, Award, TrendingUp, Play, Trophy } from 'lucide-react';
import { formatDuration } from '@/lib/utils';

export default function DashboardPage() {
  const { user } = useAuthStore();
  const [stats, setStats] = useState<LearningStats | null>(null);
  const [enrollments, setEnrollments] = useState<Enrollment[]>([]);
  const [courseProgress, setCourseProgress] = useState<CourseProgress[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user) return;
    setLoading(true);
    Promise.all([
      progressApi.getStats().catch(() => ({ data: { stats: null } })),
      coursesApi.getMyEnrollments().catch(() => ({ data: { results: [] } })),
      progressApi.getCourseProgress().catch(() => ({ data: { results: [] } })),
    ]).then(([statsRes, enrollRes, progRes]) => {
      setStats(statsRes.data.stats || statsRes.data);
      setEnrollments(enrollRes.data.results || enrollRes.data || []);
      setCourseProgress(progRes.data.results || progRes.data || []);
    }).finally(() => setLoading(false));
  }, [user]);

  if (!user) {
    return (
      <div className="text-center py-20">
        <p className="text-gray-500">Please <Link href="/login" className="text-indigo-600 hover:underline">sign in</Link> to view your dashboard.</p>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Welcome */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Welcome back, {user.first_name}! 👋</h1>
        <p className="text-gray-500">Here&apos;s your learning progress</p>
      </div>

      {/* Stats Grid */}
      {loading ? (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="animate-pulse bg-gray-100 rounded-xl h-24" />
          ))}
        </div>
      ) : stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <StatCard icon={BookOpen} label="Courses Enrolled" value={stats.total_courses_enrolled} color="bg-blue-50 text-blue-600" />
          <StatCard icon={Flame} label="Day Streak" value={stats.current_streak} color="bg-orange-50 text-orange-600" />
          <StatCard icon={Clock} label="Watch Time" value={formatDuration(stats.total_watch_time_minutes)} color="bg-purple-50 text-purple-600" />
          <StatCard icon={Trophy} label="Total Points" value={stats.total_points} color="bg-green-50 text-green-600" />
        </div>
      )}

      <div className="grid lg:grid-cols-3 gap-8">
        {/* Continue Learning */}
        <div className="lg:col-span-2">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Continue Learning</h2>
          {enrollments.length > 0 ? (
            <div className="space-y-4">
              {enrollments.map(enrollment => {
                const progress = courseProgress.find(p => p.course === enrollment.course);
                const pct = progress ? parseFloat(progress.completion_percentage) : 0;
                return (
                  <Link
                    key={enrollment.id}
                    href={`/learn/${enrollment.course_info.slug}`}
                    className="flex items-center gap-4 bg-white border rounded-xl p-4 hover:shadow-md transition"
                  >
                    <div className="h-16 w-24 rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shrink-0">
                      <Play className="h-6 w-6 text-white/70" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h3 className="font-medium text-gray-900 truncate">{enrollment.course_info.title}</h3>
                      <p className="text-sm text-gray-500">{enrollment.course_info.instructor_name}</p>
                      <div className="mt-2 flex items-center gap-3">
                        <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                          <div className="h-full bg-indigo-600 rounded-full transition-all" style={{ width: `${pct}%` }} />
                        </div>
                        <span className="text-xs text-gray-500 shrink-0">{Math.round(pct)}%</span>
                      </div>
                    </div>
                  </Link>
                );
              })}
            </div>
          ) : (
            <div className="text-center py-12 bg-gray-50 rounded-xl border-2 border-dashed">
              <BookOpen className="h-10 w-10 text-gray-400 mx-auto mb-3" />
              <p className="text-gray-500 mb-4">No courses yet. Start exploring!</p>
              <Link href="/courses" className="text-indigo-600 font-medium hover:underline">Browse Courses</Link>
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Streak */}
          <div className="bg-gradient-to-br from-orange-500 to-red-500 rounded-xl p-6 text-white">
            <Flame className="h-8 w-8 mb-2" />
            <p className="text-3xl font-bold">{stats?.current_streak || 0}</p>
            <p className="text-orange-100 text-sm">Day learning streak</p>
            <p className="text-orange-200 text-xs mt-1">Longest: {stats?.longest_streak || 0} days</p>
          </div>

          {/* Quick Stats */}
          <div className="bg-white border rounded-xl p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Achievements</h3>
            <div className="flex items-center gap-3">
              <Award className="h-8 w-8 text-yellow-500" />
              <div>
                <p className="text-2xl font-bold">{stats?.achievements_count || 0}</p>
                <p className="text-sm text-gray-500">Badges earned</p>
              </div>
            </div>
          </div>

          <div className="bg-white border rounded-xl p-6">
            <h3 className="font-semibold text-gray-900 mb-3">Quick Links</h3>
            <div className="space-y-2">
              <Link href="/courses" className="block text-sm text-indigo-600 hover:underline">Browse more courses →</Link>
              <Link href="/dashboard/profile" className="block text-sm text-indigo-600 hover:underline">Edit profile →</Link>
              <Link href="/pricing" className="block text-sm text-indigo-600 hover:underline">Upgrade plan →</Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, color }: { icon: React.ElementType; label: string; value: string | number; color: string }) {
  return (
    <div className="bg-white border rounded-xl p-4">
      <div className={`inline-flex p-2 rounded-lg ${color} mb-2`}>
        <Icon className="h-5 w-5" />
      </div>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
      <p className="text-sm text-gray-500">{label}</p>
    </div>
  );
}
