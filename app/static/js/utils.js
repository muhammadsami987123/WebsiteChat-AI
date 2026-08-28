/**
 * utils.js — WebsiteChat AI
 * Shared JavaScript utilities loaded on every page via base.html.
 * No framework dependencies; vanilla ES2020+.
 */

'use strict';

/* ============================================================
   Toast notification system
   Creates and displays dismissible toast messages.
   Types: 'success' | 'error' | 'info' | 'warning'
   ============================================================ */

/**
 * Ensure the toast container exists in the DOM.
 * @returns {HTMLElement}
 */
function _getToastContainer() {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    document.body.appendChild(container);
  }
  return container;
}

/**
 * Show a toast notification.
 * @param {string} message - The text to display.
 * @param {'success'|'error'|'info'|'warning'} [type='success'] - Visual style.
 * @param {number} [duration=3500] - Auto-dismiss delay in milliseconds.
 */
function showToast(message, type = 'success', duration = 3500) {
  const icons = {
    success: '✓',
    error: '✕',
    info: 'ℹ',
    warning: '⚠',
  };

  const container = _getToastContainer();

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.setAttribute('role', 'alert');
  toast.setAttribute('aria-live', 'polite');
  toast.innerHTML = `
    <span class="toast-icon" aria-hidden="true">${icons[type] ?? icons.info}</span>
    <span class="toast-message">${_escapeHtml(message)}</span>
  `;

  container.appendChild(toast);

  const dismiss = () => {
    toast.classList.add('toast-exit');
    toast.addEventListener('animationend', () => toast.remove(), { once: true });
  };

  const timer = setTimeout(dismiss, duration);
  toast.addEventListener('click', () => { clearTimeout(timer); dismiss(); });
}

/**
 * Escape HTML special characters to prevent XSS in toast messages.
 * @param {string} str
 * @returns {string}
 */
function _escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/* ============================================================
   Date formatting
   ============================================================ */

/**
 * Format an ISO-8601 date string into a human-readable local date/time.
 * @param {string} isoString
 * @returns {string} e.g. "Aug 28, 2026, 3:45 PM"
 */
function formatDate(isoString) {
  if (!isoString) return '';
  const date = new Date(isoString);
  if (isNaN(date.getTime())) return isoString;
  return date.toLocaleString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
}

/**
 * Return a relative time string ("2 minutes ago", "3 days ago").
 * Falls back to formatDate for times older than 30 days.
 * @param {string} isoString
 * @returns {string}
 */
function timeAgo(isoString) {
  if (!isoString) return '';
  const date = new Date(isoString);
  if (isNaN(date.getTime())) return isoString;

  const seconds = Math.floor((Date.now() - date.getTime()) / 1000);

  if (seconds < 60)       return 'just now';
  if (seconds < 3600)     return `${Math.floor(seconds / 60)} minute${Math.floor(seconds / 60) !== 1 ? 's' : ''} ago`;
  if (seconds < 86400)    return `${Math.floor(seconds / 3600)} hour${Math.floor(seconds / 3600) !== 1 ? 's' : ''} ago`;
  if (seconds < 2592000)  return `${Math.floor(seconds / 86400)} day${Math.floor(seconds / 86400) !== 1 ? 's' : ''} ago`;

  return formatDate(isoString);
}

/* ============================================================
   Text utilities
   ============================================================ */

/**
 * Truncate a string to maxLength characters, appending "…" if trimmed.
 * @param {string} text
 * @param {number} maxLength
 * @returns {string}
 */
function truncate(text, maxLength) {
  if (!text || text.length <= maxLength) return text ?? '';
  return text.slice(0, maxLength).trimEnd() + '\u2026';
}

/* ============================================================
   Debounce
   ============================================================ */

/**
 * Return a debounced version of fn that fires after `delay` ms of inactivity.
 * @param {Function} fn
 * @param {number} delay - Milliseconds.
 * @returns {Function}
 */
function debounce(fn, delay) {
  let timer;
  return function (...args) {
    clearTimeout(timer);
    timer = setTimeout(() => fn.apply(this, args), delay);
  };
}

/* ============================================================
   File size formatting
   ============================================================ */

/**
 * Format a byte count into a human-readable string.
 * @param {number} bytes
 * @returns {string} e.g. "1.4 MB"
 */
function formatSize(bytes) {
  if (bytes === 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  const value = bytes / Math.pow(1024, i);
  return `${value % 1 === 0 ? value : value.toFixed(1)} ${units[i]}`;
}

/* ============================================================
   Favicon
   ============================================================ */

/**
 * Return a Google favicon service URL for the given page URL.
 * @param {string} url - Full page URL.
 * @returns {string} - Favicon image URL.
 */
function getFaviconUrl(url) {
  try {
    const { hostname } = new URL(url);
    return `https://www.google.com/s2/favicons?domain=${encodeURIComponent(hostname)}&sz=32`;
  } catch {
    return '';
  }
}

/* ============================================================
   Clipboard
   ============================================================ */

/**
 * Copy text to the clipboard. Falls back to document.execCommand for
 * browsers that do not support the Clipboard API.
 * @param {string} text
 * @returns {Promise<boolean>} - true if successful.
 */
async function copyToClipboard(text) {
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      // fall through to execCommand fallback
    }
  }

  // execCommand fallback (deprecated but widely supported)
  const textarea = document.createElement('textarea');
  textarea.value = text;
  textarea.style.cssText = 'position:fixed;top:-9999px;left:-9999px;opacity:0;';
  document.body.appendChild(textarea);
  textarea.focus();
  textarea.select();
  let success = false;
  try {
    success = document.execCommand('copy');
  } catch {
    success = false;
  }
  document.body.removeChild(textarea);
  return success;
}

/* ============================================================
   Auth helpers
   ============================================================ */

/**
 * Fetch the currently authenticated user from the API.
 * Returns null if the user is not logged in or the request fails.
 * @returns {Promise<Object|null>}
 */
async function getCurrentUser() {
  try {
    const res = await fetch('/api/auth/me', { credentials: 'same-origin' });
    if (!res.ok) return null;
    return await res.json();
  } catch {
    return null;
  }
}

/**
 * Log out the current user and redirect to the login page.
 * @returns {Promise<void>}
 */
async function logout() {
  try {
    await fetch('/api/auth/logout', {
      method: 'POST',
      credentials: 'same-origin',
    });
  } catch {
    // Proceed with redirect regardless of network errors
  }
  window.location.href = '/login';
}

/* ============================================================
   DOM ready helper
   ============================================================ */

/**
 * Run a callback once the DOM is fully parsed.
 * @param {Function} fn
 */
function onReady(fn) {
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', fn, { once: true });
  } else {
    fn();
  }
}

/* ============================================================
   Exports (for module-aware environments)
   In plain <script> tags these are global; in bundlers they
   can be imported individually.
   ============================================================ */
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    showToast,
    formatDate,
    timeAgo,
    truncate,
    debounce,
    formatSize,
    getFaviconUrl,
    copyToClipboard,
    getCurrentUser,
    logout,
    onReady,
  };
}
