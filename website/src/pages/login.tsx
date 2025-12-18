import React, { useState } from 'react';
import Layout from '@theme/Layout';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

/**
 * Generate a suggested password that meets all requirements.
 * Format: 2 uppercase + 2 lowercase + 2 numbers + 2 special chars = 8 chars
 */
function generateSuggestedPassword(): string {
  const uppercase = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
  const lowercase = 'abcdefghjkmnpqrstuvwxyz';
  const numbers = '23456789';
  const special = '!@#$%&*';

  const getRandomChar = (chars: string) => chars[Math.floor(Math.random() * chars.length)];

  // Generate: 2 uppercase + 2 lowercase + 2 numbers + 2 special
  const password = [
    getRandomChar(uppercase),
    getRandomChar(lowercase),
    getRandomChar(numbers),
    getRandomChar(special),
    getRandomChar(uppercase),
    getRandomChar(lowercase),
    getRandomChar(numbers),
    getRandomChar(special),
  ];

  // Shuffle the array
  for (let i = password.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [password[i], password[j]] = [password[j], password[i]];
  }

  return password.join('');
}

/**
 * Login and Signup page.
 */
export default function LoginPage(): JSX.Element {
  const { siteConfig } = useDocusaurusContext();
  const API_BASE = (siteConfig.customFields?.apiBaseUrl as string) || 'http://localhost:8000';

  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [name, setName] = useState('');
  const [expertiseLevel, setExpertiseLevel] = useState('beginner');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [suggestedPassword, setSuggestedPassword] = useState(generateSuggestedPassword());

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const endpoint = isLogin ? '/auth/login' : '/auth/signup';
      const body = isLogin
        ? { email, password }
        : { email, password, name, expertise_level: expertiseLevel };

      const response = await fetch(`${API_BASE}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Authentication failed');
      }

      // Store the token
      localStorage.setItem('auth_token', data.access_token);
      localStorage.setItem('user_name', data.name || data.email);
      localStorage.setItem('user_email', data.email);

      // Redirect to home page
      window.location.href = '/';
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('auth_token');
    localStorage.removeItem('user_name');
    localStorage.removeItem('user_email');
    window.location.reload();
  };

  // Check if already logged in
  const isLoggedIn = typeof window !== 'undefined' && localStorage.getItem('auth_token');

  if (isLoggedIn) {
    const userName = typeof window !== 'undefined' ? localStorage.getItem('user_name') : '';
    return (
      <Layout title="Account" description="Your account">
        <div style={{
          maxWidth: '400px',
          margin: '4rem auto',
          padding: '2rem',
          textAlign: 'center',
        }}>
          <h1>Welcome back!</h1>
          <p style={{ color: 'var(--ifm-color-emphasis-600)', marginBottom: '2rem' }}>
            You are logged in as <strong>{userName}</strong>
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <a
              href="/profile"
              style={{
                padding: '0.75rem 1.5rem',
                background: 'var(--ifm-color-primary)',
                color: 'white',
                borderRadius: '6px',
                textDecoration: 'none',
                fontWeight: 500,
              }}
            >
              View Profile
            </a>
            <a
              href="/"
              style={{
                padding: '0.75rem 1.5rem',
                background: 'var(--ifm-color-emphasis-200)',
                color: 'var(--ifm-color-emphasis-800)',
                borderRadius: '6px',
                textDecoration: 'none',
                fontWeight: 500,
              }}
            >
              Go to Textbook
            </a>
            <button
              onClick={handleLogout}
              style={{
                padding: '0.75rem 1.5rem',
                background: 'transparent',
                color: 'var(--ifm-color-danger)',
                border: '1px solid var(--ifm-color-danger)',
                borderRadius: '6px',
                cursor: 'pointer',
                fontWeight: 500,
              }}
            >
              Log Out
            </button>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout
      title={isLogin ? 'Login' : 'Sign Up'}
      description={isLogin ? 'Login to your account' : 'Create a new account'}
    >
      <div style={{
        maxWidth: '400px',
        margin: '4rem auto',
        padding: '2rem',
      }}>
        <h1 style={{ textAlign: 'center', marginBottom: '0.5rem' }}>
          {isLogin ? 'Welcome Back' : 'Create Account'}
        </h1>
        <p style={{
          textAlign: 'center',
          color: 'var(--ifm-color-emphasis-600)',
          marginBottom: '2rem',
        }}>
          {isLogin
            ? 'Sign in to track your progress and access all features'
            : 'Join us to start your learning journey'
          }
        </p>

        {error && (
          <div style={{
            padding: '0.75rem 1rem',
            background: 'var(--ifm-color-danger-lightest)',
            color: 'var(--ifm-color-danger-darkest)',
            borderRadius: '6px',
            marginBottom: '1rem',
            fontSize: '0.9rem',
          }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          {!isLogin && (
            <div style={{ marginBottom: '1rem' }}>
              <label
                htmlFor="name"
                style={{
                  display: 'block',
                  marginBottom: '0.5rem',
                  fontWeight: 500,
                }}
              >
                Name
              </label>
              <input
                id="name"
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Your name"
                style={{
                  width: '100%',
                  padding: '0.75rem',
                  border: '1px solid var(--ifm-color-emphasis-300)',
                  borderRadius: '6px',
                  fontSize: '1rem',
                }}
              />
            </div>
          )}

          <div style={{ marginBottom: '1rem' }}>
            <label
              htmlFor="email"
              style={{
                display: 'block',
                marginBottom: '0.5rem',
                fontWeight: 500,
              }}
            >
              Email
            </label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
              style={{
                width: '100%',
                padding: '0.75rem',
                border: '1px solid var(--ifm-color-emphasis-300)',
                borderRadius: '6px',
                fontSize: '1rem',
              }}
            />
          </div>

          <div style={{ marginBottom: '1rem' }}>
            <label
              htmlFor="password"
              style={{
                display: 'block',
                marginBottom: '0.5rem',
                fontWeight: 500,
              }}
            >
              Password
            </label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value.slice(0, 8))}
              placeholder="Enter your password"
              required
              maxLength={8}
              style={{
                width: '100%',
                padding: '0.75rem',
                border: '1px solid var(--ifm-color-emphasis-300)',
                borderRadius: '6px',
                fontSize: '1rem',
              }}
            />
            {!isLogin && (
              <div style={{ marginTop: '0.5rem' }}>
                <p style={{
                  fontSize: '0.8rem',
                  color: 'var(--ifm-color-emphasis-600)',
                  margin: '0 0 0.5rem 0',
                }}>
                  Password must be exactly 8 characters with: uppercase, lowercase, number, and special character (!@#$%&*)
                </p>
                <div style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  padding: '0.5rem',
                  background: 'var(--ifm-color-emphasis-100)',
                  borderRadius: '4px',
                }}>
                  <span style={{ fontSize: '0.85rem', color: 'var(--ifm-color-emphasis-700)' }}>
                    Suggested: <code style={{ fontWeight: 600 }}>{suggestedPassword}</code>
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      setPassword(suggestedPassword);
                      navigator.clipboard?.writeText(suggestedPassword);
                    }}
                    style={{
                      padding: '0.25rem 0.5rem',
                      fontSize: '0.75rem',
                      background: 'var(--ifm-color-primary)',
                      color: 'white',
                      border: 'none',
                      borderRadius: '4px',
                      cursor: 'pointer',
                    }}
                  >
                    Use this
                  </button>
                  <button
                    type="button"
                    onClick={() => setSuggestedPassword(generateSuggestedPassword())}
                    style={{
                      padding: '0.25rem 0.5rem',
                      fontSize: '0.75rem',
                      background: 'var(--ifm-color-emphasis-300)',
                      color: 'var(--ifm-color-emphasis-800)',
                      border: 'none',
                      borderRadius: '4px',
                      cursor: 'pointer',
                    }}
                  >
                    New
                  </button>
                </div>
              </div>
            )}
          </div>

          {!isLogin && (
            <div style={{ marginBottom: '1.5rem' }}>
              <label
                htmlFor="expertise"
                style={{
                  display: 'block',
                  marginBottom: '0.5rem',
                  fontWeight: 500,
                }}
              >
                Expertise Level
              </label>
              <select
                id="expertise"
                value={expertiseLevel}
                onChange={(e) => setExpertiseLevel(e.target.value)}
                style={{
                  width: '100%',
                  padding: '0.75rem',
                  border: '1px solid var(--ifm-color-emphasis-300)',
                  borderRadius: '6px',
                  fontSize: '1rem',
                  background: 'var(--ifm-background-color)',
                }}
              >
                <option value="beginner">Beginner - New to AI and programming</option>
                <option value="intermediate">Intermediate - Familiar with basics</option>
                <option value="expert">Expert - Experienced developer</option>
              </select>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            style={{
              width: '100%',
              padding: '0.875rem',
              background: 'var(--ifm-color-primary)',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              fontSize: '1rem',
              fontWeight: 600,
              cursor: loading ? 'not-allowed' : 'pointer',
              opacity: loading ? 0.7 : 1,
            }}
          >
            {loading ? 'Please wait...' : (isLogin ? 'Sign In' : 'Create Account')}
          </button>
        </form>

        <div style={{
          textAlign: 'center',
          marginTop: '1.5rem',
          paddingTop: '1.5rem',
          borderTop: '1px solid var(--ifm-color-emphasis-200)',
        }}>
          <p style={{ color: 'var(--ifm-color-emphasis-600)', marginBottom: '0.5rem' }}>
            {isLogin ? "Don't have an account?" : 'Already have an account?'}
          </p>
          <button
            onClick={() => {
              setIsLogin(!isLogin);
              setError(null);
            }}
            style={{
              background: 'transparent',
              border: 'none',
              color: 'var(--ifm-color-primary)',
              cursor: 'pointer',
              fontWeight: 500,
              fontSize: '1rem',
            }}
          >
            {isLogin ? 'Sign Up' : 'Sign In'}
          </button>
        </div>
      </div>
    </Layout>
  );
}
