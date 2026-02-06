import Link from 'next/link';
import { BookOpen, Play, Code, Award, TrendingUp, CheckCircle, Zap, Users } from 'lucide-react';

export default function HomePage() {
  return (
    <>
      {/* Hero */}
      <section className="relative overflow-hidden bg-gradient-to-br from-indigo-600 via-indigo-700 to-purple-800 text-white">
        <div className="absolute inset-0 bg-[url('/grid.svg')] opacity-10" />
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 md:py-28 relative">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 bg-white/10 backdrop-blur px-4 py-1.5 rounded-full text-sm mb-6">
              <Zap className="h-4 w-4 text-yellow-300" />
              <span>Interactive learning that actually works</span>
            </div>
            <h1 className="text-4xl md:text-6xl font-bold leading-tight mb-6">
              Stop Watching.<br />
              <span className="text-indigo-200">Start Doing.</span>
            </h1>
            <p className="text-lg md:text-xl text-indigo-100 mb-8 max-w-2xl leading-relaxed">
              Dosera pauses videos at the perfect moment for quizzes, code challenges, and hands-on exercises. 
              Learn by practicing — not just watching.
            </p>
            <div className="flex flex-col sm:flex-row gap-4">
              <Link href="/register" className="inline-flex items-center justify-center gap-2 bg-white text-indigo-700 font-semibold px-6 py-3 rounded-lg hover:bg-indigo-50 transition">
                Start Learning Free
              </Link>
              <Link href="/courses" className="inline-flex items-center justify-center gap-2 border border-white/30 text-white font-semibold px-6 py-3 rounded-lg hover:bg-white/10 transition">
                <Play className="h-5 w-5" /> Browse Courses
              </Link>
            </div>
            <div className="flex items-center gap-6 mt-8 text-sm text-indigo-200">
              <span className="flex items-center gap-1"><CheckCircle className="h-4 w-4" /> Free 7-day trial</span>
              <span className="flex items-center gap-1"><CheckCircle className="h-4 w-4" /> No credit card required</span>
              <span className="flex items-center gap-1"><CheckCircle className="h-4 w-4" /> Cancel anytime</span>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-14">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Learning That Sticks
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Traditional courses have 15% completion rates. Dosera&apos;s interactive approach keeps you engaged and practicing.
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            {[
              {
                icon: Play,
                title: 'Watch Expert Instruction',
                description: 'High-quality video lessons from industry professionals. Adaptive streaming adjusts to your connection.',
                color: 'bg-blue-100 text-blue-600',
              },
              {
                icon: Code,
                title: 'Practice Immediately',
                description: 'Videos pause at key moments for quizzes and code challenges. Practice while concepts are fresh.',
                color: 'bg-purple-100 text-purple-600',
              },
              {
                icon: Award,
                title: 'Prove Your Skills',
                description: 'Earn certificates with unique verification codes. Share them on LinkedIn and your resume.',
                color: 'bg-green-100 text-green-600',
              },
            ].map((item) => (
              <div key={item.title} className="bg-white rounded-xl p-8 shadow-sm border hover:shadow-md transition">
                <div className={`inline-flex p-3 rounded-lg ${item.color} mb-5`}>
                  <item.icon className="h-6 w-6" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-3">{item.title}</h3>
                <p className="text-gray-600 leading-relaxed">{item.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Stats */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            {[
              { value: '50K+', label: 'Active Learners', icon: Users },
              { value: '200+', label: 'Interactive Courses', icon: BookOpen },
              { value: '85%', label: 'Completion Rate', icon: TrendingUp },
              { value: '12K+', label: 'Certificates Issued', icon: Award },
            ].map((stat) => (
              <div key={stat.label}>
                <stat.icon className="h-8 w-8 text-indigo-600 mx-auto mb-2" />
                <p className="text-3xl font-bold text-gray-900">{stat.value}</p>
                <p className="text-sm text-gray-500 mt-1">{stat.label}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Interactive Demo */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-6">
                Videos That Pause for You to Practice
              </h2>
              <p className="text-lg text-gray-600 mb-8 leading-relaxed">
                When a key concept is taught, the video automatically pauses and presents a quiz, code challenge, 
                or reflective exercise. You can&apos;t just skip ahead — you learn by doing.
              </p>
              <ul className="space-y-4">
                {[
                  'Multiple choice quizzes with instant feedback',
                  'In-browser code challenges with test cases',
                  'Pause-and-reflect questions for deeper understanding',
                  'Progress tracking with streaks and achievements',
                ].map((feature) => (
                  <li key={feature} className="flex items-start gap-3">
                    <CheckCircle className="h-5 w-5 text-green-500 mt-0.5 shrink-0" />
                    <span className="text-gray-700">{feature}</span>
                  </li>
                ))}
              </ul>
            </div>
            <div className="bg-gray-900 rounded-2xl p-6 shadow-2xl">
              <div className="flex items-center gap-2 mb-4">
                <div className="w-3 h-3 rounded-full bg-red-400" />
                <div className="w-3 h-3 rounded-full bg-yellow-400" />
                <div className="w-3 h-3 rounded-full bg-green-400" />
                <span className="text-gray-400 text-xs ml-2">lesson-player.tsx</span>
              </div>
              <div className="bg-gray-800 rounded-lg p-4 space-y-3">
                <div className="h-40 bg-gradient-to-br from-indigo-900 to-purple-900 rounded-lg flex items-center justify-center">
                  <Play className="h-12 w-12 text-white/80" />
                </div>
                <div className="bg-indigo-600 rounded-lg p-4 text-white">
                  <p className="text-sm font-semibold mb-2">⏸ Quiz Time!</p>
                  <p className="text-sm text-indigo-100 mb-3">What does the &apos;S&apos; in SOLID stand for?</p>
                  <div className="space-y-2">
                    <div className="bg-white/10 rounded px-3 py-2 text-sm cursor-pointer hover:bg-white/20">A) Single Responsibility Principle</div>
                    <div className="bg-white/10 rounded px-3 py-2 text-sm cursor-pointer hover:bg-white/20">B) Simple Responsibility Principle</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-indigo-600 text-white text-center">
        <div className="max-w-3xl mx-auto px-4">
          <h2 className="text-3xl md:text-4xl font-bold mb-6">
            Ready to Learn by Doing?
          </h2>
          <p className="text-lg text-indigo-100 mb-8">
            Join thousands of learners who chose practice over passive watching. Start your free trial today.
          </p>
          <Link href="/register" className="inline-flex items-center gap-2 bg-white text-indigo-700 font-semibold px-8 py-4 rounded-lg text-lg hover:bg-indigo-50 transition">
            Start Free Trial
          </Link>
        </div>
      </section>
    </>
  );
}
