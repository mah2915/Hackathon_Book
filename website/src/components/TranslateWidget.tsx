import React, { useState, useEffect } from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

interface Language {
  code: string;
  name: string;
  nativeName: string;
}

const LANGUAGES: Language[] = [
  { code: 'en', name: 'English', nativeName: 'English' },
  { code: 'ur', name: 'Urdu', nativeName: 'اردو' },
  { code: 'hi', name: 'Hindi', nativeName: 'हिन्दी' },
  { code: 'ar', name: 'Arabic', nativeName: 'العربية' },
  { code: 'zh', name: 'Chinese', nativeName: '中文' },
  { code: 'es', name: 'Spanish', nativeName: 'Español' },
  { code: 'fr', name: 'French', nativeName: 'Français' },
];

interface TranslateWidgetProps {
  chapterSlug: string;
}

// Extract text content from HTML, preserving structure markers
function htmlToText(html: string): string {
  const temp = document.createElement('div');
  temp.innerHTML = html;

  // Remove script and style elements
  temp.querySelectorAll('script, style, .translate-widget-container').forEach(el => el.remove());

  let text = '';

  function processNode(node: Node) {
    if (node.nodeType === Node.TEXT_NODE) {
      text += node.textContent;
    } else if (node.nodeType === Node.ELEMENT_NODE) {
      const el = node as HTMLElement;
      const tag = el.tagName.toLowerCase();

      // Add markdown markers for structure
      if (tag === 'h1') text += '\n# ';
      else if (tag === 'h2') text += '\n## ';
      else if (tag === 'h3') text += '\n### ';
      else if (tag === 'li') text += '\n- ';
      else if (tag === 'p') text += '\n\n';
      else if (tag === 'br') text += '\n';
      else if (tag === 'strong' || tag === 'b') text += '**';

      el.childNodes.forEach(child => processNode(child));

      if (tag === 'strong' || tag === 'b') text += '**';
      if (tag === 'h1' || tag === 'h2' || tag === 'h3') text += '\n';
    }
  }

  processNode(temp);
  return text.trim();
}

// Convert markdown to HTML
function markdownToHtml(markdown: string): string {
  let html = markdown
    // Headers
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    // Bold
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    // Italic
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    // Unordered lists
    .replace(/^\s*[-•]\s+(.*)$/gim, '<li>$1</li>')
    // Ordered lists
    .replace(/^\s*\d+\.\s+(.*)$/gim, '<li>$1</li>')
    // Paragraphs
    .replace(/\n\n+/g, '</p><p>')
    .replace(/\n/g, '<br/>');

  html = '<p>' + html + '</p>';

  // Wrap list items
  html = html.replace(/(<li>.*?<\/li>(<br\/>)?)+/g, (match) => {
    return '<ul>' + match.replace(/<br\/>/g, '') + '</ul>';
  });

  // Cleanup
  html = html
    .replace(/<p><\/p>/g, '')
    .replace(/<p>\s*<\/p>/g, '')
    .replace(/<br\/><\/p>/g, '</p>')
    .replace(/<p><br\/>/g, '<p>')
    .replace(/<\/h1><br\/>/g, '</h1>')
    .replace(/<\/h2><br\/>/g, '</h2>')
    .replace(/<\/h3><br\/>/g, '</h3>')
    .replace(/<\/ul><br\/>/g, '</ul>')
    .replace(/<p><h/g, '<h')
    .replace(/<\/h(\d)><\/p>/g, '</h$1>');

  return html;
}

