'use client';

import Link from 'next/link';
import { Star, Clock, Users, BookOpen } from 'lucide-react';
import type { Course } from '@/types';
import { formatDuration, formatPrice, formatRating, getDifficultyColor } from '@/lib/utils';

export default function CourseCard({ course }: { course: Course }) {
  return (
    <Link href={`/course/${course.slug}`} className="group block bg-white rounded-xl border hover:shadow-lg transition-shadow overflow-hidden">
      {/* Thumbnail */}
      <div className="aspect-video bg-gradient-to-br from-indigo-500 to-purple-600 relative">
        <div className="absolute inset-0 flex items-center justify-center">
          <BookOpen className="h-12 w-12 text-white/40" />
        </div>
        {course.is_free && (
          <span className="absolute top-3 left-3 bg-green-500 text-white text-xs font-bold px-2 py-0.5 rounded">FREE</span>
        )}
        {course.is_featured && (
          <span className="absolute top-3 right-3 bg-yellow-500 text-white text-xs font-bold px-2 py-0.5 rounded">FEATURED</span>
        )}
      </div>

      {/* Content */}
      <div className="p-4">
        <div className="flex items-center gap-2 mb-2">
          <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${getDifficultyColor(course.difficulty)}`}>
            {course.difficulty}
          </span>
          {course.category_name && (
            <span className="text-xs text-gray-500">{course.category_name}</span>
          )}
        </div>

        <h3 className="font-semibold text-gray-900 group-hover:text-indigo-600 transition-colors line-clamp-2 mb-2">
          {course.title}
        </h3>

        <p className="text-sm text-gray-500 mb-3">
          {course.instructor_name}
        </p>

        {/* Stats row */}
        <div className="flex items-center gap-3 text-sm text-gray-500 mb-3">
          <span className="flex items-center gap-1">
            <Star className="h-4 w-4 text-yellow-400 fill-yellow-400" />
            <span className="font-medium text-gray-700">{formatRating(course.avg_rating)}</span>
            <span>({course.total_reviews})</span>
          </span>
          <span className="flex items-center gap-1">
            <Users className="h-3.5 w-3.5" />
            {course.total_students.toLocaleString()}
          </span>
        </div>

        <div className="flex items-center justify-between">
          <span className="flex items-center gap-1 text-xs text-gray-500">
            <Clock className="h-3.5 w-3.5" />
            {formatDuration(course.total_duration_minutes)}
          </span>
          <span className="font-bold text-gray-900">
            {formatPrice(course.price)}
          </span>
        </div>
      </div>
    </Link>
  );
}
