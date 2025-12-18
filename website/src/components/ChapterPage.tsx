import React, { useState, useEffect, useCallback } from 'react';
import ProgressIndicator from './ProgressIndicator';
import ChatWidget from './ChatWidget';
import TranslateButton from './TranslateButton';
import SummaryCard from './SummaryCard';
import QuizWidget from './QuizWidget';

interface ChapterData {
  id: string;
  order: number;
  title: string;
  slug: string;
  content: string;
  summary?: string;
  estimated_read_time?: number;
  expertise_level: string;
}

interface Navigation {
  previous?: { slug: string; title: string };
  next?: { slug: string; title: string };
}

interface ProgressData {
  completed: boolean;
  last_position: number;
  time_spent: number;
}

interface ChapterPageProps {
  /** Chapter slug from URL */
  slug: string;
  /** API base URL */
  apiBaseUrl?: string;
}

const DEFAULT_API_URL = 'http://localhost:8000';

/**
 * Chapter page component with progress tracking.
 * Fetches chapter content from API and tracks reading progress.
 */
export default function ChapterPage({
  slug,
  apiBaseUrl = DEFAULT_API_URL,
}: ChapterPageProps): JSX.Element {
  const [chapter, setChapter] = useState<ChapterData | null>(null);
  const [navigation, setNavigation] = useState<Navigation>({});
  const [progress, setProgress] = useState<ProgressData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [startTime] = useState(Date.now());

  // Translation state
  const [isTranslated, setIsTranslated] = useState(false);
  const [translatedContent, setTranslatedContent] = useState<string | null>(null);
  const [currentLanguage, setCurrentLanguage] = useState<string | undefined>(undefined);
  const [originalContent, setOriginalContent] = useState<string | null>(null);

  // Quiz state
  const [showQuiz, setShowQuiz] = useState(false);
  const [quizKey, setQuizKey] = useState(0); // Used to force re-fetch summary after quiz

  // Get auth token from localStorage
  const getAuthToken = (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  // Fetch chapter data
  useEffect(() => {
    const fetchChapter = async () => {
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

        const response = await fetch(`${apiBaseUrl}/chapters/${slug}`, {
          headers,
        });

        if (!response.ok) {
          throw new Error(`Failed to fetch chapter: ${response.status}`);
        }

        const data = await response.json();
        setChapter(data.chapter);
        setNavigation(data.navigation);
        setOriginalContent(data.chapter.content);
        // Reset translation state when chapter changes
        setIsTranslated(false);
        setTranslatedContent(null);
        setCurrentLanguage(undefined);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load chapter');
      } finally {
        setLoading(false);
      }
    };

    fetchChapter();
  }, [slug, apiBaseUrl]);

  // Track scroll position and update progress
  const updateProgress = useCallback(async (completed: boolean = false) => {
    const token = getAuthToken();
    if (!token || !chapter) return;

    const scrollPosition = window.scrollY;
    const documentHeight = document.documentElement.scrollHeight - window.innerHeight;
    const position = documentHeight > 0 ? (scrollPosition / documentHeight) * 100 : 0;
    const timeSpentDelta = Math.floor((Date.now() - startTime) / 1000);

    try {
      await fetch(`${apiBaseUrl}/progress/${slug}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          completed,
          last_position: Math.min(100, position),
          time_spent_delta: timeSpentDelta,
        }),
      });
    } catch (err) {
      console.error('Failed to update progress:', err);
    }
  }, [chapter, slug, apiBaseUrl, startTime]);

  // Save progress on unmount or page visibility change
  useEffect(() => {
    const handleVisibilityChange = () => {
      if (document.visibilityState === 'hidden') {
        updateProgress();
      }
    };

    const handleBeforeUnload = () => {
      updateProgress();
    };

    document.addEventListener('visibilitychange', handleVisibilityChange);
    window.addEventListener('beforeunload', handleBeforeUnload);

    return () => {
      document.removeEventListener('visibilitychange', handleVisibilityChange);
      window.removeEventListener('beforeunload', handleBeforeUnload);
      updateProgress();
    };
  }, [updateProgress]);

  // Mark chapter as complete
  const handleMarkComplete = async () => {
    await updateProgress(true);
    setProgress(prev => prev ? { ...prev, completed: true } : { completed: true, last_position: 100, time_spent: 0 });
  };

  // Handle translation loaded
  const handleTranslationLoaded = (content: string, language: string) => {
    setTranslatedContent(content);
    setCurrentLanguage(language);
    setIsTranslated(true);
  };

  // Handle switch back to original
  const handleOriginalRequested = () => {
    setIsTranslated(false);
    setCurrentLanguage(undefined);
  };

  // Handle quiz completion
  const handleQuizComplete = () => {
    // Increment key to force SummaryCard to re-fetch (update quiz stats)
    setQuizKey(prev => prev + 1);
  };

  // Get display content (translated or original)
  const displayContent = isTranslated && translatedContent ? translatedContent : (chapter?.content || '');

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '3rem' }}>
        <div className="loading-spinner" />
        <p style={{ marginTop: '1rem', color: 'var(--ifm-color-emphasis-600)' }}>
          Loading chapter...
        </p>
      </div>
    );
  }

  if (error || !chapter) {
    return (
      <div style={{ textAlign: 'center', padding: '3rem' }}>
        <h2>Failed to load chapter</h2>
        <p style={{ color: 'var(--ifm-color-emphasis-600)' }}>
          {error || 'Chapter not found'}
        </p>
        <a href="/docs/intro" style={{ color: 'var(--ifm-color-primary)' }}>
          Return to Introduction
        </a>
      </div>
    );
  }

  return (
    <div className="chapter-page">
      <ProgressIndicator />

      {/* Chapter header */}
      <header style={{ marginBottom: '2rem' }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'flex-start',
          flexWrap: 'wrap',
          gap: '1rem',
        }}>
          <div>
            <div style={{
              fontSize: '0.85rem',
              color: 'var(--ifm-color-emphasis-600)',
              marginBottom: '0.5rem',
            }}>
              Chapter {chapter.order}
              {chapter.estimated_read_time && (
                <span style={{ marginLeft: '1rem' }}>
                  {chapter.estimated_read_time} min read
                </span>
              )}
            </div>
            <h1 style={{ marginTop: 0, marginBottom: '0.75rem' }}>{chapter.title}</h1>

            {/* Expertise level badge with link to profile */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', flexWrap: 'wrap' }}>
              <span style={{
                display: 'inline-block',
                padding: '0.25rem 0.75rem',
                background: 'var(--ifm-color-primary-lightest)',
                color: 'var(--ifm-color-primary-darkest)',
                borderRadius: '4px',
                fontSize: '0.8rem',
                fontWeight: 500,
              }}>
                {chapter.expertise_level.charAt(0).toUpperCase() + chapter.expertise_level.slice(1)} Level
              </span>
              {getAuthToken() && (
                <a
                  href="/profile"
                  style={{
                    fontSize: '0.75rem',
                    color: 'var(--ifm-color-emphasis-600)',
                    textDecoration: 'none',
                  }}
                >
                  Change level
                </a>
              )}
            </div>
          </div>

          {/* Translation button */}
          <TranslateButton
            chapterSlug={chapter.slug}
            onTranslationLoaded={handleTranslationLoaded}
            onOriginalRequested={handleOriginalRequested}
            isTranslated={isTranslated}
            currentLanguage={currentLanguage}
            apiBaseUrl={apiBaseUrl}
          />
        </div>
      </header>

      {/* Chapter content */}
      <article
        className="markdown"
        dangerouslySetInnerHTML={{ __html: displayContent }}
        dir={isTranslated && currentLanguage === 'ur' ? 'rtl' : 'ltr'}
        style={{
          textAlign: isTranslated && currentLanguage === 'ur' ? 'right' : 'left',
        }}
      />

      {/* Summary Card with Quiz Stats */}
      <SummaryCard
        key={quizKey}
        chapterSlug={chapter.slug}
        apiBaseUrl={apiBaseUrl}
        onStartQuiz={() => setShowQuiz(true)}
      />

      {/* Quiz Modal */}
      <QuizWidget
        chapterSlug={chapter.slug}
        apiBaseUrl={apiBaseUrl}
        isOpen={showQuiz}
        onClose={() => setShowQuiz(false)}
        onComplete={handleQuizComplete}
      />

      {/* Mark complete button */}
      {getAuthToken() && (!progress?.completed) && (
        <div style={{ textAlign: 'center', margin: '2rem 0' }}>
          <button
            onClick={handleMarkComplete}
            style={{
              padding: '0.75rem 1.5rem',
              background: 'var(--ifm-color-primary)',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '1rem',
            }}
          >
            Mark Chapter Complete
          </button>
        </div>
      )}

      {/* Navigation */}
      <nav style={{
        display: 'flex',
        justifyContent: 'space-between',
        marginTop: '3rem',
        paddingTop: '2rem',
        borderTop: '1px solid var(--ifm-color-emphasis-200)',
      }}>
        {navigation.previous ? (
          <a
            href={`/docs/chapters/${navigation.previous.slug}`}
            style={{
              display: 'flex',
              flexDirection: 'column',
              textDecoration: 'none',
            }}
          >
            <span style={{ fontSize: '0.8rem', color: 'var(--ifm-color-emphasis-600)' }}>
              Previous
            </span>
            <span style={{ color: 'var(--ifm-color-primary)', fontWeight: 500 }}>
              {navigation.previous.title}
            </span>
          </a>
        ) : <div />}

        {navigation.next ? (
          <a
            href={`/docs/chapters/${navigation.next.slug}`}
            style={{
              display: 'flex',
              flexDirection: 'column',
              textAlign: 'right',
              textDecoration: 'none',
            }}
          >
            <span style={{ fontSize: '0.8rem', color: 'var(--ifm-color-emphasis-600)' }}>
              Next
            </span>
            <span style={{ color: 'var(--ifm-color-primary)', fontWeight: 500 }}>
              {navigation.next.title}
            </span>
          </a>
        ) : <div />}
      </nav>

      {/* Chat Widget for Q&A */}
      <ChatWidget
        chapterId={chapter.id}
        chapterSlug={chapter.slug}
        apiBaseUrl={apiBaseUrl}
        position="bottom-right"
      />
    </div>
  );
}