export default function TranslateWidget({ chapterSlug }: TranslateWidgetProps): JSX.Element {
  const { siteConfig } = useDocusaurusContext();
  const apiBaseUrl = (siteConfig.customFields?.apiBaseUrl as string) || 'http://localhost:8000';

  const [isOpen, setIsOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentLanguage, setCurrentLanguage] = useState<Language>(LANGUAGES[0]);
  const [originalHtml, setOriginalHtml] = useState<string | null>(null);
  const [isTranslated, setIsTranslated] = useState(false);

  const getAuthToken = (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  // Get the main content container
  const getContentContainer = (): HTMLElement | null => {
    if (typeof window === 'undefined') return null;
    return document.querySelector('.theme-doc-markdown.markdown') as HTMLElement ||
           document.querySelector('article.markdown') as HTMLElement ||
           document.querySelector('.markdown') as HTMLElement;
  };

  // Save original content on first load
  useEffect(() => {
    const timer = setTimeout(() => {
      const container = getContentContainer();
      if (container && !originalHtml) {
        // Clone and remove translate widget from the saved content
        const clone = container.cloneNode(true) as HTMLElement;
        const widget = clone.querySelector('.translate-widget-container');
        if (widget) widget.remove();
        setOriginalHtml(clone.innerHTML);
      }
    }, 100);
    return () => clearTimeout(timer);
  }, []);

  const selectLanguage = (language: Language) => {
    setIsOpen(false);

    if (language.code === currentLanguage.code) {
      return;
    }

    if (language.code === 'en') {
      restoreOriginal();
      setCurrentLanguage(language);
      return;
    }

    translatePage(language);
  };

  const restoreOriginal = () => {
    const container = getContentContainer();
    if (container && originalHtml) {
      // Keep the translate widget, replace only the content after it
      const widget = container.querySelector('.translate-widget-container');
      if (widget) {
        // Get all siblings after widget
        let sibling = widget.nextSibling;
        while (sibling) {
          const next = sibling.nextSibling;
          container.removeChild(sibling);
          sibling = next;
        }
        // Restore original content after widget
        const temp = document.createElement('div');
        temp.innerHTML = originalHtml;
        // Skip the widget in original
        const origWidget = temp.querySelector('.translate-widget-container');
        if (origWidget) origWidget.remove();
        // Append all children
        while (temp.firstChild) {
          container.appendChild(temp.firstChild);
        }
      } else {
        container.innerHTML = originalHtml;
      }
      container.removeAttribute('dir');
      container.style.textAlign = '';
    }
    setIsTranslated(false);
  };

  const translatePage = async (language: Language) => {
    setIsLoading(true);
    setError(null);

    try {
      const container = getContentContainer();
      if (!container) throw new Error('Content container not found');

      // Save original if not saved
      if (!originalHtml) {
        const clone = container.cloneNode(true) as HTMLElement;
        const widget = clone.querySelector('.translate-widget-container');
        if (widget) widget.remove();
        setOriginalHtml(clone.innerHTML);
      }

      // Extract text content (skip the translate widget)
      const contentClone = container.cloneNode(true) as HTMLElement;
      const widgetInClone = contentClone.querySelector('.translate-widget-container');
      if (widgetInClone) widgetInClone.remove();

      const textContent = htmlToText(contentClone.innerHTML);

      const headers: Record<string, string> = {
        'Content-Type': 'application/json',
      };

      const token = getAuthToken();
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }

      // Use the new direct translation endpoint
      const response = await fetch(`${apiBaseUrl}/chapters/translate`, {
        method: 'POST',
        headers,
        body: JSON.stringify({
          content: textContent,
          language: language.code,
        }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || 'Translation failed');
      }

      const data = await response.json();

      // Convert translated markdown to HTML
      const htmlContent = markdownToHtml(data.content);

      // Replace content after the widget
      const widget = container.querySelector('.translate-widget-container');
      if (widget) {
        // Remove all content after widget
        let sibling = widget.nextSibling;
        while (sibling) {
          const next = sibling.nextSibling;
          container.removeChild(sibling);
          sibling = next;
        }
        // Add translated content
        const translatedDiv = document.createElement('div');
        translatedDiv.className = 'translated-content';
        translatedDiv.innerHTML = htmlContent;
        container.appendChild(translatedDiv);
      } else {
        container.innerHTML = htmlContent;
      }

      // Handle RTL languages
      if (language.code === 'ur' || language.code === 'ar') {
        container.setAttribute('dir', 'rtl');
        container.style.textAlign = 'right';
      } else {
        container.removeAttribute('dir');
        container.style.textAlign = '';
      }

      setCurrentLanguage(language);
      setIsTranslated(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Translation failed');
      setTimeout(() => setError(null), 5000);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="translate-widget-container" style={{ marginBottom: '1.5rem', position: 'relative', zIndex: 1000 }}>
      {/* Language selector bar */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
          padding: '0.75rem 1rem',
          background: '#f0f4f8',
          borderRadius: '8px',
          border: '1px solid #d0d7de',
          flexWrap: 'wrap',
        }}
      >
        <span style={{ fontWeight: 600, color: '#1a1a1a', fontSize: '0.9rem' }}>
          🌐 Language:
        </span>

        <div style={{ position: 'relative', zIndex: 1001 }}>
          <button
            type="button"
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              if (!isLoading) setIsOpen(!isOpen);
            }}
            disabled={isLoading}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '8px 14px',
              background: '#ffffff',
              border: '2px solid #d0d7de',
              borderRadius: '6px',
              cursor: isLoading ? 'wait' : 'pointer',
              fontSize: '0.9rem',
              color: '#1a1a1a',
              minWidth: '190px',
              justifyContent: 'space-between',
              fontWeight: 500,
            }}
          >
            <span>
              {isLoading ? '⏳ Translating...' : `${currentLanguage.name} (${currentLanguage.nativeName})`}
            </span>
            <span style={{ fontSize: '0.65rem', marginLeft: '8px' }}>{isOpen ? '▲' : '▼'}</span>
          </button>

          {/* Dropdown menu */}
          {isOpen && (
            <div
              style={{
                position: 'absolute',
                top: 'calc(100% + 6px)',
                left: 0,
                background: '#ffffff',
                border: '2px solid #d0d7de',
                borderRadius: '8px',
                boxShadow: '0 12px 40px rgba(0,0,0,0.2)',
                overflow: 'hidden',
                minWidth: '230px',
                zIndex: 9999,
              }}
            >
              {LANGUAGES.map((lang, index) => (
                <div
                  key={lang.code}
                  role="button"
                  tabIndex={0}
                  onClick={(e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    selectLanguage(lang);
                  }}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' || e.key === ' ') {
                      e.preventDefault();
                      selectLanguage(lang);
                    }
                  }}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    width: '100%',
                    padding: '12px 16px',
                    background: currentLanguage.code === lang.code ? '#e8f0fe' : '#ffffff',
                    borderBottom: index < LANGUAGES.length - 1 ? '1px solid #eaeef2' : 'none',
                    cursor: 'pointer',
                    fontSize: '0.95rem',
                    color: '#1a1a1a',
                    transition: 'background 0.15s',
                  }}
                  onMouseEnter={(e) => {
                    if (currentLanguage.code !== lang.code) {
                      e.currentTarget.style.background = '#f5f7fa';
                    }
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.background = currentLanguage.code === lang.code ? '#e8f0fe' : '#ffffff';
                  }}
                >
                  <span style={{ fontWeight: currentLanguage.code === lang.code ? 600 : 400 }}>
                    {lang.name}
                  </span>
                  <span style={{ opacity: 0.6, fontSize: '0.9rem' }}>{lang.nativeName}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Loading spinner */}
        {isLoading && (
          <div
            style={{
              width: '22px',
              height: '22px',
              border: '3px solid #2563eb',
              borderTopColor: 'transparent',
              borderRadius: '50%',
              animation: 'translate-spin 0.8s linear infinite',
            }}
          />
        )}

        {/* Translated badge */}
        {isTranslated && !isLoading && (
          <span
            style={{
              padding: '4px 12px',
              background: '#2563eb',
              color: 'white',
              borderRadius: '4px',
              fontSize: '0.8rem',
              fontWeight: 600,
            }}
          >
            ✓ Translated
          </span>
        )}
      </div>

      {/* Error message */}
      {error && (
        <div
          style={{
            marginTop: '0.75rem',
            padding: '0.75rem 1rem',
            background: '#fef2f2',
            color: '#b91c1c',
            borderRadius: '8px',
            fontSize: '0.9rem',
            border: '1px solid #fecaca',
          }}
        >
          ⚠️ {error}
        </div>
      )}

      {/* Backdrop to close dropdown */}
      {isOpen && (
        <div
          style={{
            position: 'fixed',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            zIndex: 998,
          }}
          onClick={() => setIsOpen(false)}
        />
      )}

      <style>{`
        @keyframes translate-spin {
          to { transform: rotate(360deg); }
        }
        .translated-content h1 {
          font-size: 2rem;
          font-weight: 700;
          margin: 1.5rem 0 1rem 0;
          color: var(--ifm-heading-color);
        }
        .translated-content h2 {
          font-size: 1.5rem;
          font-weight: 600;
          margin: 1.5rem 0 0.75rem 0;
          color: var(--ifm-heading-color);
          border-bottom: 1px solid var(--ifm-color-emphasis-300);
          padding-bottom: 0.5rem;
        }
        .translated-content h3 {
          font-size: 1.25rem;
          font-weight: 600;
          margin: 1.25rem 0 0.5rem 0;
          color: var(--ifm-heading-color);
        }
        .translated-content p {
          margin: 1rem 0;
          line-height: 1.7;
        }
        .translated-content ul {
          margin: 1rem 0;
          padding-left: 1.5rem;
        }
        .translated-content li {
          margin: 0.5rem 0;
          line-height: 1.6;
        }
        .translated-content strong {
          font-weight: 600;
        }
      `}</style>
    </div>
  );
}
