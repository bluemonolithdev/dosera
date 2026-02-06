'use client';

import { useEffect, useState, useCallback, useRef } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import { coursesApi, interactiveApi, progressApi } from '@/lib/api';
import { useAuthStore } from '@/stores/auth';
import type { Course, Lesson, InteractiveElement, LessonProgress } from '@/types';
import { formatSeconds } from '@/lib/utils';
import { Play, Pause, CheckCircle, ChevronLeft, ChevronRight, BookOpen, Code, HelpCircle, Lock, Menu, X } from 'lucide-react';
import QuizOverlay from '@/components/interactive/QuizOverlay';
import CodeOverlay from '@/components/interactive/CodeOverlay';
import PauseOverlay from '@/components/interactive/PauseOverlay';
import toast from 'react-hot-toast';

export default function LearnPage() {
  const { slug } = useParams<{ slug: string }>();
  const { user } = useAuthStore();
  const [course, setCourse] = useState<Course | null>(null);
  const [currentLesson, setCurrentLesson] = useState<Lesson | null>(null);
  const [elements, setElements] = useState<InteractiveElement[]>([]);
  const [activeElement, setActiveElement] = useState<InteractiveElement | null>(null);
  const [lessonProgress, setLessonProgress] = useState<Map<number, LessonProgress>>(new Map());
  const [playing, setPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [loading, setLoading] = useState(true);
  const triggeredElements = useRef<Set<number>>(new Set());
  const progressInterval = useRef<NodeJS.Timeout | null>(null);

  // Load course
  useEffect(() => {
    if (!slug) return;
    setLoading(true);
    coursesApi.getBySlug(slug).then(res => {
      setCourse(res.data);
      // Set first lesson as current
      const firstLesson = res.data.sections?.[0]?.lessons?.[0];
      if (firstLesson) setCurrentLesson(firstLesson);
    }).catch(() => {}).finally(() => setLoading(false));
  }, [slug]);

  // Load interactive elements when lesson changes
  useEffect(() => {
    if (!currentLesson) return;
    triggeredElements.current.clear();
    setActiveElement(null);
    interactiveApi.getLessonElements(currentLesson.id)
      .then(res => setElements(res.data.results || res.data || []))
      .catch(() => setElements([]));
  }, [currentLesson]);

  // Load lesson progress
  useEffect(() => {
    if (!course) return;
    progressApi.getLessonProgress(course.id)
      .then(res => {
        const data = res.data.results || res.data || [];
        const map = new Map<number, LessonProgress>();
        data.forEach((p: LessonProgress) => map.set(p.lesson, p));
        setLessonProgress(map);
      }).catch(() => {});
  }, [course]);

  // Progress tracking interval
  useEffect(() => {
    if (!currentLesson || !playing) return;
    progressInterval.current = setInterval(() => {
      progressApi.updateWatchPosition({
        lesson_id: currentLesson.id,
        position_seconds: Math.floor(currentTime),
        total_duration_seconds: currentLesson.video_duration_seconds,
      }).catch(() => {});
    }, 5000);
    return () => {
      if (progressInterval.current) clearInterval(progressInterval.current);
    };
  }, [currentLesson, playing, currentTime]);

  // Simulate video playback + check for interactive triggers
  useEffect(() => {
    if (!playing || activeElement) return;
    const timer = setInterval(() => {
      setCurrentTime(prev => {
        const next = prev + 1;
        // Check for interactive triggers
        const trigger = elements.find(
          el => el.trigger_timestamp_seconds === Math.floor(next) && !triggeredElements.current.has(el.id)
        );
        if (trigger) {
          triggeredElements.current.add(trigger.id);
          setActiveElement(trigger);
          setPlaying(false);
        }
        // Auto-complete at end
        if (currentLesson && next >= currentLesson.video_duration_seconds) {
          setPlaying(false);
          handleLessonComplete();
          return currentLesson.video_duration_seconds;
        }
        return next;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [playing, activeElement, elements, currentLesson]);

  const handleLessonComplete = useCallback(() => {
    if (!currentLesson) return;
    progressApi.markLessonComplete(currentLesson.id)
      .then(() => {
        toast.success('Lesson completed! 🎉');
        setLessonProgress(prev => {
          const next = new Map(prev);
          next.set(currentLesson.id, { ...next.get(currentLesson.id)!, is_completed: true } as LessonProgress);
          return next;
        });
      }).catch(() => {});
  }, [currentLesson]);

  const handleElementDismiss = () => {
    setActiveElement(null);
    setPlaying(true);
  };

  const selectLesson = (lesson: Lesson) => {
    setCurrentLesson(lesson);
    setCurrentTime(0);
    setPlaying(false);
  };

  // Get all lessons flat
  const allLessons = course?.sections?.flatMap(s => s.lessons) || [];
  const currentIndex = allLessons.findIndex(l => l.id === currentLesson?.id);
  const prevLesson = currentIndex > 0 ? allLessons[currentIndex - 1] : null;
  const nextLesson = currentIndex < allLessons.length - 1 ? allLessons[currentIndex + 1] : null;

  if (loading) {
    return <div className="flex items-center justify-center h-[80vh]"><div className="animate-spin h-8 w-8 border-4 border-indigo-600 border-t-transparent rounded-full" /></div>;
  }

  if (!course || !user) {
    return <div className="text-center py-20"><p className="text-gray-500">Course not found or not authenticated.</p></div>;
  }

  const progressPct = currentLesson ? (currentTime / currentLesson.video_duration_seconds) * 100 : 0;

  return (
    <div className="flex h-[calc(100vh-64px)] overflow-hidden bg-gray-900">
      {/* Sidebar - Course Curriculum */}
      <div className={`${sidebarOpen ? 'w-80' : 'w-0'} transition-all duration-300 bg-white border-r overflow-y-auto shrink-0`}>
        {sidebarOpen && (
          <div className="p-4">
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-semibold text-gray-900 text-sm truncate">{course.title}</h2>
              <button onClick={() => setSidebarOpen(false)} className="p-1 hover:bg-gray-100 rounded">
                <X className="h-4 w-4" />
              </button>
            </div>
            {course.sections?.map(section => (
              <div key={section.id} className="mb-4">
                <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2">{section.title}</h3>
                {section.lessons.map(lesson => {
                  const prog = lessonProgress.get(lesson.id);
                  const isCurrent = lesson.id === currentLesson?.id;
                  return (
                    <button
                      key={lesson.id}
                      onClick={() => selectLesson(lesson)}
                      className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left text-sm transition ${
                        isCurrent ? 'bg-indigo-50 text-indigo-700' : 'text-gray-700 hover:bg-gray-50'
                      }`}
                    >
                      {prog?.is_completed ? (
                        <CheckCircle className="h-4 w-4 text-green-500 shrink-0" />
                      ) : isCurrent ? (
                        <Play className="h-4 w-4 text-indigo-600 shrink-0" />
                      ) : (
                        <div className="h-4 w-4 rounded-full border-2 border-gray-300 shrink-0" />
                      )}
                      <span className="truncate flex-1">{lesson.title}</span>
                      <span className="text-xs text-gray-400">{formatSeconds(lesson.video_duration_seconds)}</span>
                    </button>
                  );
                })}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Video Player Area */}
        <div className="relative flex-1 bg-black flex items-center justify-center">
          {/* Simulated Video */}
          <div className="text-center">
            {!sidebarOpen && (
              <button onClick={() => setSidebarOpen(true)} className="absolute top-4 left-4 p-2 bg-white/10 rounded-lg hover:bg-white/20 text-white z-10">
                <Menu className="h-5 w-5" />
              </button>
            )}
            <div className="text-white/40 mb-4">
              <BookOpen className="h-16 w-16 mx-auto" />
            </div>
            <h3 className="text-white text-xl font-medium mb-2">{currentLesson?.title}</h3>
            <p className="text-white/60 text-sm max-w-md mx-auto">{currentLesson?.description}</p>

            {/* Play/Pause */}
            <button
              onClick={() => setPlaying(!playing)}
              className="mt-6 p-4 bg-white/10 rounded-full hover:bg-white/20 transition"
            >
              {playing ? <Pause className="h-8 w-8 text-white" /> : <Play className="h-8 w-8 text-white" />}
            </button>

            {/* Interactive element indicators */}
            {elements.length > 0 && (
              <div className="flex items-center justify-center gap-2 mt-4">
                {elements.map(el => (
                  <div key={el.id} className={`flex items-center gap-1 px-2 py-1 rounded text-xs ${
                    triggeredElements.current.has(el.id) ? 'bg-green-500/20 text-green-300' : 'bg-white/10 text-white/50'
                  }`}>
                    {el.element_type === 'quiz' && <HelpCircle className="h-3 w-3" />}
                    {el.element_type === 'code_challenge' && <Code className="h-3 w-3" />}
                    {el.element_type === 'pause_question' && <Pause className="h-3 w-3" />}
                    <span>@ {formatSeconds(el.trigger_timestamp_seconds)}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Interactive Overlays */}
          {activeElement && activeElement.element_type === 'quiz' && (
            <QuizOverlay element={activeElement} onDismiss={handleElementDismiss} />
          )}
          {activeElement && activeElement.element_type === 'code_challenge' && (
            <CodeOverlay element={activeElement} onDismiss={handleElementDismiss} />
          )}
          {activeElement && activeElement.element_type === 'pause_question' && (
            <PauseOverlay element={activeElement} onDismiss={handleElementDismiss} />
          )}
        </div>

        {/* Progress Bar + Controls */}
        <div className="bg-gray-800 px-4 py-3">
          {/* Progress bar */}
          <div className="relative h-1.5 bg-gray-700 rounded-full mb-3 cursor-pointer" onClick={(e) => {
            if (!currentLesson) return;
            const rect = e.currentTarget.getBoundingClientRect();
            const pct = (e.clientX - rect.left) / rect.width;
            setCurrentTime(pct * currentLesson.video_duration_seconds);
          }}>
            <div className="absolute h-full bg-indigo-500 rounded-full transition-all" style={{ width: `${progressPct}%` }} />
            {/* Interactive element markers */}
            {elements.map(el => {
              const pos = currentLesson ? (el.trigger_timestamp_seconds / currentLesson.video_duration_seconds) * 100 : 0;
              return (
                <div key={el.id} className="absolute top-1/2 -translate-y-1/2 w-2 h-2 bg-yellow-400 rounded-full" style={{ left: `${pos}%` }} title={el.title} />
              );
            })}
          </div>

          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <button onClick={() => prevLesson && selectLesson(prevLesson)} disabled={!prevLesson} className="text-white/60 hover:text-white disabled:opacity-30">
                <ChevronLeft className="h-5 w-5" />
              </button>
              <button onClick={() => setPlaying(!playing)} className="text-white hover:text-indigo-400">
                {playing ? <Pause className="h-6 w-6" /> : <Play className="h-6 w-6" />}
              </button>
              <button onClick={() => nextLesson && selectLesson(nextLesson)} disabled={!nextLesson} className="text-white/60 hover:text-white disabled:opacity-30">
                <ChevronRight className="h-5 w-5" />
              </button>
              <span className="text-sm text-white/60 ml-2">
                {formatSeconds(Math.floor(currentTime))} / {currentLesson ? formatSeconds(currentLesson.video_duration_seconds) : '0:00'}
              </span>
            </div>
            <button onClick={handleLessonComplete} className="text-xs text-white/60 hover:text-white border border-white/20 px-3 py-1 rounded">
              Mark Complete
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
