/**
 * API configuration utilities for the textbook frontend.
 */

/**
 * Default API base URL when not configured.
 */
export const DEFAULT_API_URL = 'http://localhost:8000';

/**
 * Get the API base URL from Docusaurus config.
 * This should be called within a React component context.
 */
export function getApiBaseUrl(siteConfig: { customFields?: Record<string, unknown> }): string {
  return (siteConfig.customFields?.apiBaseUrl as string) || DEFAULT_API_URL;
}
