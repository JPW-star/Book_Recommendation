import { useUiStore } from '@/stores/ui'

/**
 * 토스트 알림. alert() 대신 쓴다.
 *
 * @example
 * const toast = useToast()
 * toast.success('저장했어요')
 * toast.error(err)              // ApiError 면 err.message 를 쓴다
 * toast.info('로그인이 필요합니다', { title: '알림', duration: 0 })
 */
export function useToast() {
  const ui = useUiStore()

  const show = (type, messageOrError, options = {}) => {
    if (messageOrError?.isCanceled) return null
    const message =
      typeof messageOrError === 'string'
        ? messageOrError
        : (messageOrError?.message ?? '알 수 없는 오류가 발생했습니다.')
    return ui.pushToast({ type, message, ...options })
  }

  return {
    show: (options) => ui.pushToast(options),
    success: (message, options) => show('success', message, options),
    error: (messageOrError, options) => show('error', messageOrError, options),
    info: (message, options) => show('info', message, options),
    warning: (message, options) => show('warning', message, options),
    dismiss: (id) => ui.dismissToast(id),
  }
}
