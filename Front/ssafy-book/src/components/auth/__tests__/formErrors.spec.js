import { describe, expect, it } from 'vitest'

import { ApiError } from '@/api/http'
import {
  EMAIL_CONFLICT_MESSAGE,
  GOOGLE_DISABLED_MESSAGE,
  googleErrorMessage,
  isGoogleDisabledError,
  toFormErrors,
  validateSignUp,
} from '@/components/auth/formErrors'

const apiError = (init) =>
  new ApiError({
    status: 400,
    code: 'validation_error',
    message: '입력값을 확인해 주세요.',
    ...init,
  })

describe('toFormErrors', () => {
  it('필드 에러는 첫 메시지만 fields 로, 폼 메시지는 비운다', () => {
    const err = apiError({ details: { username: ['이미 있는 아이디예요.', '두 번째'] } })
    expect(toFormErrors(err, { fields: ['username', 'password'] })).toEqual({
      fields: { username: '이미 있는 아이디예요.' },
      form: '',
    })
  })

  it('non_field_errors·detail 과 폼에 없는 필드는 form 으로 모은다', () => {
    const err = apiError({
      details: {
        non_field_errors: ['비밀번호가 서로 달라요.'],
        token: ['만료됨'],
        email: ['형식 오류'],
      },
    })
    const result = toFormErrors(err, { fields: ['email'] })
    expect(result.fields).toEqual({ email: '형식 오류' })
    expect(result.form).toBe('비밀번호가 서로 달라요. 만료됨')
  })

  it('fieldMap 으로 서버 필드명을 폼 필드명으로 바꾼다', () => {
    const err = apiError({ details: { favorite_category_ids: ['없는 카테고리예요.'] } })
    const result = toFormErrors(err, {
      fields: ['email', 'favorite_categories'],
      fieldMap: { favorite_category_ids: 'favorite_categories' },
    })
    expect(result).toEqual({ fields: { favorite_categories: '없는 카테고리예요.' }, form: '' })
  })

  it('details 가 없으면 err.message 를 폼 메시지로 쓴다(401 invalid_credentials 등)', () => {
    const err = new ApiError({
      status: 401,
      code: 'invalid_credentials',
      message: '아이디 또는 비밀번호가 올바르지 않습니다.',
    })
    expect(toFormErrors(err, { fields: ['username'] })).toEqual({
      fields: {},
      form: '아이디 또는 비밀번호가 올바르지 않습니다.',
    })
  })

  it('fields 를 주지 않으면 모든 필드를 그대로 둔다', () => {
    const err = apiError({ details: { anything: '문자열 메시지' } })
    expect(toFormErrors(err).fields).toEqual({ anything: '문자열 메시지' })
  })

  it('취소된 요청은 아무 에러도 만들지 않는다', () => {
    const err = new ApiError({ status: 0, code: 'canceled', message: '취소' })
    expect(toFormErrors(err)).toEqual({ fields: {}, form: '' })
  })
})

describe('googleErrorMessage', () => {
  it('409 email_conflict 는 비밀번호 로그인을 안내한다', () => {
    const err = new ApiError({ status: 409, code: 'email_conflict', message: 'conflict' })
    expect(googleErrorMessage(err)).toBe(EMAIL_CONFLICT_MESSAGE)
  })

  it('invalid_google_token 은 서버 메시지를 쓴다', () => {
    const err = new ApiError({ status: 400, code: 'invalid_google_token', message: '토큰 오류' })
    expect(googleErrorMessage(err)).toBe('토큰 오류')
  })

  it('503 google_login_disabled 만 비활성으로 본다(google_unavailable 은 일시 장애)', () => {
    const disabled = new ApiError({ status: 503, code: 'google_login_disabled', message: 'off' })
    const unavailable = new ApiError({
      status: 503,
      code: 'google_unavailable',
      message: '잠시 후',
    })
    expect(isGoogleDisabledError(disabled)).toBe(true)
    expect(isGoogleDisabledError(unavailable)).toBe(false)
    expect(googleErrorMessage(disabled)).toBe(GOOGLE_DISABLED_MESSAGE)
    expect(googleErrorMessage(unavailable)).toBe('잠시 후')
  })
})

describe('validateSignUp', () => {
  const valid = {
    username: 'garden_01',
    email: 'g@example.com',
    password1: 'pw123456!',
    password2: 'pw123456!',
  }

  it('올바른 값이면 에러가 없다', () => {
    expect(validateSignUp(valid)).toEqual({})
  })

  it('비어 있으면 모든 필드에 에러', () => {
    const errors = validateSignUp({ username: ' ', email: '', password1: '', password2: '' })
    expect(Object.keys(errors).sort()).toEqual(['email', 'password1', 'password2', 'username'])
  })

  it('아이디 길이·문자, 이메일 형식, 비밀번호 길이·일치를 확인한다', () => {
    expect(validateSignUp({ ...valid, username: 'ab' }).username).toMatch('3~20자')
    expect(validateSignUp({ ...valid, username: '정원사' }).username).toMatch('영문')
    expect(validateSignUp({ ...valid, email: 'nope' }).email).toMatch('형식')
    expect(validateSignUp({ ...valid, password1: 'short', password2: 'short' }).password1).toMatch(
      '8자',
    )
    expect(validateSignUp({ ...valid, password2: 'different!' }).password2).toMatch('서로 달라요')
  })
})
