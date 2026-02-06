'use client';

import { useState } from 'react';
import { interactiveApi } from '@/lib/api';
import type { InteractiveElement } from '@/types';
import { Code, Play, Lightbulb, CheckCircle, XCircle, ArrowRight } from 'lucide-react';

interface Props {
  element: InteractiveElement;
  onDismiss: () => void;
}

export default function CodeOverlay({ element, onDismiss }: Props) {
  const challenge = element.code_challenge;
  if (!challenge) return null;

  const [code, setCode] = useState(challenge.starter_code);
  const [showHint, setShowHint] = useState(false);
  const [hintIndex, setHintIndex] = useState(0);
  const [result, setResult] = useState<{ all_passed: boolean; test_results?: { input: string; expected: string; passed: boolean }[] } | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleRun = async () => {
    setSubmitting(true);
    try {
      const res = await interactiveApi.submitCode(element.id, {
        code,
        language: challenge.language,
      });
      setResult(res.data);
    } catch {
      setResult({ all_passed: false });
    } finally {
      setSubmitting(false);
    }
  };

  const nextHint = () => {
    setShowHint(true);
    if (hintIndex < challenge.hints.length - 1) setHintIndex(i => i + 1);
  };

  return (
    <div className="absolute inset-0 bg-black/80 flex items-center justify-center z-20 p-4">
      <div className="bg-gray-900 rounded-2xl max-w-3xl w-full shadow-2xl overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 bg-gray-800">
          <div className="flex items-center gap-2">
            <Code className="h-5 w-5 text-indigo-400" />
            <h3 className="font-semibold text-white">{element.title}</h3>
          </div>
          <span className="text-xs bg-indigo-500/20 text-indigo-300 px-2 py-1 rounded">{challenge.language}</span>
        </div>

        <div className="grid md:grid-cols-2 divide-x divide-gray-700">
          {/* Instructions */}
          <div className="p-5">
            <h4 className="text-sm font-semibold text-gray-300 mb-2">Instructions</h4>
            <p className="text-sm text-gray-400 leading-relaxed mb-4">{challenge.instructions}</p>

            {/* Test Cases */}
            <h4 className="text-sm font-semibold text-gray-300 mb-2">Test Cases</h4>
            <div className="space-y-2 mb-4">
              {challenge.test_cases.map((tc, i) => (
                <div key={i} className="bg-gray-800 rounded p-2 text-xs">
                  <span className="text-gray-400">Input:</span> <span className="text-gray-200">{tc.input}</span>
                  <br />
                  <span className="text-gray-400">Expected:</span> <span className="text-gray-200">{tc.expected_output}</span>
                  {result?.test_results?.[i] && (
                    <span className="ml-2">
                      {result.test_results[i].passed ? <CheckCircle className="h-3 w-3 text-green-400 inline" /> : <XCircle className="h-3 w-3 text-red-400 inline" />}
                    </span>
                  )}
                </div>
              ))}
            </div>

            {/* Hints */}
            {challenge.hints.length > 0 && (
              <button onClick={nextHint} className="flex items-center gap-1 text-xs text-yellow-400 hover:text-yellow-300">
                <Lightbulb className="h-3 w-3" />
                {showHint ? `Hint ${hintIndex + 1}/${challenge.hints.length}` : 'Need a hint?'}
              </button>
            )}
            {showHint && (
              <p className="text-xs text-yellow-200 bg-yellow-900/30 rounded p-2 mt-2">{challenge.hints[hintIndex]}</p>
            )}
          </div>

          {/* Code Editor */}
          <div className="p-5">
            <textarea
              value={code}
              onChange={(e) => setCode(e.target.value)}
              className="w-full h-48 bg-gray-800 text-gray-100 font-mono text-sm p-3 rounded-lg border border-gray-700 focus:border-indigo-500 outline-none resize-none"
              spellCheck={false}
            />

            {/* Result */}
            {result && (
              <div className={`mt-3 p-3 rounded-lg text-sm ${result.all_passed ? 'bg-green-900/30 text-green-300' : 'bg-red-900/30 text-red-300'}`}>
                {result.all_passed ? '✓ All tests passed! Great job!' : '✗ Some tests failed. Try again!'}
              </div>
            )}

            {/* Actions */}
            <div className="flex items-center justify-between mt-4">
              <button
                onClick={handleRun}
                disabled={submitting}
                className="flex items-center gap-2 bg-green-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-green-700 disabled:opacity-50 transition"
              >
                <Play className="h-4 w-4" />
                {submitting ? 'Running...' : 'Run Code'}
              </button>
              <button
                onClick={onDismiss}
                className="flex items-center gap-2 text-gray-400 hover:text-white text-sm transition"
              >
                {result?.all_passed ? 'Continue' : 'Skip'} <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
