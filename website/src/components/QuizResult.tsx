import React, { useState, useEffect } from 'react';

interface QuestionResult {
  question_id: string;
  question_text: string;
  options: string[];
  correct_answer: number;
  user_answer: number | null;
  is_correct: boolean;
  explanation: string | null;
}

interface QuizResultData {
  id: string;
  quiz_id: string;
  quiz_title: string;
  score: number;
  total_questions: number;
  percentage: number;
  passed: boolean;
  passing_score: number;
  time_taken: number | null;
  questions: QuestionResult[];
  created_at: string;
}

interface QuizResultProps {
  /** Attempt ID to load */
  attemptId: string;
  /** API base URL */
  apiBaseUrl?: string;
  /** Callback to go back */
  onBack?: () => void;
}

const DEFAULT_API_URL = 'http://localhost:8000';

/**
 * QuizResult component for viewing a past quiz attempt.
 */
export default function QuizResult({
  attemptId,
  apiBaseUrl = DEFAULT_API_URL,
  onBack,
}: QuizResultProps): JSX.Element {
  const [result, setResult] = useState<QuizResultData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Get auth token
  const getAuthToken = (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  useEffect(() => {
    const fetchResult = async () => {
      setLoading(true);
      setError(null);

      const token = getAuthToken();
      if (!token) {
        setError('Please log in to view results');
        setLoading(false);
        return;
      }

      try {
        const response = await fetch(
          `${apiBaseUrl}/quiz/attempts/${attemptId}`,
          {
            headers: {
              'Authorization': `Bearer ${token}`,
            },
          }
        );

        if (!response.ok) {
          throw new Error('Failed to load quiz result');
        }

        const data = await response.json();
        setResult(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load result');
      } finally {
        setLoading(false);
      }
    };

    fetchResult();
  }, [attemptId, apiBaseUrl]);

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '3rem' }}>
        <div className="loading-spinner" />
        <p style={{ marginTop: '1rem', color: 'var(--ifm-color-emphasis-600)' }}>
          Loading results...
        </p>
      </div>
    );
  }

  if (error || !result) {
    return (
      <div style={{ textAlign: 'center', padding: '3rem' }}>
        <h3 style={{ color: 'var(--ifm-color-danger)' }}>Error</h3>
        <p>{error || 'Result not found'}</p>
        {onBack && (
          <button
            onClick={onBack}
            style={{
              padding: '0.5rem 1rem',
              background: 'var(--ifm-color-primary)',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
            }}
          >
            Go Back
          </button>
        )}
      </div>
    );
  }

  const dateStr = new Date(result.created_at).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });

  return (
    <div style={{ maxWidth: '800px', margin: '0 auto' }}>
      {/* Header */}
      <div style={{
        padding: '2rem',
        background: result.passed
          ? 'var(--ifm-color-success-lightest)'
          : 'var(--ifm-color-warning-lightest)',
        borderRadius: '12px',
        marginBottom: '2rem',
        textAlign: 'center',
      }}>
        <div style={{ fontSize: '3rem', marginBottom: '0.5rem' }}>
          {result.passed ? '🎉' : '📚'}
        </div>

        <h2 style={{ margin: '0 0 0.25rem 0' }}>{result.quiz_title}</h2>
        <p style={{
          margin: 0,
          color: 'var(--ifm-color-emphasis-600)',
          fontSize: '0.9rem',
        }}>
          Completed on {dateStr}
        </p>
      </div>

      {/* Score Summary */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(120px, 1fr))',
        gap: '1rem',
        marginBottom: '2rem',
      }}>
        <ScoreCard
          label="Score"
          value={`${result.percentage.toFixed(0)}%`}
          color={result.passed ? 'var(--ifm-color-success)' : 'var(--ifm-color-warning)'}
        />
        <ScoreCard
          label="Correct"
          value={`${result.score}/${result.total_questions}`}
        />
        <ScoreCard
          label="Status"
          value={result.passed ? 'Passed' : 'Failed'}
          color={result.passed ? 'var(--ifm-color-success)' : 'var(--ifm-color-danger)'}
        />
        {result.time_taken && (
          <ScoreCard
            label="Time"
            value={formatTime(result.time_taken)}
          />
        )}
      </div>

      {/* Questions Review */}
      <h3 style={{ marginBottom: '1rem' }}>Question Review</h3>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {result.questions.map((q, index) => (
          <QuestionReview key={q.question_id} question={q} index={index} />
        ))}
      </div>

      {/* Back button */}
      {onBack && (
        <div style={{ marginTop: '2rem', textAlign: 'center' }}>
          <button
            onClick={onBack}
            style={{
              padding: '0.75rem 1.5rem',
              background: 'var(--ifm-color-primary)',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: 500,
            }}
          >
            Back to Chapter
          </button>
        </div>
      )}
    </div>
  );
}

