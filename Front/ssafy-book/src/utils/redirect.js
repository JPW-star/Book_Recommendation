/**
 * 로그인 후 돌아갈 경로를 안전하게 고른다. 같은 앱 내부 경로('/...')만 허용하고
 * '//evil.com', 'https://...', '/signin' 루프 등은 fallback 으로 바꾼다.
 * @param {unknown} value  보통 route.query.redirect
 * @param {string} [fallback='/']
 * @returns {string}
 */
export function safeRedirect(value, fallback = '/') {
  const raw = Array.isArray(value) ? value[0] : value
  if (typeof raw !== 'string' || !raw.startsWith('/') || raw.startsWith('//')) return fallback
  if (raw.includes('\\')) return fallback
  if (/^\/(signin|signup)(\/|\?|#|$)/.test(raw)) return fallback
  return raw
}
