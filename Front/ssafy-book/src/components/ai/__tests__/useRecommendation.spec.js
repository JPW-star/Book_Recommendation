import { describe, expect, it, vi } from 'vitest'
import { effectScope } from 'vue'

import { ApiError } from '@/api/http'
import {
  ALL_CATEGORIES,
  buildRecommendationPayload,
  createRecommendationForm,
  describeFallback,
  describeRecommendationError,
  useRecommendation,
  validateRecommendationForm,
} from '@/components/ai/useRecommendation'

const filled = { category: 3, mood: '잔잔한', difficulty: '일반 독서', extraRequest: '' }

/** signal 이 abort 되면 axios 처럼 ERR_CANCELED 로 reject 하는 가짜 요청 */
function abortableRequest() {
  const calls = []
  const request = vi.fn((payload, { signal }) => {
    calls.push({ payload, signal })
    return new Promise((resolve, reject) => {
      signal.addEventListener('abort', () =>
        reject(Object.assign(new Error('canceled'), { code: 'ERR_CANCELED' })),
      )
      calls.at(-1).resolve = resolve
    })
  })
  return { request, calls }
}

describe('recommendation form helpers', () => {
  it('payload: category 는 숫자, extra_request 는 정리 후 비면 뺀다', () => {
    expect(buildRecommendationPayload({ ...filled, category: '3', extraRequest: '   ' })).toEqual({
      category: 3,
      mood: '잔잔한',
      difficulty: '일반 독서',
    })
    expect(buildRecommendationPayload({ ...filled, extraRequest: ' 짧은 책 ' })).toEqual({
      category: 3,
      mood: '잔잔한',
      difficulty: '일반 독서',
      extra_request: '짧은 책',
    })
  })

  it('필수 선택지와 추가 요청 길이(300자)를 검증한다', () => {
    expect(Object.keys(validateRecommendationForm(createRecommendationForm()))).toEqual([
      'category',
      'mood',
      'difficulty',
    ])
    expect(validateRecommendationForm(filled)).toEqual({})
    expect(validateRecommendationForm({ ...filled, category: 0 })).toEqual({})
    expect(
      validateRecommendationForm({ ...filled, extraRequest: '가'.repeat(301) }).extra_request,
    ).toContain('300')
  })

  it("'전체 분야'는 고른 것으로 치고 category: null 로 보낸다(명세 §4.8)", () => {
    const all = { ...filled, category: ALL_CATEGORIES }
    expect(validateRecommendationForm(all)).toEqual({})
    expect(buildRecommendationPayload(all)).toEqual({
      category: null,
      mood: '잔잔한',
      difficulty: '일반 독서',
    })
    // 아무것도 고르지 않은 상태(null)는 여전히 에러다.
    expect(validateRecommendationForm({ ...filled, category: null }).category).toBeTruthy()
    expect(createRecommendationForm().category).toBeNull()
  })

  it('describeFallback: fallback_reason 별로 문구를 고르고 AI 추천이면 null', () => {
    const fb = (fallback_reason) => describeFallback({ source: 'FALLBACK', fallback_reason })

    expect(describeFallback({ source: 'AI', fallback_reason: null })).toBeNull()
    expect(describeFallback({ source: 'AI', fallback_reason: 'partial' })).toBeNull()
    expect(describeFallback(null)).toBeNull()

    expect(fb('not_configured')).toMatchObject({ label: '대체 추천', retryable: false })
    expect(fb('not_configured').message).toContain('아직 준비되지 않아')
    expect(fb('unavailable')).toMatchObject({ retryable: true })
    expect(fb('unavailable').message).toContain('지연')
    expect(fb('no_candidates').message).toContain('후보가 부족해')
    expect(fb('partial')).toMatchObject({ label: '일부 대체 추천', retryable: false })
    expect(fb('partial').message).toContain('일부는 인기 도서로')
    // 모르는 이유·null(아직 배포 전 백엔드)은 중립 문구, 다시 시도 안내 없음
    for (const reason of [null, undefined, 'something_new']) {
      expect(fb(reason)).toMatchObject({ label: '대체 추천', retryable: false })
      expect(fb(reason).message).not.toContain('지연')
    }
  })

  it('429·타임아웃·서버 오류를 사용자 문구로 바꾼다', () => {
    const err = (status, code, message = 'm') => new ApiError({ status, code, message })
    expect(describeRecommendationError(err(429, 'throttled'))).toContain('20번')
    expect(describeRecommendationError(err(0, 'timeout'))).toContain('오래')
    expect(describeRecommendationError(err(502, 'server_error'))).toContain('추천 서버')
    expect(describeRecommendationError(err(400, 'validation_error', '잘못된 분위기'))).toBe(
      '잘못된 분위기',
    )
    expect(describeRecommendationError(null)).toBe('')
  })
})

