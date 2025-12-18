import React, { useState, useEffect } from 'react';
import Layout from '@theme/Layout';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

interface UserProfile {
  id: string;
  email: string;
  name: string | null;
  expertise_level: string;
  programming_experience: boolean;
}

const EXPERTISE_LEVELS = [
  { value: 'beginner', label: 'Beginner', description: 'New to AI and programming' },
  { value: 'intermediate', label: 'Intermediate', description: 'Familiar with programming basics' },
  { value: 'expert', label: 'Expert', description: 'Experienced developer' },
];

/**
 * User profile settings page.
 * Allows users to update their name, expertise level, and preferences.
 */
export default function ProfilePage(): JSX.Element {
  const { siteConfig } = useDocusaurusContext();
  const API_BASE = (siteConfig.customFields?.apiBaseUrl as string) || 'http://localhost:8000';

  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Form state
  const [name, setName] = useState('');
  const [expertiseLevel, setExpertiseLevel] = useState('beginner');
  const [programmingExperience, setProgrammingExperience] = useState(false);

  const getAuthToken = (): string | null => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth_token');
    }
    return null;
  };

  // Fetch profile on mount
  useEffect(() => {
    const fetchProfile = async () => {
      const token = getAuthToken();
      if (!token) {
        setLoading(false);
        return;
      }

      try {
        const response = await fetch(`${API_BASE}/auth/me`, {
          headers: {
            'Authorization': `Bearer ${token}`,
          },
        });

        if (!response.ok) {
          throw new Error('Failed to fetch profile');
        }

        const data = await response.json();
        setProfile(data);
        setName(data.name || '');
        setExpertiseLevel(data.expertise_level);
        setProgrammingExperience(data.programming_experience);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load profile');
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setSuccess(null);

    const token = getAuthToken();
    if (!token) {
      setError('Not authenticated');
      setSaving(false);
      return;
    }

    try {
      const response = await fetch(`${API_BASE}/auth/profile`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({
          name: name || null,
          expertise_level: expertiseLevel,
          programming_experience: programmingExperience,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to update profile');
      }

      const data = await response.json();
      setProfile(data);
      setSuccess('Profile updated successfully!');

      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(null), 3000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update profile');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <Layout title="Profile Settings">
        <div style={{ textAlign: 'center', padding: '4rem' }}>
          <div className="loading-spinner" />
          <p style={{ marginTop: '1rem' }}>Loading profile...</p>
        </div>
      </Layout>
    );
  }

  if (!getAuthToken()) {
    return (
      <Layout title="Profile Settings">
        <div style={{ textAlign: 'center', padding: '4rem' }}>
          <h1>Profile Settings</h1>
          <p style={{ color: 'var(--ifm-color-emphasis-700)' }}>
            Please log in to view and edit your profile.
          </p>
          <a
            href="/login"
            style={{
              display: 'inline-block',
              marginTop: '1rem',
              padding: '0.75rem 1.5rem',
              background: 'var(--ifm-color-primary)',
              color: 'white',
              borderRadius: '8px',
              textDecoration: 'none',
            }}
          >
            Log In
          </a>
        </div>
      </Layout>
    );
  }

  return (
    <Layout title="Profile Settings">
      <div
        style={{
          maxWidth: '600px',
          margin: '0 auto',
          padding: '2rem',
        }}
      >
        <h1>Profile Settings</h1>
        <p style={{ color: 'var(--ifm-color-emphasis-700)', marginBottom: '2rem' }}>
          Customize your learning experience
        </p>

        {error && (
          <div
            style={{
              padding: '1rem',
              marginBottom: '1rem',
              background: 'var(--ifm-color-danger-lightest)',
              color: 'var(--ifm-color-danger-darkest)',
              borderRadius: '8px',
            }}
          >
            {error}
          </div>
        )}

        {success && (
          <div
            style={{
              padding: '1rem',
              marginBottom: '1rem',
              background: 'var(--ifm-color-success-lightest)',
              color: 'var(--ifm-color-success-darkest)',
              borderRadius: '8px',
            }}
          >
            {success}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          {/* Email (read-only) */}
          <div style={{ marginBottom: '1.5rem' }}>
            <label
              style={{
                display: 'block',
                marginBottom: '0.5rem',
                fontWeight: 500,
              }}
            >
              Email
            </label>
            <input
              type="email"
              value={profile?.email || ''}
              disabled
              style={{
                width: '100%',
                padding: '0.75rem',
                border: '1px solid var(--ifm-color-emphasis-300)',
                borderRadius: '8px',
                background: 'var(--ifm-color-emphasis-100)',
                color: 'var(--ifm-color-emphasis-700)',
              }}
            />
            <p style={{ fontSize: '0.8rem', color: 'var(--ifm-color-emphasis-600)', marginTop: '0.25rem' }}>
              Email cannot be changed
            </p>
          </div>

          {/* Name */}
          <div style={{ marginBottom: '1.5rem' }}>
            <label
              htmlFor="name"
              style={{
                display: 'block',
                marginBottom: '0.5rem',
                fontWeight: 500,
              }}
            >
              Display Name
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
                borderRadius: '8px',
              }}
            />
          </div>

          {/* Expertise Level */}
          <div style={{ marginBottom: '1.5rem' }}>
            <label
              style={{
                display: 'block',
                marginBottom: '0.5rem',
                fontWeight: 500,
              }}
            >
              Expertise Level
            </label>
            <p style={{ fontSize: '0.875rem', color: 'var(--ifm-color-emphasis-700)', marginBottom: '0.75rem' }}>
              Content will be adapted to match your experience
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {EXPERTISE_LEVELS.map((level) => (
                <label
                  key={level.value}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.75rem',
                    padding: '0.75rem 1rem',
                    border: `2px solid ${
                      expertiseLevel === level.value
                        ? 'var(--ifm-color-primary)'
                        : 'var(--ifm-color-emphasis-200)'
                    }`,
                    borderRadius: '8px',
                    cursor: 'pointer',
                    background: expertiseLevel === level.value
                      ? 'var(--ifm-color-primary-lightest)'
                      : 'transparent',
                  }}
                >
                  <input
                    type="radio"
                    name="expertise_level"
                    value={level.value}
                    checked={expertiseLevel === level.value}
                    onChange={(e) => setExpertiseLevel(e.target.value)}
                    style={{ display: 'none' }}
                  />
                  <div
                    style={{
                      width: '20px',
                      height: '20px',
                      borderRadius: '50%',
                      border: `2px solid ${
                        expertiseLevel === level.value
                          ? 'var(--ifm-color-primary)'
                          : 'var(--ifm-color-emphasis-400)'
                      }`,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    {expertiseLevel === level.value && (
                      <div
                        style={{
                          width: '10px',
                          height: '10px',
                          borderRadius: '50%',
                          background: 'var(--ifm-color-primary)',
                        }}
                      />
                    )}
                  </div>
                  <div>
                    <div style={{ fontWeight: 500 }}>{level.label}</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--ifm-color-emphasis-600)' }}>
                      {level.description}
                    </div>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {/* Programming Experience */}
          <div style={{ marginBottom: '2rem' }}>
            <label
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                cursor: 'pointer',
              }}
            >
              <input
                type="checkbox"
                checked={programmingExperience}
                onChange={(e) => setProgrammingExperience(e.target.checked)}
                style={{
                  width: '20px',
                  height: '20px',
                  cursor: 'pointer',
                }}
              />
              <div>
                <div style={{ fontWeight: 500 }}>I have programming experience</div>
                <div style={{ fontSize: '0.8rem', color: 'var(--ifm-color-emphasis-600)' }}>
                  Show code examples and technical implementations
                </div>
              </div>
            </label>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={saving}
            style={{
              width: '100%',
              padding: '0.875rem',
              background: 'var(--ifm-color-primary)',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              fontSize: '1rem',
              fontWeight: 500,
              cursor: 'pointer',
              opacity: saving ? 0.7 : 1,
            }}
          >
            {saving ? 'Saving...' : 'Save Changes'}
          </button>
        </form>

        {/* Current Settings Summary */}
        {profile && (
          <div
            style={{
              marginTop: '2rem',
              padding: '1rem',
              background: 'var(--ifm-color-emphasis-100)',
              borderRadius: '8px',
            }}
          >
            <h3 style={{ fontSize: '1rem', marginBottom: '0.5rem' }}>Current Settings</h3>
            <div style={{ fontSize: '0.875rem', color: 'var(--ifm-color-emphasis-700)' }}>
              <p style={{ margin: '0.25rem 0' }}>
                <strong>Level:</strong> {profile.expertise_level}
              </p>
              <p style={{ margin: '0.25rem 0' }}>
                <strong>Programming:</strong> {profile.programming_experience ? 'Yes' : 'No'}
              </p>
              <p style={{ margin: '0.25rem 0', fontSize: '0.8rem', fontStyle: 'italic' }}>
                Chapter content is personalized based on these settings
              </p>
            </div>
          </div>
        )}
      </div>
    </Layout>
  );
}
