import React, { useState } from 'react';

interface Citation {
  chunk_id: string;
  chapter_id: string;
  chapter_title: string;
  chapter_slug: string;
  text_preview: string;
  similarity_score: number;
}

interface Message {
  id: string;
  query: string;
  response: string;
  citations: Citation[];
  is_grounded: boolean;
  created_at?: string;
}

interface ChatMessageProps {
  /** The chat message to display */
  message: Message;
  /** Current chapter slug for highlighting */
  currentChapterSlug?: string;
}

/**
 * Chat message display component with citation links.
 * Shows both user queries and bot responses with source citations.
 */
export default function ChatMessageComponent({
  message,
  currentChapterSlug,
}: ChatMessageProps): JSX.Element {
  const [showCitations, setShowCitations] = useState(false);

  const formatTime = (dateString?: string) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div style={{ marginBottom: '1.5rem' }}>
      {/* User query */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'flex-end',
          marginBottom: '0.75rem',
        }}
      >
        <div
          style={{
            maxWidth: '85%',
            padding: '0.75rem 1rem',
            background: 'var(--ifm-color-primary)',
            color: 'white',
            borderRadius: '12px 12px 0 12px',
            fontSize: '0.9rem',
          }}
        >
          {message.query}
          {message.created_at && (
            <div style={{ fontSize: '0.7rem', opacity: 0.7, marginTop: '0.25rem', textAlign: 'right' }}>
              {formatTime(message.created_at)}
            </div>
          )}
        </div>
      </div>

      {/* Bot response */}
      {message.response && (
        <div
          style={{
            display: 'flex',
            justifyContent: 'flex-start',
          }}
        >
          <div
            style={{
              maxWidth: '85%',
              padding: '0.75rem 1rem',
              background: '#f3f4f6',
              borderRadius: '12px 12px 12px 0',
              fontSize: '0.9rem',
              color: '#1a1a1a',
              border: '1px solid #e5e7eb',
            }}
          >
            {/* Grounding indicator */}
            {!message.is_grounded && (
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  marginBottom: '0.5rem',
                  padding: '0.5rem',
                  background: '#fef3c7',
                  borderRadius: '6px',
                  fontSize: '0.8rem',
                  color: '#92400e',
                  border: '1px solid #fcd34d',
                }}
              >
                <span>!</span>
                <span>This topic may not be covered in the textbook</span>
              </div>
            )}

            {/* Response text */}
            <div style={{ whiteSpace: 'pre-wrap', lineHeight: 1.5, color: '#1a1a1a' }}>
              {message.response}
            </div>

            {/* Citations section */}
            {message.citations && message.citations.length > 0 && (
              <div style={{ marginTop: '0.75rem' }}>
                <button
                  onClick={() => setShowCitations(!showCitations)}
                  style={{
                    background: 'transparent',
                    border: 'none',
                    color: '#2563eb',
                    cursor: 'pointer',
                    fontSize: '0.8rem',
                    padding: 0,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.25rem',
                  }}
                >
                  <span>{showCitations ? '[-]' : '[+]'}</span>
                  <span>
                    {message.citations.length} source{message.citations.length > 1 ? 's' : ''}
                  </span>
                </button>

                {showCitations && (
                  <div
                    style={{
                      marginTop: '0.5rem',
                      padding: '0.75rem',
                      background: '#ffffff',
                      borderRadius: '8px',
                      fontSize: '0.8rem',
                      border: '1px solid #e5e7eb',
                    }}
                  >
                    {message.citations.map((citation, index) => (
                      <CitationCard
                        key={citation.chunk_id || index}
                        citation={citation}
                        isCurrentChapter={citation.chapter_slug === currentChapterSlug}
                      />
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

interface CitationCardProps {
  citation: Citation;
  isCurrentChapter: boolean;
}

function CitationCard({ citation, isCurrentChapter }: CitationCardProps): JSX.Element {
  const [expanded, setExpanded] = useState(false);

  // Format similarity score as percentage
  const relevancePercent = Math.round(citation.similarity_score * 100);
  const relevanceColor =
    relevancePercent >= 70 ? '#16a34a' :
    relevancePercent >= 50 ? '#ca8a04' :
    '#666666';

  return (
    <div
      style={{
        padding: '0.5rem',
        marginBottom: '0.5rem',
        background: isCurrentChapter ? '#eff6ff' : '#fafafa',
        borderRadius: '6px',
        border: `1px solid ${isCurrentChapter ? '#93c5fd' : '#e5e7eb'}`,
      }}
    >
      {/* Citation header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <a
          href={`/docs/chapters/${citation.chapter_slug}`}
          style={{
            color: '#2563eb',
            textDecoration: 'none',
            fontWeight: 500,
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}
        >
          {citation.chapter_title}
          {isCurrentChapter && (
            <span
              style={{
                fontSize: '0.7rem',
                background: '#2563eb',
                color: 'white',
                padding: '0.1rem 0.4rem',
                borderRadius: '4px',
              }}
            >
              current
            </span>
          )}
        </a>
        <span
          style={{
            fontSize: '0.7rem',
            color: relevanceColor,
            fontWeight: 500,
          }}
        >
          {relevancePercent}% relevant
        </span>
      </div>

      {/* Citation preview */}
      <div style={{ marginTop: '0.5rem' }}>
        <button
          onClick={() => setExpanded(!expanded)}
          style={{
            background: 'transparent',
            border: 'none',
            color: '#4b5563',
            cursor: 'pointer',
            fontSize: '0.75rem',
            padding: 0,
            textAlign: 'left',
            width: '100%',
          }}
        >
          {expanded ? (
            <>
              <span style={{ marginRight: '0.25rem' }}>[-]</span>
              {citation.text_preview}
            </>
          ) : (
            <>
              <span style={{ marginRight: '0.25rem' }}>[+]</span>
              {citation.text_preview.substring(0, 100)}
              {citation.text_preview.length > 100 ? '...' : ''}
            </>
          )}
        </button>
      </div>
    </div>
  );
}
