import React, { useState, useEffect } from 'react';

interface ProgressIndicatorProps {
  /** Overall progress percentage (0-100) */
  overallProgress?: number;
  /** Number of completed chapters */
  completedChapters?: number;
  /** Total number of chapters */
  totalChapters?: number;
}

/**
 * Progress indicator component showing reading progress.
 * Displays both a progress bar and chapter completion stats.
 */
export default function ProgressIndicator({
  overallProgress = 0,
  completedChapters = 0,
  totalChapters = 6,
}: ProgressIndicatorProps): JSX.Element {
  const [scrollProgress, setScrollProgress] = useState(0);

  useEffect(() => {
    const handleScroll = () => {
      const windowHeight = window.innerHeight;
      const documentHeight = document.documentElement.scrollHeight - windowHeight;
      const scrolled = window.scrollY;
      const progress = documentHeight > 0 ? (scrolled / documentHeight) * 100 : 0;
      setScrollProgress(Math.min(100, Math.max(0, progress)));
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    handleScroll(); // Initial calculation

    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <>
      {/* Page scroll progress bar */}
      <div className="progress-bar" role="progressbar" aria-valuenow={scrollProgress} aria-valuemin={0} aria-valuemax={100}>
        <div
          className="progress-bar-fill"
          style={{ width: `${scrollProgress}%` }}
        />
      </div>

      {/* Chapter completion indicator (optional floating widget) */}
      {totalChapters > 0 && (
        <div className="progress-stats" style={{
          position: 'fixed',
          bottom: '100px',
          left: '20px',
          background: 'var(--ifm-background-color)',
          padding: '0.75rem 1rem',
          borderRadius: '8px',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
          fontSize: '0.85rem',
          zIndex: 99,
        }}>
          <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>
            Progress
          </div>
          <div style={{ color: 'var(--ifm-color-emphasis-700)' }}>
            {completedChapters}/{totalChapters} chapters
          </div>
          <div style={{
            marginTop: '0.5rem',
            height: '4px',
            background: 'var(--ifm-color-emphasis-200)',
            borderRadius: '2px',
            overflow: 'hidden',
          }}>
            <div style={{
              height: '100%',
              width: `${overallProgress}%`,
              background: 'var(--ifm-color-primary)',
              transition: 'width 0.3s ease',
            }} />
          </div>
        </div>
      )}
    </>
  );
}
