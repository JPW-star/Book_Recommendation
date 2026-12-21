import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { nextTick } from 'vue'

import { ApiError } from '@/api/http'
import { createReport } from '@/api/moderation'
import ReportModal from '@/components/moderation/ReportModal.vue'
import { buildReportPayload, validateReport } from '@/components/moderation/reportForm'
import { useUiStore } from '@/stores/ui'

vi.mock('@/api/moderation', () => ({ createReport: vi.fn() }))

describe('reportForm', () => {
  it('사유는 필수이고 정해진 값이어야 한다', () => {
    expect(validateReport({ reason: null, detail: '' }).reason).toBeTruthy()
    expect(validateReport({ reason: 'NOPE', detail: '' }).reason).toBeTruthy()
    expect(validateReport({ reason: 'SPAM', detail: '' })).toEqual({})
  })

  it('자세한 내용은 500자(문자 단위)까지', () => {
    expect(validateReport({ reason: 'OTHER', detail: '가'.repeat(500) })).toEqual({})
    expect(validateReport({ reason: 'OTHER', detail: '가'.repeat(501) }).detail).toContain('500')
  })

  it('payload: detail 은 공백 정리 후 비면 뺀다', () => {
    const target = { targetType: 'comment', targetId: 3 }
    expect(buildReportPayload(target, { reason: 'SPAM', detail: '  ' })).toEqual({
      target_type: 'comment',
      target_id: 3,
      reason: 'SPAM',
    })
    expect(buildReportPayload(target, { reason: 'ABUSE', detail: ' 욕설 ' }).detail).toBe('욕설')
  })
})

describe('ReportModal', () => {
  let pinia
  let wrapper

  beforeEach(() => {
    pinia = createPinia()
    setActivePinia(pinia)
    vi.mocked(createReport).mockReset()
  })

  afterEach(() => {
    wrapper?.unmount()
    document.body.innerHTML = ''
    document.documentElement.className = ''
  })

  async function open(props = {}) {
    wrapper = mount(ReportModal, {
      props: { modelValue: true, targetType: 'thread', targetId: 5, ...props },
      global: { plugins: [pinia] },
      attachTo: document.body,
    })
    await nextTick()
    return wrapper
  }

  const form = () => document.body.querySelector('form')
  const submit = async () => {
    form().dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }))
    await flushPromises()
  }
  const choose = async (value) => {
    const radio = document.body.querySelector(`input[type="radio"][value="${value}"]`)
    radio.checked = true
    radio.dispatchEvent(new Event('change'))
    await nextTick()
  }

  it('사유를 고르지 않으면 요청하지 않고 에러를 보여 준다', async () => {
    await open()
    await submit()
    expect(createReport).not.toHaveBeenCalled()
    expect(document.body.textContent).toContain('신고 사유를 선택해 주세요.')
    expect(document.body.querySelector('fieldset').getAttribute('aria-invalid')).toBe('true')
  })

  it('접수되면 성공 토스트, reported 이벤트, 닫기', async () => {
    vi.mocked(createReport).mockResolvedValue({ id: 1 })
    await open()
    await choose('SPOILER')
    await submit()

    expect(createReport).toHaveBeenCalledWith({
      target_type: 'thread',
      target_id: 5,
      reason: 'SPOILER',
    })
    expect(wrapper.emitted('reported')).toHaveLength(1)
    expect(wrapper.emitted('update:modelValue')?.at(-1)).toEqual([false])
    expect(useUiStore().toasts.at(-1).type).toBe('success')
  })

  it('409 면 "이미 신고한 글입니다" 안내 후 닫는다', async () => {
    vi.mocked(createReport).mockRejectedValue(
      new ApiError({ status: 409, code: 'conflict', message: '이미 처리된 요청입니다.' }),
    )
    await open()
    await choose('SPAM')
    await submit()

    const toast = useUiStore().toasts.at(-1)
    expect(toast).toMatchObject({ type: 'info', message: '이미 신고한 글입니다.' })
    expect(wrapper.emitted('update:modelValue')?.at(-1)).toEqual([false])
  })

  it('400 필드 에러는 폼에 보여 주고 열어 둔다', async () => {
    vi.mocked(createReport).mockRejectedValue(
      new ApiError({
        status: 400,
        code: 'validation_error',
        message: '입력값 오류',
        details: { detail: ['너무 깁니다.'] },
      }),
    )
    await open({ targetType: 'comment', targetId: 9 })
    await choose('OTHER')
    await submit()

    expect(document.body.textContent).toContain('너무 깁니다.')
    expect(wrapper.emitted('update:modelValue')).toBeUndefined()
  })
})
