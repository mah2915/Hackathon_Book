import React, { useState } from 'react';

interface OnboardingProps {
  /** Callback when onboarding is complete */
  onComplete: (data: OnboardingData) => void;
  /** Optional initial values */
  initialValues?: Partial<OnboardingData>;
  /** API base URL */
  apiBaseUrl?: string;
}

interface OnboardingData {
  name: string;
  expertise_level: 'beginner' | 'intermediate' | 'expert';
  programming_experience: boolean;
}

const DEFAULT_API_URL = 'http://localhost:8000';

const EXPERTISE_LEVELS = [
  {
    value: 'beginner' as const,
    title: 'Beginner',
    description: 'New to AI and programming. Start with foundational concepts and step-by-step explanations.',
    icon: '1',
  },
  {
    value: 'intermediate' as const,
    title: 'Intermediate',
    description: 'Familiar with programming basics. Ready for more technical details and practical applications.',
    icon: '2',
  },
  {
    value: 'expert' as const,
    title: 'Expert',
    description: 'Experienced developer. Dive deep into advanced concepts, architectures, and optimizations.',
    icon: '3',
  },
];

/**
 * Onboarding flow component for new users.
 * Guides users through selecting their expertise level and preferences.
 */
export default function Onboarding({
  onComplete,
  initialValues,
  apiBaseUrl = DEFAULT_API_URL,
}: OnboardingProps): JSX.Element {
  const [step, setStep] = useState(1);
  const [name, setName] = useState(initialValues?.name || '');
  const [expertiseLevel, setExpertiseLevel] = useState<OnboardingData['expertise_level']>(
    initialValues?.expertise_level || 'beginner'
  );
  const [programmingExperience, setProgrammingExperience] = useState(
    initialValues?.programming_experience || false
  );
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const totalSteps = 3;

  const handleNext = () => {
    if (step < totalSteps) {
      setStep(step + 1);
    }
  };

  const handleBack = () => {
    if (step > 1) {
      setStep(step - 1);
    }
  };

  const handleSubmit = async () => {
    setIsSubmitting(true);
    setError(null);

    const data: OnboardingData = {
      name,
      expertise_level: expertiseLevel,
      programming_experience: programmingExperience,
    };

    try {
      // Update profile via API
      const token = localStorage.getItem('auth_token');
      if (token) {
        const response = await fetch(`${apiBaseUrl}/auth/profile`, {
          method: 'PATCH',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
          },
          body: JSON.stringify(data),
        });

        if (!response.ok) {
          throw new Error('Failed to update profile');
        }
      }

      // Mark onboarding as complete in localStorage
      localStorage.setItem('onboarding_complete', 'true');

      onComplete(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '2rem',
        background: 'var(--ifm-background-color)',
      }}
    >
      <div
        style={{
          maxWidth: '600px',
          width: '100%',
          background: 'var(--ifm-card-background-color)',
          borderRadius: '16px',
          boxShadow: '0 4px 24px rgba(0,0,0,0.1)',
          padding: '2rem',
        }}
      >
        {/* Progress indicator */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'center',
            marginBottom: '2rem',
            gap: '0.5rem',
          }}
        >
          {[1, 2, 3].map((s) => (
            <div
              key={s}
              style={{
                width: '10px',
                height: '10px',
                borderRadius: '50%',
                background: s <= step ? 'var(--ifm-color-primary)' : 'var(--ifm-color-emphasis-300)',
                transition: 'background 0.3s',
              }}
            />
          ))}
        </div>

        {/* Step 1: Welcome & Name */}
        {step === 1 && (
          <div style={{ textAlign: 'center' }}>
            <h1 style={{ fontSize: '1.75rem', marginBottom: '0.5rem' }}>
              Welcome to the AI Textbook
            </h1>
            <p style={{ color: 'var(--ifm-color-emphasis-700)', marginBottom: '2rem' }}>
              Let's personalize your learning experience
            </p>

            <div style={{ textAlign: 'left', marginBottom: '1.5rem' }}>
              <label
                htmlFor="name"
                style={{
                  display: 'block',
                  marginBottom: '0.5rem',
                  fontWeight: 500,
                }}
              >
                What should we call you?
              </label>
              <input
                id="name"
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Your name (optional)"
                style={{
                  width: '100%',
                  padding: '0.75rem 1rem',
                  border: '1px solid var(--ifm-color-emphasis-300)',
                  borderRadius: '8px',
                  fontSize: '1rem',
                }}
              />
            </div>

            <button
              onClick={handleNext}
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
              }}
            >
              Continue
            </button>
          </div>
        )}

        {/* Step 2: Expertise Level */}
        {step === 2 && (
          <div>
            <h2 style={{ fontSize: '1.5rem', marginBottom: '0.5rem', textAlign: 'center' }}>
              What's your experience level?
            </h2>
            <p style={{ color: 'var(--ifm-color-emphasis-700)', marginBottom: '1.5rem', textAlign: 'center' }}>
              We'll adapt the content to match your background
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>
              {EXPERTISE_LEVELS.map((level) => (
                <button
                  key={level.value}
                  onClick={() => setExpertiseLevel(level.value)}
                  style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '1rem',
                    padding: '1rem',
                    border: `2px solid ${
                      expertiseLevel === level.value
                        ? 'var(--ifm-color-primary)'
                        : 'var(--ifm-color-emphasis-300)'
                    }`,
                    borderRadius: '12px',
                    background: expertiseLevel === level.value
                      ? 'var(--ifm-color-primary-lightest)'
                      : 'transparent',
                    cursor: 'pointer',
                    textAlign: 'left',
                    transition: 'all 0.2s',
                  }}
                >
                  <div
                    style={{
                      width: '40px',
                      height: '40px',
                      borderRadius: '50%',
                      background: expertiseLevel === level.value
                        ? 'var(--ifm-color-primary)'
                        : 'var(--ifm-color-emphasis-200)',
                      color: expertiseLevel === level.value ? 'white' : 'var(--ifm-color-emphasis-700)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontWeight: 600,
                      flexShrink: 0,
                    }}
                  >
                    {level.icon}
                  </div>
                  <div>
                    <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>
                      {level.title}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: 'var(--ifm-color-emphasis-700)' }}>
                      {level.description}
                    </div>
                  </div>
                </button>
              ))}
            </div>

            <div style={{ display: 'flex', gap: '1rem' }}>
              <button
                onClick={handleBack}
                style={{
                  flex: 1,
                  padding: '0.875rem',
                  background: 'transparent',
                  border: '1px solid var(--ifm-color-emphasis-300)',
                  borderRadius: '8px',
                  fontSize: '1rem',
                  cursor: 'pointer',
                }}
              >
                Back
              </button>
              <button
                onClick={handleNext}
                style={{
                  flex: 2,
                  padding: '0.875rem',
                  background: 'var(--ifm-color-primary)',
                  color: 'white',
                  border: 'none',
                  borderRadius: '8px',
                  fontSize: '1rem',
                  fontWeight: 500,
                  cursor: 'pointer',
                }}
              >
                Continue
              </button>
            </div>
          </div>
        )}

        {/* Step 3: Programming Experience */}
        {step === 3 && (
          <div>
            <h2 style={{ fontSize: '1.5rem', marginBottom: '0.5rem', textAlign: 'center' }}>
              Do you have programming experience?
            </h2>
            <p style={{ color: 'var(--ifm-color-emphasis-700)', marginBottom: '1.5rem', textAlign: 'center' }}>
              This helps us include appropriate code examples
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '1.5rem' }}>
              <button
                onClick={() => setProgrammingExperience(true)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '1rem',
                  padding: '1.25rem',
                  border: `2px solid ${
                    programmingExperience ? 'var(--ifm-color-primary)' : 'var(--ifm-color-emphasis-300)'
                  }`,
                  borderRadius: '12px',
                  background: programmingExperience ? 'var(--ifm-color-primary-lightest)' : 'transparent',
                  cursor: 'pointer',
                  textAlign: 'left',
                }}
              >
                <span style={{ fontSize: '1.5rem' }}>&lt;/&gt;</span>
                <div>
                  <div style={{ fontWeight: 600 }}>Yes, I can code</div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--ifm-color-emphasis-700)' }}>
                    Show me code examples and technical implementations
                  </div>
                </div>
              </button>

              <button
                onClick={() => setProgrammingExperience(false)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '1rem',
                  padding: '1.25rem',
                  border: `2px solid ${
                    !programmingExperience ? 'var(--ifm-color-primary)' : 'var(--ifm-color-emphasis-300)'
                  }`,
                  borderRadius: '12px',
                  background: !programmingExperience ? 'var(--ifm-color-primary-lightest)' : 'transparent',
                  cursor: 'pointer',
                  textAlign: 'left',
                }}
              >
                <span style={{ fontSize: '1.5rem' }}>Aa</span>
                <div>
                  <div style={{ fontWeight: 600 }}>No, I'm not a programmer</div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--ifm-color-emphasis-700)' }}>
                    Focus on concepts and explanations without code
                  </div>
                </div>
              </button>
            </div>

            {error && (
              <div
                style={{
                  padding: '0.75rem',
                  marginBottom: '1rem',
                  background: 'var(--ifm-color-danger-lightest)',
                  color: 'var(--ifm-color-danger-darkest)',
                  borderRadius: '8px',
                  fontSize: '0.875rem',
                }}
              >
                {error}
              </div>
            )}

            <div style={{ display: 'flex', gap: '1rem' }}>
              <button
                onClick={handleBack}
                style={{
                  flex: 1,
                  padding: '0.875rem',
                  background: 'transparent',
                  border: '1px solid var(--ifm-color-emphasis-300)',
                  borderRadius: '8px',
                  fontSize: '1rem',
                  cursor: 'pointer',
                }}
              >
                Back
              </button>
              <button
                onClick={handleSubmit}
                disabled={isSubmitting}
                style={{
                  flex: 2,
                  padding: '0.875rem',
                  background: 'var(--ifm-color-primary)',
                  color: 'white',
                  border: 'none',
                  borderRadius: '8px',
                  fontSize: '1rem',
                  fontWeight: 500,
                  cursor: 'pointer',
                  opacity: isSubmitting ? 0.7 : 1,
                }}
              >
                {isSubmitting ? 'Saving...' : 'Start Learning'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
