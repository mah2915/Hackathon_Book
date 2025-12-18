import React, { useState, useEffect, useCallback } from 'react';

interface Question {
  id: string;
  order: number;
  question_text: string;
  options: string[];
}

interface Quiz {
  id: string;
  chapter_id: string;
  title: string;
  description: string | null;
  question_count: number;
  passing_score: number;
  questions: Question[];
}

interface QuestionResult {
  question_id: string;
  question_text: string;
  options: string[];
  correct_answer: number;
  user_answer: number | null;
  is_correct: boolean;
  explanation: string | null;
}

interface QuizResult {
  attempt_id: string;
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

interface QuizWidgetProps {
  /** Chapter slug */
  chapterSlug: string;
  /** API base URL */
  apiBaseUrl?: string;
  /** Whether the quiz modal is open */
  isOpen: boolean;
  /** Callback to close the quiz */
  onClose: () => void;
  /** Callback when quiz is submitted */
  onComplete?: (result: QuizResult) => void;
}

const DEFAULT_API_URL = 'http://localhost:8000';

/**
 * Quiz widget component for taking chapter quizzes.
 */
export default function QuizWidget({
  chapterSlug,
  apiBaseUrl = DEFAULT_API_URL,
  isOpen,
  onClose,
  onComplete,
}: QuizWidgetProps): JSX.Element | null {
  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<QuizResult | null>(null);
  const [startTime] = useState(Date.now());

  // Get auth token
  const getAuthToken = (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  // Fetch quiz
  useEffect(() => {
    if (!isOpen) return;

    const fetchQuiz = async () => {
      setLoading(true);
      setError(null);
      setResult(null);
      setCurrentQuestion(0);
      setAnswers({});

      try {
        const headers: Record<string, string> = {
          'Content-Type': 'application/json',
        };

        const token = getAuthToken();
        if (token) {
          headers['Authorization'] = `Bearer ${token}`;
        }

        const response = await fetch(
          `${apiBaseUrl}/quiz/chapter/${chapterSlug}`,
          { headers }
        );

        if (!response.ok) {
          const data = await response.json();
          throw new Error(data.detail || 'Failed to load quiz');
        }

        const data = await response.json();
        setQuiz(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load quiz');
      } finally {
        setLoading(false);
      }
    };

    fetchQuiz();
  }, [isOpen, chapterSlug, apiBaseUrl]);

  // Handle answer selection
  const handleAnswer = useCallback((questionId: string, optionIndex: number) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: optionIndex,
    }));
  }, []);

  // Navigate to next question
  const handleNext = useCallback(() => {
    if (quiz && currentQuestion < quiz.questions.length - 1) {
      setCurrentQuestion(prev => prev + 1);
    }
  }, [quiz, currentQuestion]);

  // Navigate to previous question
  const handlePrevious = useCallback(() => {
    if (currentQuestion > 0) {
      setCurrentQuestion(prev => prev - 1);
    }
  }, [currentQuestion]);

  // Submit quiz
  const handleSubmit = useCallback(async () => {
    if (!quiz) return;

    const token = getAuthToken();
    if (!token) {
      setError('Please log in to submit the quiz');
      return;
    }

    setSubmitting(true);
    setError(null);

    try {
      const timeTaken = Math.floor((Date.now() - startTime) / 1000);

      const response = await fetch(
        `${apiBaseUrl}/quiz/chapter/${chapterSlug}/submit`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
          },
          body: JSON.stringify({
            answers,
            time_taken: timeTaken,
          }),
        }
      );

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Failed to submit quiz');
      }

      const resultData = await response.json();
      setResult(resultData);
      onComplete?.(resultData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit quiz');
    } finally {
      setSubmitting(false);
    }
  }, [quiz, answers, chapterSlug, apiBaseUrl, startTime, onComplete]);

  // Close and reset
  const handleClose = useCallback(() => {
    setQuiz(null);
    setResult(null);
    setAnswers({});
    setCurrentQuestion(0);
    onClose();
  }, [onClose]);

  if (!isOpen) return null;

  // Modal overlay
  const overlayStyle: React.CSSProperties = {
    position: 'fixed',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    background: 'rgba(0, 0, 0, 0.5)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 1000,
    padding: '1rem',
  };

  const modalStyle: React.CSSProperties = {
    background: 'var(--ifm-background-color)',
    borderRadius: '12px',
    maxWidth: '600px',
    width: '100%',
    maxHeight: '90vh',
    overflow: 'auto',
    boxShadow: '0 10px 40px rgba(0, 0, 0, 0.2)',
  };

  // Loading state
  if (loading) {
    return (
      <div style={overlayStyle} onClick={handleClose}>
        <div style={modalStyle} onClick={e => e.stopPropagation()}>
          <div style={{ padding: '3rem', textAlign: 'center' }}>
            <div className="loading-spinner" />
            <p style={{ marginTop: '1rem', color: 'var(--ifm-color-emphasis-600)' }}>
              Loading quiz...
            </p>
          </div>
        </div>
      </div>
    );
  }

  // Error state
  if (error && !quiz) {
    return (
      <div style={overlayStyle} onClick={handleClose}>
        <div style={modalStyle} onClick={e => e.stopPropagation()}>
          <div style={{ padding: '2rem', textAlign: 'center' }}>
            <h3 style={{ color: 'var(--ifm-color-danger)' }}>Error</h3>
            <p>{error}</p>
            <button
              onClick={handleClose}
              style={{
                padding: '0.5rem 1rem',
                background: 'var(--ifm-color-primary)',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
              }}
            >
              Close
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Result view
  if (result) {
    return (
      <div style={overlayStyle} onClick={handleClose}>
        <div style={modalStyle} onClick={e => e.stopPropagation()}>
          <QuizResultView result={result} onClose={handleClose} />
        </div>
      </div>
    );
  }

  if (!quiz) return null;

  const question = quiz.questions[currentQuestion];
  const answeredCount = Object.keys(answers).length;
  const allAnswered = answeredCount === quiz.questions.length;

  return (
    <div style={overlayStyle} onClick={handleClose}>
      <div style={modalStyle} onClick={e => e.stopPropagation()}>
        {/* Header */}
        <div style={{
          padding: '1rem 1.5rem',
          borderBottom: '1px solid var(--ifm-color-emphasis-200)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}>
          <div>
            <h3 style={{ margin: 0, fontSize: '1.1rem' }}>{quiz.title}</h3>
            <div style={{ fontSize: '0.85rem', color: 'var(--ifm-color-emphasis-600)' }}>
              Question {currentQuestion + 1} of {quiz.questions.length}
            </div>
          </div>
          <button
            onClick={handleClose}
            style={{
              background: 'none',
              border: 'none',
              fontSize: '1.5rem',
              cursor: 'pointer',
              color: 'var(--ifm-color-emphasis-600)',
              padding: '0.25rem',
            }}
            aria-label="Close quiz"
          >
            ×
          </button>
        </div>

        {/* Progress bar */}
        <div style={{
          height: '4px',
          background: 'var(--ifm-color-emphasis-200)',
        }}>
          <div style={{
            height: '100%',
            width: `${((currentQuestion + 1) / quiz.questions.length) * 100}%`,
            background: 'var(--ifm-color-primary)',
            transition: 'width 0.3s ease',
          }} />
        </div>

        {/* Question */}
        <div style={{ padding: '1.5rem' }}>
          <p style={{
            fontSize: '1.1rem',
            fontWeight: 500,
            marginBottom: '1.5rem',
            lineHeight: 1.5,
          }}>
            {question.question_text}
          </p>

          {/* Options */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {question.options.map((option, index) => (
              <button
                key={index}
                onClick={() => handleAnswer(question.id, index)}
                style={{
                  padding: '0.875rem 1rem',
                  background: answers[question.id] === index
                    ? 'var(--ifm-color-primary)'
                    : 'var(--ifm-color-emphasis-100)',
                  color: answers[question.id] === index
                    ? 'white'
                    : 'inherit',
                  border: '1px solid',
                  borderColor: answers[question.id] === index
                    ? 'var(--ifm-color-primary)'
                    : 'var(--ifm-color-emphasis-200)',
                  borderRadius: '8px',
                  cursor: 'pointer',
                  textAlign: 'left',
                  fontSize: '0.95rem',
                  transition: 'all 0.2s',
                }}
              >
                <span style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  width: '24px',
                  height: '24px',
                  borderRadius: '50%',
                  background: answers[question.id] === index
                    ? 'rgba(255,255,255,0.2)'
                    : 'var(--ifm-color-emphasis-200)',
                  marginRight: '0.75rem',
                  fontSize: '0.8rem',
                  fontWeight: 600,
                }}>
                  {String.fromCharCode(65 + index)}
                </span>
                {option}
              </button>
            ))}
          </div>

          {error && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              background: 'var(--ifm-color-danger-lightest)',
              color: 'var(--ifm-color-danger-darkest)',
              borderRadius: '6px',
              fontSize: '0.9rem',
            }}>
              {error}
            </div>
          )}
        </div>

        {/* Navigation */}
        <div style={{
          padding: '1rem 1.5rem',
          borderTop: '1px solid var(--ifm-color-emphasis-200)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}>
          <button
            onClick={handlePrevious}
            disabled={currentQuestion === 0}
            style={{
              padding: '0.5rem 1rem',
              background: 'transparent',
              border: '1px solid var(--ifm-color-emphasis-300)',
              borderRadius: '6px',
              cursor: currentQuestion === 0 ? 'not-allowed' : 'pointer',
              opacity: currentQuestion === 0 ? 0.5 : 1,
            }}
          >
            Previous
          </button>

          <div style={{ fontSize: '0.85rem', color: 'var(--ifm-color-emphasis-600)' }}>
            {answeredCount} / {quiz.questions.length} answered
          </div>

          {currentQuestion < quiz.questions.length - 1 ? (
            <button
              onClick={handleNext}
              style={{
                padding: '0.5rem 1rem',
                background: 'var(--ifm-color-primary)',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: 'pointer',
              }}
            >
              Next
            </button>
          ) : (
            <button
              onClick={handleSubmit}
              disabled={!allAnswered || submitting}
              style={{
                padding: '0.5rem 1rem',
                background: allAnswered ? 'var(--ifm-color-success)' : 'var(--ifm-color-emphasis-300)',
                color: 'white',
                border: 'none',
                borderRadius: '6px',
                cursor: allAnswered && !submitting ? 'pointer' : 'not-allowed',
                opacity: submitting ? 0.7 : 1,
              }}
            >
              {submitting ? 'Submitting...' : 'Submit Quiz'}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

/**
 * Quiz result view component.
 */
function QuizResultView({
  result,
  onClose,
}: {
  result: QuizResult;
  onClose: () => void;
}): JSX.Element {
  const [showDetails, setShowDetails] = useState(false);

  return (
    <div>
      {/* Header */}
      <div style={{
        padding: '2rem',
        textAlign: 'center',
        borderBottom: '1px solid var(--ifm-color-emphasis-200)',
      }}>
        <div style={{
          fontSize: '4rem',
          marginBottom: '1rem',
        }}>
          {result.passed ? '🎉' : '📚'}
        </div>

        <h2 style={{ margin: '0 0 0.5rem 0' }}>
          {result.passed ? 'Congratulations!' : 'Keep Learning!'}
        </h2>

        <p style={{
          color: 'var(--ifm-color-emphasis-600)',
          margin: 0,
        }}>
          {result.passed
            ? 'You passed the quiz!'
            : `You need ${result.passing_score}% to pass. Keep studying!`}
        </p>
      </div>

      {/* Score */}
      <div style={{
        padding: '2rem',
        display: 'flex',
        justifyContent: 'center',
        gap: '3rem',
        flexWrap: 'wrap',
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{
            fontSize: '3rem',
            fontWeight: 700,
            color: result.passed ? 'var(--ifm-color-success)' : 'var(--ifm-color-warning)',
          }}>
            {result.percentage.toFixed(0)}%
          </div>
          <div style={{ color: 'var(--ifm-color-emphasis-600)' }}>Score</div>
        </div>

        <div style={{ textAlign: 'center' }}>
          <div style={{ fontSize: '3rem', fontWeight: 700 }}>
            {result.score}/{result.total_questions}
          </div>
          <div style={{ color: 'var(--ifm-color-emphasis-600)' }}>Correct</div>
        </div>

        {result.time_taken && (
          <div style={{ textAlign: 'center' }}>
            <div style={{ fontSize: '3rem', fontWeight: 700 }}>
              {Math.floor(result.time_taken / 60)}:{(result.time_taken % 60).toString().padStart(2, '0')}
            </div>
            <div style={{ color: 'var(--ifm-color-emphasis-600)' }}>Time</div>
          </div>
        )}
      </div>

      {/* Toggle details */}
      <div style={{ padding: '0 2rem' }}>
        <button
          onClick={() => setShowDetails(!showDetails)}
          style={{
            width: '100%',
            padding: '0.75rem',
            background: 'var(--ifm-color-emphasis-100)',
            border: '1px solid var(--ifm-color-emphasis-200)',
            borderRadius: '6px',
            cursor: 'pointer',
            fontSize: '0.9rem',
          }}
        >
          {showDetails ? 'Hide Details' : 'Show Question Details'}
        </button>
      </div>

      {/* Question details */}
      {showDetails && (
        <div style={{ padding: '1.5rem 2rem' }}>
          {result.questions.map((q, index) => (
            <div
              key={q.question_id}
              style={{
                padding: '1rem',
                marginBottom: '1rem',
                background: q.is_correct
                  ? 'var(--ifm-color-success-lightest)'
                  : 'var(--ifm-color-danger-lightest)',
                borderRadius: '8px',
                borderLeft: `4px solid ${q.is_correct ? 'var(--ifm-color-success)' : 'var(--ifm-color-danger)'}`,
              }}
            >
              <div style={{
                fontWeight: 500,
                marginBottom: '0.75rem',
                display: 'flex',
                alignItems: 'flex-start',
                gap: '0.5rem',
              }}>
                <span>{q.is_correct ? '✓' : '✗'}</span>
                <span>Q{index + 1}: {q.question_text}</span>
              </div>

              <div style={{ fontSize: '0.9rem', marginLeft: '1.5rem' }}>
                <div style={{ marginBottom: '0.25rem' }}>
                  <strong>Your answer:</strong>{' '}
                  {q.user_answer !== null
                    ? `${String.fromCharCode(65 + q.user_answer)}. ${q.options[q.user_answer]}`
                    : 'Not answered'}
                </div>

                {!q.is_correct && (
                  <div style={{ marginBottom: '0.25rem', color: 'var(--ifm-color-success-darkest)' }}>
                    <strong>Correct answer:</strong>{' '}
                    {String.fromCharCode(65 + q.correct_answer)}. {q.options[q.correct_answer]}
                  </div>
                )}

                {q.explanation && (
                  <div style={{
                    marginTop: '0.5rem',
                    padding: '0.5rem',
                    background: 'rgba(255,255,255,0.5)',
                    borderRadius: '4px',
                    fontStyle: 'italic',
                  }}>
                    {q.explanation}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Actions */}
      <div style={{
        padding: '1.5rem 2rem',
        borderTop: '1px solid var(--ifm-color-emphasis-200)',
        display: 'flex',
        justifyContent: 'center',
        gap: '1rem',
      }}>
        <button
          onClick={onClose}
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
          {result.passed ? 'Continue Reading' : 'Try Again Later'}
        </button>
      </div>
    </div>
  );
}
