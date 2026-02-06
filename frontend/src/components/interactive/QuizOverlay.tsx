'use client';

import { useState } from 'react';
import { interactiveApi } from '@/lib/api';
import type { InteractiveElement, QuizQuestion } from '@/types';
import { CheckCircle, XCircle, HelpCircle, ArrowRight } from 'lucide-react';

interface Props {
  element: InteractiveElement;
  onDismiss: () => void;
}

export default function QuizOverlay({ element, onDismiss }: Props) {
  const questions = element.quiz_questions || [];
  const [currentQ, setCurrentQ] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);
  const [result, setResult] = useState<{ is_correct: boolean; explanation?: string; correct_answer?: string | string[] } | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [score, setScore] = useState(0);

  const question = questions[currentQ];
  if (!question) return null;

  const handleSubmit = async () => {
    if (!selected) return;
    setSubmitting(true);
    try {
      const res = await interactiveApi.submitQuiz(element.id, {
        question_id: question.id,
        answer: selected,
      });
      setResult(res.data.result);
      if (res.data.result.is_correct) setScore(s => s + 1);
    } catch {
      // Offline fallback
      const isCorrect = selected === question.correct_answer;
      setResult({ is_correct: isCorrect, explanation: '' });
      if (isCorrect) setScore(s => s + 1);
    } finally {
      setSubmitting(false);
    }
  };

  const handleNext = () => {
    if (currentQ < questions.length - 1) {
      setCurrentQ(q => q + 1);
      setSelected(null);
      setResult(null);
    } else {
      onDismiss();
    }
  };

  return (
    <div className="absolute inset-0 bg-black/80 flex items-center justify-center z-20 p-4">
      <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl">
        {/* Header */}
        <div className="flex items-center gap-2 mb-4">
          <HelpCircle className="h-5 w-5 text-indigo-600" />
          <h3 className="font-semibold text-gray-900">{element.title}</h3>
          <span className="ml-auto text-sm text-gray-500">{currentQ + 1}/{questions.length}</span>
        </div>

        {/* Question */}
        <p className="text-gray-800 mb-4 leading-relaxed">{question.question_text}</p>

        {/* Options */}
        <div className="space-y-2 mb-6">
          {question.options.map(option => {
            let optionClass = 'border-gray-200 hover:border-indigo-300 hover:bg-indigo-50';
            if (selected === option.id && !result) optionClass = 'border-indigo-500 bg-indigo-50';
            if (result) {
              if (option.id === result.correct_answer) optionClass = 'border-green-500 bg-green-50';
              else if (selected === option.id && !result.is_correct) optionClass = 'border-red-500 bg-red-50';
              else optionClass = 'border-gray-200 opacity-60';
            }

            return (
              <button
                key={option.id}
                onClick={() => !result && setSelected(option.id)}
                disabled={!!result}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg border-2 text-left transition ${optionClass}`}
              >
                <span className="h-6 w-6 rounded-full border-2 flex items-center justify-center text-xs font-bold shrink-0">
                  {option.id.toUpperCase()}
                </span>
                <span className="text-sm text-gray-700">{option.text}</span>
                {result && option.id === result.correct_answer && <CheckCircle className="h-5 w-5 text-green-500 ml-auto" />}
                {result && selected === option.id && !result.is_correct && <XCircle className="h-5 w-5 text-red-500 ml-auto" />}
              </button>
            );
          })}
        </div>

        {/* Result / Explanation */}
        {result && (
          <div className={`p-3 rounded-lg mb-4 text-sm ${result.is_correct ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'}`}>
            <p className="font-semibold">{result.is_correct ? '✓ Correct!' : '✗ Not quite.'}</p>
            {result.explanation && <p className="mt-1 text-xs opacity-80">{result.explanation}</p>}
          </div>
        )}

        {/* Actions */}
        <div className="flex justify-between">
          <span className="text-sm text-gray-500">Score: {score}/{questions.length}</span>
          {!result ? (
            <button
              onClick={handleSubmit}
              disabled={!selected || submitting}
              className="flex items-center gap-2 bg-indigo-600 text-white px-5 py-2 rounded-lg font-medium hover:bg-indigo-700 disabled:opacity-50 transition"
            >
              {submitting ? 'Checking...' : 'Submit'}
            </button>
          ) : (
            <button
              onClick={handleNext}
              className="flex items-center gap-2 bg-indigo-600 text-white px-5 py-2 rounded-lg font-medium hover:bg-indigo-700 transition"
            >
              {currentQ < questions.length - 1 ? 'Next' : 'Continue'} <ArrowRight className="h-4 w-4" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
