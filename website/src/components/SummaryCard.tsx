import React, { useState, useEffect } from 'react';

interface QuizStats {
  quiz_id: string;
  quiz_title: string;
  attempts_count: number;
  best_score: {
    score: number;
    total: number;
    percentage: number;
  } | null;
  latest_score: {
    score: number;
    total: number;
    percentage: number;
  } | null;
  passed: boolean;
}

interface SummaryData {
  chapter_id: string;
  chapter_slug: string;
  chapter_title: string;
  summary: string | null;
  has_quiz: boolean;
  quiz_stats: QuizStats | null;
}

interface SummaryCardProps {
  /** Chapter slug */
  chapterSlug: string;
  /** API base URL */
  apiBaseUrl?: string;
  /** Callback when quiz button is clicked */
  onStartQuiz?: () => void;
}

const DEFAULT_API_URL = 'http://localhost:8000';

/**
 * Summary card component showing chapter summary and quiz stats.
 */
export default function SummaryCard({
  chapterSlug,
  apiBaseUrl = DEFAULT_API_URL,
  onStartQuiz,
}: SummaryCardProps): JSX.Element | null {
  const [data, setData] = useState<SummaryData | null>(null);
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
    const fetchSummary = async () => {
      setLoading(true);
      setError(null);

      try {
        const headers: Record<string, string> = {
          'Content-Type': 'application/json',
        };

        const token = getAuthToken();
        if (token) {
          headers['Authorization'] = `Bearer ${token}`;
        }

        const response = await fetch(
          `${apiBaseUrl}/chapters/${chapterSlug}/summary`,
          { headers }
        );

        if (!response.ok) {
          throw new Error('Failed to fetch summary');
        }

        const result = await response.json();
        setData(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load summary');
      } finally {
        setLoading(false);
      }
    };

    fetchSummary();
  }, [chapterSlug, apiBaseUrl]);

  if (loading) {
    return (
      <div style={{
        padding: '1.5rem',
        background: 'var(--ifm-color-emphasis-100)',
        borderRadius: '8px',
        marginTop: '2rem',
      }}>
        <div style={{ color: 'var(--ifm-color-emphasis-600)' }}>
          Loading summary...
        </div>
      </div>
    );
  }

  if (error || !data) {
    return null; // Silently hide if no summary available
  }

  const { summary, has_quiz, quiz_stats } = data;

  // Don't render if no summary and no quiz
  if (!summary && !has_quiz) {
    return null;
  }

  return (
    <div style={{
      padding: '1.5rem',
      background: 'var(--ifm-color-emphasis-100)',
      borderRadius: '8px',
      marginTop: '2rem',
      border: '1px solid var(--ifm-color-emphasis-200)',
    }}>
      {/* Summary Section */}
      {summary && (
        <div style={{ marginBottom: has_quiz ? '1.5rem' : 0 }}>
          <h3 style={{
            margin: '0 0 0.75rem 0',
            fontSize: '1.1rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}>
            <span style={{ fontSize: '1.25rem' }}>📝</span>
            Chapter Summary
          </h3>
          <p style={{
            margin: 0,
            color: 'var(--ifm-color-emphasis-700)',
            lineHeight: 1.6,
          }}>
            {summary}
          </p>
        </div>
      )}

      {/* Quiz Section */}
      {has_quiz && (
        <div style={{
          paddingTop: summary ? '1.5rem' : 0,
          borderTop: summary ? '1px solid var(--ifm-color-emphasis-200)' : 'none',
        }}>
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '1rem',
          }}>
            <div>
              <h3 style={{
                margin: '0 0 0.5rem 0',
                fontSize: '1.1rem',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
              }}>
                <span style={{ fontSize: '1.25rem' }}>📊</span>
                Chapter Quiz
              </h3>

              {quiz_stats ? (
                <div style={{ fontSize: '0.9rem', color: 'var(--ifm-color-emphasis-600)' }}>
                  {quiz_stats.attempts_count > 0 ? (
                    <>
                      <span>
                        Attempts: {quiz_stats.attempts_count}
                      </span>
                      {quiz_stats.best_score && (
                        <span style={{ marginLeft: '1rem' }}>
                          Best: {quiz_stats.best_score.percentage.toFixed(0)}%
                        </span>
                      )}
                      {quiz_stats.passed && (
                        <span style={{
                          marginLeft: '0.5rem',
                          color: 'var(--ifm-color-success)',
                        }}>
                          ✓ Passed
                        </span>
                      )}
                    </>
                  ) : (
                    <span>Not attempted yet</span>
                  )}
                </div>
              ) : (
                <div style={{ fontSize: '0.9rem', color: 'var(--ifm-color-emphasis-600)' }}>
                  Test your knowledge
                </div>
              )}
            </div>

            <button
              onClick={onStartQuiz}
              style={{
                padding: '0.5rem 1.25rem',
                background: quiz_stats?.passed
                  ? 'var(--ifm-color-success)'
                  : 'var(--ifm-color-primary)',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
                fontWeight: 500,
                fontSize: '0.9rem',
              }}
            >
              {quiz_stats?.attempts_count && quiz_stats.attempts_count > 0
                ? 'Retake Quiz'
                : 'Start Quiz'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
