'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { coursesApi } from '@/lib/api';
import { useAuthStore } from '@/stores/auth';
import type { Course, Review } from '@/types';
import { formatDuration, formatPrice, formatRating, getDifficultyColor, formatSeconds } from '@/lib/utils';
import { Star, Clock, Users, BookOpen, Play, CheckCircle, Globe, Award, ChevronDown, ChevronUp, Lock } from 'lucide-react';
import toast from 'react-hot-toast';

export default function CourseDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const router = useRouter();
  const { isAuthenticated } = useAuthStore();
  const [course, setCourse] = useState<Course | null>(null);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [loading, setLoading] = useState(true);
  const [enrolling, setEnrolling] = useState(false);
  const [expandedSections, setExpandedSections] = useState<Set<number>>(new Set([0]));

  useEffect(() => {
    if (!slug) return;
    setLoading(true);
    Promise.all([
      coursesApi.getBySlug(slug),
      coursesApi.getReviews(slug).catch(() => ({ data: { results: [] } })),
    ]).then(([courseRes, reviewRes]) => {
      setCourse(courseRes.data);
      setReviews(reviewRes.data.results || reviewRes.data || []);
    }).catch(() => setCourse(null))
      .finally(() => setLoading(false));
  }, [slug]);

  const handleEnroll = async () => {
    if (!isAuthenticated) {
      router.push('/login');
      return;
    }
    setEnrolling(true);
    try {
      await coursesApi.enroll(slug);
      toast.success('Enrolled successfully!');
      setCourse(c => c ? { ...c, is_enrolled: true } : c);
    } catch {
      toast.error('Failed to enroll');
    } finally {
      setEnrolling(false);
    }
  };

  const toggleSection = (index: number) => {
    setExpandedSections(prev => {
      const next = new Set(prev);
      next.has(index) ? next.delete(index) : next.add(index);
      return next;
    });
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="animate-pulse space-y-6">
          <div className="h-8 bg-gray-200 rounded w-2/3" />
          <div className="h-4 bg-gray-200 rounded w-1/3" />
          <div className="h-64 bg-gray-200 rounded-xl" />
        </div>
      </div>
    );
  }

  if (!course) {
    return (
      <div className="text-center py-20">
        <p className="text-gray-500 text-lg">Course not found</p>
        <Link href="/courses" className="text-indigo-600 hover:underline mt-4 inline-block">Browse courses</Link>
      </div>
    );
  }

  const totalLessons = course.sections?.reduce((acc, s) => acc + s.lessons.length, 0) || course.lesson_count || 0;

  return (
    <>
      {/* Hero Banner */}
      <div className="bg-gray-900 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="grid lg:grid-cols-3 gap-8">
            <div className="lg:col-span-2">
              <div className="flex items-center gap-2 mb-3">
                <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${getDifficultyColor(course.difficulty)}`}>
                  {course.difficulty}
                </span>
                {course.category_name && (
                  <span className="text-sm text-gray-400">{course.category_name}</span>
                )}
              </div>
              <h1 className="text-3xl md:text-4xl font-bold mb-4">{course.title}</h1>
              <p className="text-gray-300 text-lg mb-6 leading-relaxed">{course.short_description || course.description.slice(0, 200)}</p>
              
              <div className="flex flex-wrap items-center gap-4 text-sm text-gray-300 mb-4">
                <span className="flex items-center gap-1">
                  <Star className="h-4 w-4 text-yellow-400 fill-yellow-400" />
                  <span className="font-semibold text-white">{formatRating(course.avg_rating)}</span>
                  ({course.total_reviews} reviews)
                </span>
                <span className="flex items-center gap-1"><Users className="h-4 w-4" /> {course.total_students.toLocaleString()} students</span>
                <span className="flex items-center gap-1"><Clock className="h-4 w-4" /> {formatDuration(course.total_duration_minutes)}</span>
                <span className="flex items-center gap-1"><Globe className="h-4 w-4" /> {course.language.toUpperCase()}</span>
              </div>
              
              <p className="text-sm text-gray-400">
                Created by <span className="text-indigo-300 hover:underline cursor-pointer">{course.instructor_info?.full_name || course.instructor_name}</span>
              </p>
            </div>

            {/* Enroll Card */}
            <div className="bg-white text-gray-900 rounded-xl p-6 shadow-xl self-start">
              <div className="aspect-video bg-gradient-to-br from-indigo-500 to-purple-600 rounded-lg mb-4 flex items-center justify-center">
                <Play className="h-14 w-14 text-white/70" />
              </div>
              <div className="text-3xl font-bold mb-4">{formatPrice(course.price)}</div>
              {course.is_enrolled ? (
                <Link href={`/learn/${course.slug}`} className="block w-full text-center bg-green-600 text-white font-semibold py-3 rounded-lg hover:bg-green-700 transition">
                  Continue Learning
                </Link>
              ) : (
                <button
                  onClick={handleEnroll}
                  disabled={enrolling}
                  className="w-full bg-indigo-600 text-white font-semibold py-3 rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition"
                >
                  {enrolling ? 'Enrolling...' : course.is_free ? 'Enroll for Free' : 'Enroll Now'}
                </button>
              )}
              <ul className="mt-4 space-y-2 text-sm text-gray-600">
                <li className="flex items-center gap-2"><BookOpen className="h-4 w-4" /> {totalLessons} lessons</li>
                <li className="flex items-center gap-2"><Clock className="h-4 w-4" /> {formatDuration(course.total_duration_minutes)} of content</li>
                <li className="flex items-center gap-2"><Award className="h-4 w-4" /> Certificate of completion</li>
                <li className="flex items-center gap-2"><Play className="h-4 w-4" /> Interactive exercises</li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="grid lg:grid-cols-3 gap-10">
          <div className="lg:col-span-2 space-y-10">
            {/* What You'll Learn */}
            {course.what_youll_learn?.length > 0 && (
              <div className="border rounded-xl p-6">
                <h2 className="text-xl font-bold text-gray-900 mb-4">What You&apos;ll Learn</h2>
                <div className="grid sm:grid-cols-2 gap-3">
                  {course.what_youll_learn.map((item, i) => (
                    <div key={i} className="flex items-start gap-2">
                      <CheckCircle className="h-5 w-5 text-green-500 shrink-0 mt-0.5" />
                      <span className="text-sm text-gray-700">{item}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Curriculum */}
            {course.sections && course.sections.length > 0 && (
              <div>
                <h2 className="text-xl font-bold text-gray-900 mb-4">
                  Course Curriculum
                  <span className="text-sm font-normal text-gray-500 ml-2">
                    {course.sections.length} sections · {totalLessons} lessons
                  </span>
                </h2>
                <div className="border rounded-xl overflow-hidden divide-y">
                  {course.sections.map((section, idx) => (
                    <div key={section.id}>
                      <button
                        onClick={() => toggleSection(idx)}
                        className="w-full flex items-center justify-between px-5 py-4 hover:bg-gray-50 transition"
                      >
                        <div className="flex items-center gap-3">
                          {expandedSections.has(idx) ? <ChevronUp className="h-5 w-5 text-gray-400" /> : <ChevronDown className="h-5 w-5 text-gray-400" />}
                          <span className="font-medium text-gray-900">{section.title}</span>
                        </div>
                        <span className="text-sm text-gray-500">{section.lessons.length} lessons</span>
                      </button>
                      {expandedSections.has(idx) && (
                        <div className="bg-gray-50 divide-y divide-gray-100">
                          {section.lessons.map(lesson => (
                            <div key={lesson.id} className="flex items-center justify-between px-5 py-3 pl-12">
                              <div className="flex items-center gap-3">
                                {lesson.is_free_preview ? (
                                  <Play className="h-4 w-4 text-indigo-600" />
                                ) : (
                                  <Lock className="h-4 w-4 text-gray-400" />
                                )}
                                <span className="text-sm text-gray-700">{lesson.title}</span>
                                {lesson.is_free_preview && (
                                  <span className="text-xs text-indigo-600 font-medium">Preview</span>
                                )}
                              </div>
                              <span className="text-xs text-gray-500">{formatSeconds(lesson.video_duration_seconds)}</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Requirements */}
            {course.requirements?.length > 0 && (
              <div>
                <h2 className="text-xl font-bold text-gray-900 mb-4">Requirements</h2>
                <ul className="list-disc pl-5 space-y-2 text-gray-700">
                  {course.requirements.map((req, i) => <li key={i}>{req}</li>)}
                </ul>
              </div>
            )}

            {/* Description */}
            <div>
              <h2 className="text-xl font-bold text-gray-900 mb-4">Description</h2>
              <div className="prose prose-gray max-w-none text-gray-700 leading-relaxed whitespace-pre-line">
                {course.description}
              </div>
            </div>

            {/* Reviews */}
            {reviews.length > 0 && (
              <div>
                <h2 className="text-xl font-bold text-gray-900 mb-4">
                  Reviews
                  <span className="text-sm font-normal text-gray-500 ml-2">({course.total_reviews})</span>
                </h2>
                <div className="space-y-4">
                  {reviews.slice(0, 5).map(review => (
                    <div key={review.id} className="border rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2">
                          <div className="h-8 w-8 rounded-full bg-indigo-100 text-indigo-600 flex items-center justify-center text-sm font-medium">
                            {review.user_name[0]}
                          </div>
                          <div>
                            <p className="text-sm font-medium">{review.user_name}</p>
                            <div className="flex items-center gap-1">
                              {Array.from({ length: 5 }).map((_, i) => (
                                <Star key={i} className={`h-3 w-3 ${i < review.rating ? 'text-yellow-400 fill-yellow-400' : 'text-gray-300'}`} />
                              ))}
                            </div>
                          </div>
                        </div>
                        {review.is_verified && (
                          <span className="text-xs bg-green-50 text-green-600 px-2 py-0.5 rounded-full">Verified</span>
                        )}
                      </div>
                      {review.title && <p className="font-medium text-sm mb-1">{review.title}</p>}
                      <p className="text-sm text-gray-600">{review.content}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Sidebar - Instructor */}
          <div className="space-y-6">
            {course.instructor_info && (
              <div className="border rounded-xl p-6">
                <h3 className="font-semibold text-gray-900 mb-3">Instructor</h3>
                <div className="flex items-center gap-3 mb-3">
                  <div className="h-12 w-12 rounded-full bg-indigo-600 text-white flex items-center justify-center font-semibold">
                    {course.instructor_info.first_name[0]}{course.instructor_info.last_name[0]}
                  </div>
                  <div>
                    <p className="font-medium">{course.instructor_info.full_name}</p>
                    <p className="text-sm text-gray-500">{course.instructor_info.instructor_profile?.headline}</p>
                  </div>
                </div>
                <p className="text-sm text-gray-600 leading-relaxed">{course.instructor_info.bio}</p>
              </div>
            )}

            {/* Tags */}
            {course.tags?.length > 0 && (
              <div className="border rounded-xl p-6">
                <h3 className="font-semibold text-gray-900 mb-3">Tags</h3>
                <div className="flex flex-wrap gap-2">
                  {course.tags.map(tag => (
                    <Link key={tag} href={`/courses?search=${tag}`} className="text-xs bg-gray-100 text-gray-600 px-3 py-1.5 rounded-full hover:bg-gray-200">
                      {tag}
                    </Link>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