/**
 * Score card component.
 */
function ScoreCard({
  label,
  value,
  color,
}: {
  label: string;
  value: string;
  color?: string;
}): JSX.Element {
  return (
    <div style={{
      padding: '1rem',
      background: 'var(--ifm-color-emphasis-100)',
      borderRadius: '8px',
      textAlign: 'center',
    }}>
      <div style={{
        fontSize: '1.5rem',
        fontWeight: 700,
        color: color || 'inherit',
      }}>
        {value}
      </div>
      <div style={{
        fontSize: '0.85rem',
        color: 'var(--ifm-color-emphasis-600)',
      }}>
        {label}
      </div>
    </div>
  );
}

/**
 * Question review component.
 */
function QuestionReview({
  question,
  index,
}: {
  question: QuestionResult;
  index: number;
}): JSX.Element {
  const [expanded, setExpanded] = useState(false);

  return (
    <div style={{
      padding: '1rem',
      background: 'var(--ifm-color-emphasis-100)',
      borderRadius: '8px',
      borderLeft: `4px solid ${question.is_correct ? 'var(--ifm-color-success)' : 'var(--ifm-color-danger)'}`,
    }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
          cursor: 'pointer',
        }}
        onClick={() => setExpanded(!expanded)}
      >
        <div style={{ display: 'flex', alignItems: 'flex-start', gap: '0.75rem' }}>
          <span style={{
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            width: '28px',
            height: '28px',
            borderRadius: '50%',
            background: question.is_correct ? 'var(--ifm-color-success)' : 'var(--ifm-color-danger)',
            color: 'white',
            fontSize: '0.9rem',
            fontWeight: 600,
            flexShrink: 0,
          }}>
            {question.is_correct ? '✓' : '✗'}
          </span>
          <div>
            <div style={{ fontWeight: 500, marginBottom: '0.25rem' }}>
              Question {index + 1}
            </div>
            <div style={{
              fontSize: '0.9rem',
              color: 'var(--ifm-color-emphasis-700)',
            }}>
              {question.question_text}
            </div>
          </div>
        </div>
        <span style={{
          fontSize: '1.25rem',
          color: 'var(--ifm-color-emphasis-500)',
          transform: expanded ? 'rotate(180deg)' : 'none',
          transition: 'transform 0.2s',
        }}>
          ▼
        </span>
      </div>

      {expanded && (
        <div style={{
          marginTop: '1rem',
          paddingTop: '1rem',
          borderTop: '1px solid var(--ifm-color-emphasis-200)',
        }}>
          {/* Options */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginBottom: '1rem' }}>
            {question.options.map((option, optIndex) => {
              const isUserAnswer = question.user_answer === optIndex;
              const isCorrect = question.correct_answer === optIndex;

              let backgroundColor = 'transparent';
              let borderColor = 'var(--ifm-color-emphasis-200)';

              if (isCorrect) {
                backgroundColor = 'var(--ifm-color-success-lightest)';
                borderColor = 'var(--ifm-color-success)';
              } else if (isUserAnswer && !isCorrect) {
                backgroundColor = 'var(--ifm-color-danger-lightest)';
                borderColor = 'var(--ifm-color-danger)';
              }

              return (
                <div
                  key={optIndex}
                  style={{
                    padding: '0.625rem 0.875rem',
                    background: backgroundColor,
                    border: `1px solid ${borderColor}`,
                    borderRadius: '6px',
                    fontSize: '0.9rem',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                  }}
                >
                  <span style={{
                    fontWeight: 600,
                    color: 'var(--ifm-color-emphasis-600)',
                  }}>
                    {String.fromCharCode(65 + optIndex)}.
                  </span>
                  <span>{option}</span>
                  {isCorrect && (
                    <span style={{ marginLeft: 'auto', color: 'var(--ifm-color-success)' }}>
                      ✓ Correct
                    </span>
                  )}
                  {isUserAnswer && !isCorrect && (
                    <span style={{ marginLeft: 'auto', color: 'var(--ifm-color-danger)' }}>
                      Your answer
                    </span>
                  )}
                </div>
              );
            })}
          </div>

          {/* Explanation */}
          {question.explanation && (
            <div style={{
              padding: '0.75rem',
              background: 'var(--ifm-color-emphasis-200)',
              borderRadius: '6px',
              fontSize: '0.9rem',
            }}>
              <strong>Explanation:</strong> {question.explanation}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

/**
 * Format seconds to MM:SS.
 */
function formatTime(seconds: number): string {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}:${secs.toString().padStart(2, '0')}`;
}
