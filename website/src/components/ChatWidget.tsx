import React, { useState, useRef, useEffect } from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import ChatMessageComponent from './ChatMessage';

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

interface ChatWidgetProps {
  /** Current chapter ID for context */
  chapterId?: string;
  /** Current chapter slug for navigation */
  chapterSlug?: string;
  /** API base URL */
  apiBaseUrl?: string;
  /** Position of the widget */
  position?: 'bottom-right' | 'bottom-left';
}

/**
 * Chat widget component for RAG-powered Q&A.
 * Provides a floating chat interface for asking questions about textbook content.
 */
export default function ChatWidget({
  chapterId,
  chapterSlug,
  apiBaseUrl,
  position = 'bottom-right',
}: ChatWidgetProps): JSX.Element {
  const { siteConfig } = useDocusaurusContext();
  const API_BASE = apiBaseUrl || (siteConfig.customFields?.apiBaseUrl as string) || 'http://localhost:8000';
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  // Get auth token from localStorage
  const getAuthToken = (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  // Scroll to bottom when messages change
  useEffect(() => {
    if (messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages]);

  // Focus input when widget opens
  useEffect(() => {
    if (isOpen && inputRef.current) {
      inputRef.current.focus();
    }
  }, [isOpen]);

  // Load chat history when widget opens
  useEffect(() => {
    if (isOpen && messages.length === 0) {
      loadChatHistory();
    }
  }, [isOpen]);

  const loadChatHistory = async () => {
    const token = getAuthToken();
    if (!token) return;

    try {
      const url = new URL(`${API_BASE}/chat/history`);
      if (chapterId) {
        url.searchParams.set('chapter_id', chapterId);
      }
      url.searchParams.set('limit', '20');

      const response = await fetch(url.toString(), {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setMessages(data.messages.reverse());
      }
    } catch (err) {
      console.error('Failed to load chat history:', err);
    }
  };

  const sendMessage = async () => {
    const token = getAuthToken();
    if (!token) {
      setError('Please log in to use the chat feature.');
      return;
    }

    const query = inputValue.trim();
    if (!query) return;

    setInputValue('');
    setIsLoading(true);
    setError(null);

    // Optimistically add a placeholder for the user's message
    const tempId = `temp-${Date.now()}`;
    setMessages(prev => [...prev, {
      id: tempId,
      query,
      response: '',
      citations: [],
      is_grounded: true,
    }]);

    try {
      const response = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          query,
          chapter_id: chapterId,
        }),
      });

      if (!response.ok) {
        throw new Error(`Chat request failed: ${response.status}`);
      }

      const data = await response.json();

      // Replace temp message with actual response
      setMessages(prev =>
        prev.map(msg =>
          msg.id === tempId ? data : msg
        )
      );
    } catch (err) {
      // Remove temp message and show error
      setMessages(prev => prev.filter(msg => msg.id !== tempId));
      setError(err instanceof Error ? err.message : 'Failed to send message');
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearHistory = async () => {
    const token = getAuthToken();
    if (!token) return;

    try {
      const url = new URL(`${API_BASE}/chat/history/clear`);
      if (chapterId) {
        url.searchParams.set('chapter_id', chapterId);
      }

      const response = await fetch(url.toString(), {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });

      if (response.ok) {
        setMessages([]);
      }
    } catch (err) {
      console.error('Failed to clear history:', err);
    }
  };

  const positionStyle = position === 'bottom-right'
    ? { right: '20px', left: 'auto' }
    : { left: '20px', right: 'auto' };

  return (
    <>
      {/* Toggle button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        style={{
          position: 'fixed',
          bottom: '20px',
          ...positionStyle,
          width: '56px',
          height: '56px',
          borderRadius: '50%',
          background: 'var(--ifm-color-primary)',
          color: 'white',
          border: 'none',
          cursor: 'pointer',
          boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: '24px',
          zIndex: 1000,
          transition: 'transform 0.2s, background 0.2s',
        }}
        aria-label={isOpen ? 'Close chat' : 'Open chat'}
      >
        {isOpen ? '×' : '?'}
      </button>

      {/* Chat window */}
      {isOpen && (
        <div
          style={{
            position: 'fixed',
            bottom: '90px',
            ...positionStyle,
            width: '380px',
            maxWidth: 'calc(100vw - 40px)',
            height: '500px',
            maxHeight: 'calc(100vh - 120px)',
            background: '#ffffff',
            borderRadius: '12px',
            boxShadow: '0 8px 32px rgba(0,0,0,0.25)',
            border: '1px solid #e0e0e0',
            display: 'flex',
            flexDirection: 'column',
            zIndex: 999,
            overflow: 'hidden',
          }}
          className="chat-widget-window"
        >
          {/* Header */}
          <div
            style={{
              padding: '1rem',
              borderBottom: '1px solid #e0e0e0',
              background: '#f8f9fa',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div>
              <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: 600, color: '#1a1a1a' }}>
                Ask about this chapter
              </h3>
              <p style={{ margin: '0.25rem 0 0', fontSize: '0.8rem', color: '#666666' }}>
                Get answers from the textbook
              </p>
            </div>
            {messages.length > 0 && (
              <button
                onClick={clearHistory}
                style={{
                  background: 'transparent',
                  border: 'none',
                  color: '#666666',
                  cursor: 'pointer',
                  fontSize: '0.8rem',
                  padding: '0.25rem 0.5rem',
                }}
              >
                Clear
              </button>
            )}
          </div>

          {/* Messages area */}
          <div
            style={{
              flex: 1,
              overflowY: 'auto',
              padding: '1rem',
              background: '#ffffff',
            }}
          >
            {!getAuthToken() ? (
              <div style={{ textAlign: 'center', color: '#666666', padding: '2rem' }}>
                <p>Please log in to use the chat feature.</p>
                <a href="/login" style={{ color: 'var(--ifm-color-primary)' }}>
                  Log in
                </a>
              </div>
            ) : messages.length === 0 ? (
              <div style={{ textAlign: 'center', color: '#666666', padding: '2rem' }}>
                <p style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>?</p>
                <p style={{ color: '#333333' }}>Ask a question about the textbook content!</p>
                <p style={{ fontSize: '0.85rem', color: '#666666' }}>
                  I'll search the chapters and provide answers with citations.
                </p>
              </div>
            ) : (
              <>
                {messages.map((message) => (
                  <ChatMessageComponent
                    key={message.id}
                    message={message}
                    currentChapterSlug={chapterSlug}
                  />
                ))}
                <div ref={messagesEndRef} />
              </>
            )}

            {isLoading && (
              <div style={{ textAlign: 'center', padding: '1rem' }}>
                <div className="loading-spinner" style={{ width: '24px', height: '24px', margin: '0 auto' }} />
                <p style={{ fontSize: '0.85rem', color: '#666666', marginTop: '0.5rem' }}>
                  Searching textbook...
                </p>
              </div>
            )}
          </div>

          {/* Error display */}
          {error && (
            <div
              style={{
                padding: '0.75rem 1rem',
                background: '#fef2f2',
                color: '#b91c1c',
                fontSize: '0.85rem',
                borderTop: '1px solid #fecaca',
              }}
            >
              {error}
            </div>
          )}

          {/* Input area */}
          <div
            style={{
              padding: '1rem',
              borderTop: '1px solid #e0e0e0',
              background: '#f8f9fa',
              display: 'flex',
              gap: '0.5rem',
            }}
          >
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask a question..."
              disabled={isLoading || !getAuthToken()}
              style={{
                flex: 1,
                padding: '0.75rem',
                border: '1px solid #d0d0d0',
                borderRadius: '8px',
                fontSize: '0.9rem',
                outline: 'none',
                background: '#ffffff',
                color: '#1a1a1a',
              }}
            />
            <button
              onClick={sendMessage}
              disabled={isLoading || !inputValue.trim() || !getAuthToken()}
              style={{
                padding: '0.75rem 1rem',
                background: 'var(--ifm-color-primary)',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '0.9rem',
                opacity: isLoading || !inputValue.trim() ? 0.6 : 1,
              }}
            >
              Send
            </button>
          </div>
        </div>
      )}
    </>
  );
}