describe('useRecommendation', () => {
  it('요청 중에는 다시 보내지 않고, 끝나면 결과를 담는다', async () => {
    const { request, calls } = abortableRequest()
    const rec = useRecommendation({ request })

    const first = rec.submit({ ...filled, extraRequest: '여름' })
    expect(rec.loading.value).toBe(true)
    await expect(rec.submit(filled)).resolves.toBeNull()
    expect(request).toHaveBeenCalledTimes(1)
    expect(calls[0].payload).toEqual({
      ...buildRecommendationPayload(filled),
      extra_request: '여름',
    })

    const result = { id: 1, source: 'AI', items: [] }
    calls[0].resolve(result)
    await expect(first).resolves.toEqual(result)
    expect(rec.result.value).toEqual(result)
    expect(rec.loading.value).toBe(false)
    expect(rec.error.value).toBeNull()
  })

  it('cancel() 은 요청을 abort 하고 에러 없이 canceled 로 끝난다', async () => {
    const { request, calls } = abortableRequest()
    const rec = useRecommendation({ request })

    const pending = rec.submit(filled)
    rec.cancel()
    await expect(pending).resolves.toBeNull()
    expect(calls[0].signal.aborted).toBe(true)
    expect(rec.canceled.value).toBe(true)
    expect(rec.error.value).toBeNull()
    expect(rec.loading.value).toBe(false)
  })

  it('실패하면 error 에 ApiError 를 담고 retry() 는 마지막 입력으로 다시 보낸다', async () => {
    const request = vi
      .fn()
      .mockRejectedValueOnce(new ApiError({ status: 429, code: 'throttled', message: '많음' }))
      .mockResolvedValueOnce({ id: 2, source: 'FALLBACK', items: [] })
    const rec = useRecommendation({ request })

    await rec.submit(filled)
    expect(rec.error.value.status).toBe(429)

    await rec.retry()
    expect(request).toHaveBeenCalledTimes(2)
    expect(request.mock.calls[1][0]).toEqual(request.mock.calls[0][0])
    expect(rec.error.value).toBeNull()
    expect(rec.result.value.source).toBe('FALLBACK')
  })

  it("'전체 분야'로 실패한 요청도 retry() 가 category: null 로 다시 보낸다", async () => {
    const request = vi
      .fn()
      .mockRejectedValueOnce(new ApiError({ status: 503, code: 'server_error', message: '오류' }))
      .mockResolvedValueOnce({ id: 3, source: 'AI', items: [] })
    const rec = useRecommendation({ request })

    await rec.submit({ ...filled, category: ALL_CATEGORIES })
    await rec.retry()

    expect(request).toHaveBeenCalledTimes(2)
    expect(request.mock.calls[0][0].category).toBeNull()
    expect(request.mock.calls[1][0].category).toBeNull()
    expect(rec.result.value.id).toBe(3)
  })

  it('스코프가 끝나면(화면 이탈) 진행 중인 요청을 취소한다', async () => {
    const { request, calls } = abortableRequest()
    const scope = effectScope()
    const rec = scope.run(() => useRecommendation({ request }))

    const pending = rec.submit(filled)
    scope.stop()
    await pending
    expect(calls[0].signal.aborted).toBe(true)
  })
})
