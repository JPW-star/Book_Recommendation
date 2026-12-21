/**
 * AI 추천 요청 상태와 순수 로직 (명세 §4.8 POST /recommendations/).
 *
 * - 요청은 최대 수십 초 걸릴 수 있다. 진행 중에는 다시 보내지 않고(이중 제출 방지), cancel() 로 취소한다.
 * - 화면을 떠나면(스코프 종료) 진행 중인 요청을 취소한다.
 * - 실패는 ApiError 로 error 에 담고, 사용자 문구는 describeRecommendationError() 로 만든다.
 */
import { getCurrentScope, onScopeDispose, ref, shallowRef } from 'vue'

import { normalizeError } from '@/api/http'
import { createRecommendation } from '@/api/recommendations'
import { LIMITS } from '@/utils/constants'

/** @typedef {{category:number|null, mood:string, difficulty:string, extraRequest:string}} RecommendationForm */

/** @returns {RecommendationForm} */
export function createRecommendationForm() {
  return { category: null, mood: '', difficulty: '', extraRequest: '' }
}

/**
 * @param {RecommendationForm} form
 * @returns {Record<string,string>} API 필드명(category, mood, difficulty, extra_request) 기준 에러
 */
export function validateRecommendationForm(form) {
  const errors = {}
  if (form.category === null || form.category === undefined || form.category === '') {
    errors.category = '장르를 골라 주세요.'
  }
  if (!form.mood) errors.mood = '분위기를 골라 주세요.'
  if (!form.difficulty) errors.difficulty = '읽기 난이도를 골라 주세요.'
  if (Array.from((form.extraRequest ?? '').trim()).length > LIMITS.AI_EXTRA_REQUEST_MAX) {
    errors.extra_request = `추가 요청은 ${LIMITS.AI_EXTRA_REQUEST_MAX}자 이내로 적어 주세요.`
  }
  return errors
}

/**
 * 요청 본문 `{category, mood, difficulty, extra_request?}`. extra_request 는 공백을 정리하고 비면 뺀다.
 * @param {RecommendationForm} form
 */
export function buildRecommendationPayload(form) {
  const payload = {
    category: Number(form.category),
    mood: form.mood,
    difficulty: form.difficulty,
  }
  const extra = (form.extraRequest ?? '').trim()
  if (extra) payload.extra_request = extra
  return payload
}

/**
 * 추천 실패를 사용자 문구로 바꾼다.
 * @param {import('@/api/http').ApiError|null} error
 */
export function describeRecommendationError(error) {
  if (!error) return ''
  if (error.status === 429 || error.code === 'throttled') {
    return 'AI 추천은 한 시간에 20번까지 받을 수 있어요. 잠시 쉬었다가 다시 시도해 주세요.'
  }
  if (error.code === 'timeout') {
    return 'AI 응답이 너무 오래 걸리고 있어요. 잠시 후 다시 시도해 주세요.'
  }
  if (error.status === 401) return '로그인이 만료되었어요. 다시 로그인한 뒤 시도해 주세요.'
  if (error.status >= 500) {
    return '추천 서버에 문제가 생겼어요. 잠시 후 다시 시도해 주세요.'
  }
  return error.message || '추천을 받지 못했어요. 다시 시도해 주세요.'
}

/**
 * @param {{request?:(payload:object, config:{signal:AbortSignal}) => Promise<object>}} [options]
 *   request: 테스트에서 바꿔 끼울 수 있는 요청 함수(기본 createRecommendation)
 */
export function useRecommendation({ request = createRecommendation } = {}) {
  /** @type {import('vue').ShallowRef<{id:number, source:'AI'|'FALLBACK', items:{book:object, reason:string}[]}|null>} */
  const result = shallowRef(null)
  const loading = ref(false)
  /** @type {import('vue').ShallowRef<import('@/api/http').ApiError|null>} */
  const error = shallowRef(null)
  /** 마지막 요청이 사용자 취소로 끝났는지 */
  const canceled = ref(false)

  let controller = null
  let lastForm = null

  /**
   * @param {RecommendationForm} form
   * @returns {Promise<object|null>} 성공하면 결과, 실패·취소·무시되면 null
   */
  async function submit(form) {
    if (loading.value) return null
    lastForm = { ...form }
    const current = new AbortController()
    controller = current
    loading.value = true
    error.value = null
    canceled.value = false
    try {
      const data = await request(buildRecommendationPayload(form), { signal: current.signal })
      result.value = data
      return data
    } catch (e) {
      const normalized = normalizeError(e)
      if (normalized.isCanceled) canceled.value = true
      else error.value = normalized
      return null
    } finally {
      if (controller === current) controller = null
      loading.value = false
    }
  }

  /** 진행 중인 요청을 취소한다. */
  function cancel() {
    controller?.abort()
  }

  /** 마지막 입력으로 다시 요청한다. */
  function retry() {
    return lastForm ? submit(lastForm) : Promise.resolve(null)
  }

  if (getCurrentScope()) onScopeDispose(cancel)

  return { result, loading, error, canceled, submit, cancel, retry }
}
