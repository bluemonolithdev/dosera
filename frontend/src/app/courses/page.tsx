'use client';

import { Suspense, useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import { coursesApi } from '@/lib/api';
import CourseCard from '@/components/course/CourseCard';
import type { Course, Category } from '@/types';
import { Search, SlidersHorizontal, X } from 'lucide-react';

export default function CoursesPage() {
  return (
    <Suspense fallback={<div className="max-w-7xl mx-auto px-4 py-8"><div className="animate-pulse h-96 bg-gray-100 rounded-xl" /></div>}>
      <CoursesContent />
    </Suspense>
  );
}

function CoursesContent() {
  const searchParams = useSearchParams();
  const [courses, setCourses] = useState<Course[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [filters, setFilters] = useState({
    category: searchParams.get('category') || '',
    difficulty: searchParams.get('difficulty') || '',
    is_free: '',
    ordering: '-created_at',
  });
  const [showFilters, setShowFilters] = useState(false);

  useEffect(() => {
    coursesApi.getCategories().then(res => setCategories(res.data)).catch(() => {});
  }, []);

  useEffect(() => {
    setLoading(true);
    const params: Record<string, string> = { ordering: filters.ordering };
    if (search) params.search = search;
    if (filters.category) params.category = filters.category;
    if (filters.difficulty) params.difficulty = filters.difficulty;
    if (filters.is_free) params.is_free = filters.is_free;

    coursesApi.list(params)
      .then(res => setCourses(res.data.results || res.data))
      .catch(() => setCourses([]))
      .finally(() => setLoading(false));
  }, [search, filters]);

  const clearFilters = () => {
    setSearch('');
    setFilters({ category: '', difficulty: '', is_free: '', ordering: '-created_at' });
  };

  const hasActiveFilters = search || filters.category || filters.difficulty || filters.is_free;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Explore Courses</h1>
        <p className="text-gray-600">Interactive courses with quizzes, code challenges, and hands-on practice</p>
      </div>

      {/* Search + Filter Bar */}
      <div className="flex flex-col sm:flex-row gap-4 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
          <input
            type="text"
            placeholder="Search courses..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
          />
        </div>
        <div className="flex gap-3">
          <select
            value={filters.ordering}
            onChange={(e) => setFilters(f => ({ ...f, ordering: e.target.value }))}
            className="border rounded-lg px-3 py-2.5 text-sm focus:ring-2 focus:ring-indigo-500 outline-none"
          >
            <option value="-created_at">Newest</option>
            <option value="-avg_rating">Highest Rated</option>
            <option value="-total_students">Most Popular</option>
            <option value="price">Price: Low → High</option>
            <option value="-price">Price: High → Low</option>
          </select>
          <button
            onClick={() => setShowFilters(!showFilters)}
            className="flex items-center gap-2 border rounded-lg px-4 py-2.5 text-sm hover:bg-gray-50"
          >
            <SlidersHorizontal className="h-4 w-4" />
            Filters
          </button>
        </div>
      </div>

      {/* Filters Panel */}
      {showFilters && (
        <div className="bg-gray-50 rounded-lg p-4 mb-6 grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <label className="text-sm font-medium text-gray-700 mb-1 block">Category</label>
            <select
              value={filters.category}
              onChange={(e) => setFilters(f => ({ ...f, category: e.target.value }))}
              className="w-full border rounded-lg px-3 py-2 text-sm"
            >
              <option value="">All Categories</option>
              {categories.map(cat => (
                <option key={cat.slug} value={cat.slug}>{cat.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-700 mb-1 block">Difficulty</label>
            <select
              value={filters.difficulty}
              onChange={(e) => setFilters(f => ({ ...f, difficulty: e.target.value }))}
              className="w-full border rounded-lg px-3 py-2 text-sm"
            >
              <option value="">All Levels</option>
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>
          <div>
            <label className="text-sm font-medium text-gray-700 mb-1 block">Price</label>
            <select
              value={filters.is_free}
              onChange={(e) => setFilters(f => ({ ...f, is_free: e.target.value }))}
              className="w-full border rounded-lg px-3 py-2 text-sm"
            >
              <option value="">All Prices</option>
              <option value="true">Free Only</option>
              <option value="false">Paid Only</option>
            </select>
          </div>
        </div>
      )}

      {/* Active filters */}
      {hasActiveFilters && (
        <div className="flex items-center gap-2 mb-6">
          <span className="text-sm text-gray-500">Filters:</span>
          {search && <span className="bg-indigo-100 text-indigo-700 text-xs px-2 py-1 rounded-full">&quot;{search}&quot;</span>}
          {filters.category && <span className="bg-indigo-100 text-indigo-700 text-xs px-2 py-1 rounded-full">{filters.category}</span>}
          {filters.difficulty && <span className="bg-indigo-100 text-indigo-700 text-xs px-2 py-1 rounded-full">{filters.difficulty}</span>}
          <button onClick={clearFilters} className="text-xs text-red-600 hover:underline flex items-center gap-1">
            <X className="h-3 w-3" /> Clear all
          </button>
        </div>
      )}

      {/* Results */}
      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="animate-pulse bg-gray-100 rounded-xl h-80" />
          ))}
        </div>
      ) : courses.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {courses.map(course => (
            <CourseCard key={course.id} course={course} />
          ))}
        </div>
      ) : (
        <div className="text-center py-20">
          <p className="text-gray-500 text-lg mb-4">No courses found</p>
          <button onClick={clearFilters} className="text-indigo-600 hover:underline">Clear filters</button>
        </div>
      )}
    </div>
  );
}
