/**
 * 폼 에러 도우미 — 로그인·가입·설정 폼이 함께 쓴다.
 *
 * - toFormErrors(err): ApiError.details 를 `{fields, form}` 으로 나눈다. 폼에 없는 필드나
 *   non_field_errors/detail 은 폼 전체 메시지(form)로 모으고, details 가 없으면 err.message 를 쓴다.
 * - validateSignUp(form): 가입 폼 클라이언트 검증(서버 규칙: 명세 §4.2).
 */
import { getFieldErrors } from '@/api/http'
import { LIMITS } from '@/utils/constants'

const FORM_LEVEL_KEYS = new Set(['non_field_errors', 'detail', '__all__'])
const DEFAULT_MESSAGE = '요청을 처리하지 못했습니다. 잠시 후 다시 시도해 주세요.'

/**
 * @param {unknown} err  보통 ApiError
 * @param {{fields?: string[], fieldMap?: Record<string,string>, fallback?: string}} [options]
 *   fields: 폼에 실제로 있는 필드 이름(fieldMap 적용 후). 주면 그 밖의 필드 에러는 form 으로 모은다.
 *   fieldMap: 서버 필드명 → 폼 필드명 (예: { favorite_category_ids: 'favorite_categories' })
 * @returns {{fields: Record<string,string>, form: string}}
 */
export function toFormErrors(
  err,
  { fields: known, fieldMap = {}, fallback = DEFAULT_MESSAGE } = {},
) {
  if (!err || err.isCanceled) return { fields: {}, form: '' }

  const fields = {}
  const formMessages = []
  for (const [key, message] of Object.entries(getFieldErrors(err))) {
    if (!message) continue
    const name = fieldMap[key] ?? key
    if (FORM_LEVEL_KEYS.has(key) || (known && !known.includes(name))) {
      if (!formMessages.includes(message)) formMessages.push(message)
    } else {
      fields[name] = message
    }
  }

  let form = formMessages.join(' ')
  if (!form && Object.keys(fields).length === 0) form = err.message || fallback
  return { fields, form }
}

export const EMAIL_CONFLICT_MESSAGE =
  '이미 같은 이메일로 가입된 계정이 있어요. 아이디와 비밀번호로 로그인해 주세요.'

export const GOOGLE_DISABLED_MESSAGE =
  '지금은 구글 로그인을 쓸 수 없어요. 아이디와 비밀번호로 로그인해 주세요.'

/**
 * 서버에 구글 로그인이 설정되지 않았다는 응답(503 google_login_disabled)인지.
 * 일시적인 장애(503 google_unavailable)와 구분한다 — 그쪽은 다시 시도할 수 있다.
 * @param {unknown} err
 */
export function isGoogleDisabledError(err) {
  return err?.code === 'google_login_disabled'
}

/**
 * 구글 로그인(POST /auth/google/) 실패 문구.
 * 409 email_conflict: 같은 이메일의 로컬 계정이 있으면 서버가 자동 연결하지 않는다(명세 §4.2).
 * @param {unknown} err
 */
export function googleErrorMessage(err) {
  if (!err || err.isCanceled) return ''
  if (err.code === 'email_conflict' || err.status === 409) return EMAIL_CONFLICT_MESSAGE
  if (isGoogleDisabledError(err)) return GOOGLE_DISABLED_MESSAGE
  if (err.code === 'invalid_google_token') {
    return err.message || '구글 인증 정보를 확인하지 못했어요. 다시 시도해 주세요.'
  }
  return err.message || DEFAULT_MESSAGE
}

export const USERNAME_PATTERN = /^[A-Za-z0-9_]+$/
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
export const PASSWORD_MIN = 8

/** @param {string} email */
export function isValidEmail(email) {
  return EMAIL_PATTERN.test(String(email ?? '').trim())
}

/**
 * 가입 폼의 가벼운 클라이언트 검증. 최종 판단은 서버가 한다(비밀번호 강도 등).
 * @param {{username:string, email:string, password1:string, password2:string}} form
 * @returns {Record<string,string>} 비어 있으면 통과
 */
export function validateSignUp(form) {
  const errors = {}
  const username = String(form.username ?? '').trim()
  const email = String(form.email ?? '').trim()

  if (!username) errors.username = '아이디를 입력해 주세요.'
  else if (username.length < LIMITS.USERNAME_MIN || username.length > LIMITS.USERNAME_MAX)
    errors.username = `아이디는 ${LIMITS.USERNAME_MIN}~${LIMITS.USERNAME_MAX}자로 입력해 주세요.`
  else if (!USERNAME_PATTERN.test(username))
    errors.username = '아이디는 영문, 숫자, 밑줄(_)만 쓸 수 있어요.'

  if (!email) errors.email = '이메일을 입력해 주세요.'
  else if (!isValidEmail(email)) errors.email = '이메일 형식을 확인해 주세요.'

  if (!form.password1) errors.password1 = '비밀번호를 입력해 주세요.'
  else if (form.password1.length < PASSWORD_MIN)
    errors.password1 = `비밀번호는 ${PASSWORD_MIN}자 이상이어야 해요.`

  if (!form.password2) errors.password2 = '비밀번호를 한 번 더 입력해 주세요.'
  else if (form.password1 && form.password1 !== form.password2)
    errors.password2 = '비밀번호가 서로 달라요.'

  return errors
}
