import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { useConfirm } from '@/composables/useConfirm'
import { useToast } from '@/composables/useToast'
import { ApiError } from '@/api/http'
import { useUiStore } from '@/stores/ui'

beforeEach(() => setActivePinia(createPinia()))

describe('ui store / useToast', () => {
  it('토스트를 쌓고 시간이 지나면 닫는다', () => {
    vi.useFakeTimers()
    const ui = useUiStore()
    const toast = useToast()

    toast.success('저장했어요')
    toast.error(new ApiError({ status: 400, code: 'x', message: '입력값 오류' }))
    expect(ui.toasts.map((t) => [t.type, t.message])).toEqual([
      ['success', '저장했어요'],
      ['error', '입력값 오류'],
    ])

    vi.advanceTimersByTime(4000)
    expect(ui.toasts).toHaveLength(1)
    vi.advanceTimersByTime(2000)
    expect(ui.toasts).toHaveLength(0)
    vi.useRealTimers()
  })

  it('취소된 요청 에러는 토스트로 띄우지 않는다', () => {
    const ui = useUiStore()
    useToast().error(new ApiError({ status: 0, code: 'canceled', message: '취소' }))
    expect(ui.toasts).toHaveLength(0)
  })
})

describe('useConfirm', () => {
  it('사용자의 선택으로 resolve 되고, 새 확인창은 이전 것을 false 로 닫는다', async () => {
    const ui = useUiStore()
    const confirm = useConfirm()

    const first = confirm({ title: '삭제', message: '정말요?', tone: 'danger' })
    expect(ui.confirmState).toMatchObject({ title: '삭제', tone: 'danger', confirmText: '확인' })

    const second = confirm('계속할까요?')
    await expect(first).resolves.toBe(false)
    expect(ui.confirmState.message).toBe('계속할까요?')

    ui.resolveConfirm(true)
    await expect(second).resolves.toBe(true)
    expect(ui.confirmState).toBeNull()
  })
})
