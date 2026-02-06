'use client';

import { useState } from 'react';
import { interactiveApi } from '@/lib/api';
import type { InteractiveElement } from '@/types';
import { Pause, Send, ArrowRight } from 'lucide-react';

interface Props {
  element: InteractiveElement;
  onDismiss: () => void;
}

export default function PauseOverlay({ element, onDismiss }: Props) {
  const pause = element.pause_question;
  if (!pause) return null;

  const [reflection, setReflection] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const [suggestedAnswer, setSuggestedAnswer] = useState<string | null>(null);

  const handleSubmit = async () => {
    if (!reflection.trim()) return;
    try {
      const res = await interactiveApi.submitPause(element.id, { reflection });
      setSuggestedAnswer(res.data.suggested_answer);
    } catch {
      setSuggestedAnswer('Take a moment to think about your answer and discuss with fellow learners.');
    }
    setSubmitted(true);
  };

  return (
    <div className="absolute inset-0 bg-black/80 flex items-center justify-center z-20 p-4">
      <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl">
        <div className="flex items-center gap-2 mb-4">
          <div className="p-2 bg-purple-100 rounded-lg">
            <Pause className="h-5 w-5 text-purple-600" />
          </div>
          <div>
            <h3 className="font-semibold text-gray-900">{element.title}</h3>
            <p className="text-xs text-gray-500">Pause & Reflect</p>
          </div>
        </div>

        <p className="text-gray-800 leading-relaxed mb-4">{pause.question_text}</p>

        {!submitted ? (
          <>
            <textarea
              value={reflection}
              onChange={(e) => setReflection(e.target.value)}
              className="w-full h-28 border rounded-lg p-3 text-sm focus:ring-2 focus:ring-purple-500 outline-none resize-none"
              placeholder="Write your thoughts here..."
            />
            <div className="flex justify-between mt-4">
              <button onClick={onDismiss} className="text-sm text-gray-500 hover:text-gray-700">
                Skip for now
              </button>
              <button
                onClick={handleSubmit}
                disabled={!reflection.trim()}
                className="flex items-center gap-2 bg-purple-600 text-white px-5 py-2 rounded-lg font-medium hover:bg-purple-700 disabled:opacity-50 transition"
              >
                <Send className="h-4 w-4" /> Submit Reflection
              </button>
            </div>
          </>
        ) : (
          <>
            <div className="bg-gray-50 rounded-lg p-4 mb-4">
              <p className="text-sm text-gray-500 mb-1">Your reflection:</p>
              <p className="text-sm text-gray-700 italic">&ldquo;{reflection}&rdquo;</p>
            </div>
            {suggestedAnswer && (
              <div className="bg-purple-50 rounded-lg p-4 mb-4">
                <p className="text-sm font-medium text-purple-800 mb-1">💡 Consider this:</p>
                <p className="text-sm text-purple-700">{suggestedAnswer}</p>
              </div>
            )}
            {pause.discussion_prompt && (
              <p className="text-sm text-gray-500 italic mb-4">{pause.discussion_prompt}</p>
            )}
            <button
              onClick={onDismiss}
              className="w-full flex items-center justify-center gap-2 bg-purple-600 text-white py-2.5 rounded-lg font-medium hover:bg-purple-700 transition"
            >
              Continue Watching <ArrowRight className="h-4 w-4" />
            </button>
          </>
        )}
      </div>
    </div>
  );
}
