import React from 'react';

interface RootProps {
  children: React.ReactNode;
}

// Lazy load ChatWidget to avoid SSR issues
const ChatWidget = React.lazy(() => import('../components/ChatWidget'));

/**
 * Root component wrapper that adds the ChatWidget to all pages.
 * This is a Docusaurus theme override that wraps the entire app.
 */
export default function Root({ children }: RootProps): JSX.Element {
  const [isBrowser, setIsBrowser] = React.useState(false);

  React.useEffect(() => {
    setIsBrowser(true);
  }, []);

  return (
    <>
      {children}
      {isBrowser && (
        <React.Suspense fallback={null}>
          <ChatWidget position="bottom-right" />
        </React.Suspense>
      )}
    </>
  );
}
