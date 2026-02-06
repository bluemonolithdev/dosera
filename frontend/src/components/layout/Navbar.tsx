'use client';

import Link from 'next/link';
import { useState } from 'react';
import { useAuthStore } from '@/stores/auth';
import { Menu, X, BookOpen, Search, User, LogOut, LayoutDashboard } from 'lucide-react';

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuthStore();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);

  return (
    <nav className="sticky top-0 z-50 bg-white border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          {/* Logo + Nav Links */}
          <div className="flex items-center gap-8">
            <Link href="/" className="flex items-center gap-2">
              <BookOpen className="h-8 w-8 text-indigo-600" />
              <span className="text-xl font-bold text-gray-900">Dosera</span>
            </Link>
            <div className="hidden md:flex items-center gap-6">
              <Link href="/courses" className="text-gray-600 hover:text-gray-900 text-sm font-medium">
                Courses
              </Link>
              <Link href="/pricing" className="text-gray-600 hover:text-gray-900 text-sm font-medium">
                Pricing
              </Link>
              {isAuthenticated && user?.role === 'instructor' && (
                <Link href="/dashboard/teaching" className="text-gray-600 hover:text-gray-900 text-sm font-medium">
                  Teaching
                </Link>
              )}
            </div>
          </div>

          {/* Search + Auth */}
          <div className="flex items-center gap-4">
            <Link href="/courses" className="hidden sm:flex items-center gap-2 px-3 py-1.5 bg-gray-100 rounded-lg text-gray-500 text-sm hover:bg-gray-200">
              <Search className="h-4 w-4" />
              <span>Search courses...</span>
            </Link>

            {isAuthenticated ? (
              <div className="relative">
                <button
                  onClick={() => setProfileOpen(!profileOpen)}
                  className="flex items-center gap-2 p-1.5 rounded-full hover:bg-gray-100"
                >
                  <div className="h-8 w-8 rounded-full bg-indigo-600 flex items-center justify-center text-white text-sm font-medium">
                    {user?.first_name?.[0]}{user?.last_name?.[0]}
                  </div>
                </button>
                {profileOpen && (
                  <div className="absolute right-0 mt-2 w-56 bg-white rounded-lg shadow-lg border py-1 z-50">
                    <div className="px-4 py-2 border-b">
                      <p className="text-sm font-medium text-gray-900">{user?.full_name}</p>
                      <p className="text-xs text-gray-500">{user?.email}</p>
                    </div>
                    <Link href="/dashboard" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50" onClick={() => setProfileOpen(false)}>
                      <LayoutDashboard className="h-4 w-4" /> Dashboard
                    </Link>
                    <Link href="/dashboard/profile" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:bg-gray-50" onClick={() => setProfileOpen(false)}>
                      <User className="h-4 w-4" /> Profile
                    </Link>
                    <button onClick={() => { logout(); setProfileOpen(false); }} className="flex items-center gap-2 px-4 py-2 text-sm text-red-600 hover:bg-red-50 w-full text-left">
                      <LogOut className="h-4 w-4" /> Sign Out
                    </button>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex items-center gap-3">
                <Link href="/login" className="text-sm font-medium text-gray-600 hover:text-gray-900">
                  Sign In
                </Link>
                <Link href="/register" className="text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 px-4 py-2 rounded-lg">
                  Start Free
                </Link>
              </div>
            )}

            {/* Mobile menu toggle */}
            <button onClick={() => setMobileOpen(!mobileOpen)} className="md:hidden p-2">
              {mobileOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile menu */}
      {mobileOpen && (
        <div className="md:hidden border-t bg-white px-4 py-4 space-y-3">
          <Link href="/courses" className="block text-gray-700 font-medium" onClick={() => setMobileOpen(false)}>Courses</Link>
          <Link href="/pricing" className="block text-gray-700 font-medium" onClick={() => setMobileOpen(false)}>Pricing</Link>
          {isAuthenticated && (
            <Link href="/dashboard" className="block text-gray-700 font-medium" onClick={() => setMobileOpen(false)}>Dashboard</Link>
          )}
        </div>
      )}
    </nav>
  );
}
