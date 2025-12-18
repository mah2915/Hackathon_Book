import React, { useState, useEffect } from 'react';

interface Language {
  code: string;
  name: string;
}

interface TranslateButtonProps {
  /** Chapter slug for translation */
  chapterSlug: string;
  /** Callback when translation is loaded */
  onTranslationLoaded: (content: string, language: string) => void;
  /** Callback when switching back to original */
  onOriginalRequested: () => void;
  /** Current translation state */
  isTranslated: boolean;
  /** Current language code if translated */
  currentLanguage?: string;
  /** API base URL */
  apiBaseUrl?: string;
}

const DEFAULT_API_URL = 'http://localhost:8000';

const DEFAULT_LANGUAGES: Language[] = [
  { code: 'ur', name: 'Urdu' },
  { code: 'hi', name: 'Hindi' },
  { code: 'ar', name: 'Arabic' },
  { code: 'zh', name: 'Chinese' },
  { code: 'es', name: 'Spanish' },
  { code: 'fr', name: 'French' },
];

/**
 * Translation button component with language selection and loading states.
 * Provides one-click translation to Urdu and other supported languages.
 */
export default function TranslateButton({
  chapterSlug,
  onTranslationLoaded,
  onOriginalRequested,
  isTranslated,
  currentLanguage,
  apiBaseUrl = DEFAULT_API_URL,
}: TranslateButtonProps): JSX.Element {
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showLanguages, setShowLanguages] = useState(false);
  const [languages, setLanguages] = useState<Language[]>(DEFAULT_LANGUAGES);

  // Get auth token
  const getAuthToken = (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  // Fetch available languages on mount
  useEffect(() => {
    const fetchLanguages = async () => {
      try {
        const response = await fetch(`${apiBaseUrl}/chapters/languages`);
        if (response.ok) {
          const data = await response.json();
          setLanguages(data.languages);
        }
      } catch (err) {
        // Use default languages if fetch fails
        console.error('Failed to fetch languages:', err);
      }
    };

    fetchLanguages();
  }, [apiBaseUrl]);

  const handleTranslate = async (languageCode: string) => {
    setIsLoading(true);
    setError(null);
    setShowLanguages(false);

    try {
      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      };

      const token = getAuthToken();
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      const response = await fetch(
        `${apiBaseUrl}/chapters/${chapterSlug}/translate?language=${languageCode}`,
        { headers }
      );

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Translation failed');
      }

      const data = await response.json();
      onTranslationLoaded(data.content, languageCode);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Translation failed');
      // Clear error after 5 seconds
      setTimeout(() => setError(null), 5000);
    } finally {
      setIsLoading(false);
    }
  };

  const handleToggle = () => {
    if (isTranslated) {
      onOriginalRequested();
    } else {
      // Default to Urdu for one-click translation
      handleTranslate('ur');
    }
  };

  const currentLanguageName = currentLanguage
    ? languages.find(l => l.code === currentLanguage)?.name || currentLanguage
    : null;

  return (
    <div style={{ position: 'relative', display: 'inline-block' }}>
      {/* Main translate button */}
      <div style={{ display: 'flex', gap: '4px' }}>
        <button
          onClick={handleToggle}
          disabled={isLoading}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.5rem 1rem',
            background: isTranslated ? 'var(--ifm-color-primary)' : 'var(--ifm-color-emphasis-200)',
            color: isTranslated ? 'white' : 'var(--ifm-color-emphasis-800)',
            border: 'none',
            borderRadius: '6px 0 0 6px',
            cursor: 'pointer',
            fontSize: '0.85rem',
            fontWeight: 500,
            transition: 'all 0.2s',
            opacity: isLoading ? 0.7 : 1,
          }}
          aria-label={isTranslated ? 'Show original' : 'Translate to Urdu'}
        >
          {isLoading ? (
            <>
              <LoadingSpinner />
              <span>Translating...</span>
            </>
          ) : isTranslated ? (
            <>
              <span style={{ fontSize: '1rem' }}>En</span>
              <span>Original</span>
            </>
          ) : (
            <>
              <span style={{ fontSize: '1rem' }}>اردو</span>
              <span>Translate</span>
            </>
          )}
        </button>

        {/* Language dropdown trigger */}
        {!isTranslated && (
          <button
            onClick={() => setShowLanguages(!showLanguages)}
            disabled={isLoading}
            style={{
              padding: '0.5rem',
              background: 'var(--ifm-color-emphasis-200)',
              color: 'var(--ifm-color-emphasis-800)',
              border: 'none',
              borderRadius: '0 6px 6px 0',
              borderLeft: '1px solid var(--ifm-color-emphasis-300)',
              cursor: 'pointer',
              fontSize: '0.75rem',
            }}
            aria-label="Select language"
          >
            ▼
          </button>
        )}
      </div>

      {/* Current language indicator */}
      {isTranslated && currentLanguageName && (
        <div
          style={{
            marginTop: '0.25rem',
            fontSize: '0.75rem',
            color: 'var(--ifm-color-emphasis-600)',
            textAlign: 'center',
          }}
        >
          Showing: {currentLanguageName}
        </div>
      )}

      {/* Language dropdown */}
      {showLanguages && !isLoading && (
        <div
          style={{
            position: 'absolute',
            top: '100%',
            right: 0,
            marginTop: '4px',
            background: 'var(--ifm-background-color)',
            border: '1px solid var(--ifm-color-emphasis-300)',
            borderRadius: '8px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.1)',
            zIndex: 100,
            minWidth: '150px',
            overflow: 'hidden',
          }}
        >
          {languages.map((lang) => (
            <button
              key={lang.code}
              onClick={() => handleTranslate(lang.code)}
              style={{
                display: 'block',
                width: '100%',
                padding: '0.625rem 1rem',
                background: 'transparent',
                border: 'none',
                textAlign: 'left',
                cursor: 'pointer',
                fontSize: '0.85rem',
                borderBottom: '1px solid var(--ifm-color-emphasis-200)',
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.background = 'var(--ifm-color-emphasis-100)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.background = 'transparent';
              }}
            >
              {lang.name}
            </button>
          ))}
        </div>
      )}

      {/* Error message */}
      {error && (
        <div
          style={{
            position: 'absolute',
            top: '100%',
            right: 0,
            marginTop: '4px',
            padding: '0.5rem 0.75rem',
            background: 'var(--ifm-color-danger-lightest)',
            color: 'var(--ifm-color-danger-darkest)',
            borderRadius: '6px',
            fontSize: '0.8rem',
            whiteSpace: 'nowrap',
            zIndex: 100,
          }}
        >
          {error}
        </div>
      )}

      {/* Click outside to close dropdown */}
      {showLanguages && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            zIndex: 99,
          }}
          onClick={() => setShowLanguages(false)}
        />
      )}
    </div>
  );
}

/**
 * Simple loading spinner component.
 */
function LoadingSpinner(): JSX.Element {
  return (
    <div
      style={{
        width: '16px',
        height: '16px',
        border: '2px solid currentColor',
        borderTopColor: 'transparent',
        borderRadius: '50%',
        animation: 'spin 0.8s linear infinite',
      }}
    >
      <style>
        {`
          @keyframes spin {
            to { transform: rotate(360deg); }
          }
        `}
      </style>
    </div>
  );
}
