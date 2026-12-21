/**
 * UI 스토어 — 토스트 큐와 확인 대화상자. 직접 쓰지 말고 useToast()/useConfirm() 을 쓴다.
 * ToastHost·ConfirmDialog(App.vue 에 한 번만 배치)가 이 상태를 그린다.
 */
import { ref } from 'vue'
import { defineStore } from 'pinia'

let toastSeq = 0
const MAX_TOASTS = 4

export const useUiStore = defineStore('ui', () => {
  /** @type {import('vue').Ref<{id:number, type:'success'|'error'|'info'|'warning', message:string, title?:string, duration:number}[]>} */
  const toasts = ref([])
  /**
   * 열린 확인 대화상자. 없으면 null.
   * @type {import('vue').Ref<null|{title:string, message:string, confirmText:string, cancelText:string, tone:'default'|'danger'}>}
   */
  const confirmState = ref(null)

  const timers = new Map()
  let confirmResolver = null

  function dismissToast(id) {
    toasts.value = toasts.value.filter((t) => t.id !== id)
    clearTimeout(timers.get(id))
    timers.delete(id)
  }

  /**
   * @param {{type?:'success'|'error'|'info'|'warning', message:string, title?:string, duration?:number}} toast
   *   duration 0 이면 자동으로 닫히지 않는다. 기본 4초(에러는 6초).
   * @returns {number} toast id
   */
  function pushToast({ type = 'info', message, title, duration }) {
    const id = ++toastSeq
    const ms = duration ?? (type === 'error' ? 6000 : 4000)
    toasts.value = [...toasts.value, { id, type, message, title, duration: ms }]
    while (toasts.value.length > MAX_TOASTS) dismissToast(toasts.value[0].id)
    if (ms > 0)
      timers.set(
        id,
        setTimeout(() => dismissToast(id), ms),
      )
    return id
  }

  function clearToasts() {
    toasts.value.forEach((t) => clearTimeout(timers.get(t.id)))
    timers.clear()
    toasts.value = []
  }

  /**
   * 확인 대화상자를 열고 사용자의 선택을 기다린다. 이미 열려 있으면 이전 것은 false 로 닫힌다.
   * @param {{title?:string, message?:string, confirmText?:string, cancelText?:string, tone?:'default'|'danger'}} options
   * @returns {Promise<boolean>}
   */
  function openConfirm(options = {}) {
    if (confirmResolver) resolveConfirm(false)
    confirmState.value = {
      title: options.title ?? '확인',
      message: options.message ?? '',
      confirmText: options.confirmText ?? '확인',
      cancelText: options.cancelText ?? '취소',
      tone: options.tone ?? 'default',
    }
    return new Promise((resolve) => {
      confirmResolver = resolve
    })
  }

  /** @param {boolean} result */
  function resolveConfirm(result) {
    const resolve = confirmResolver
    confirmResolver = null
    confirmState.value = null
    resolve?.(Boolean(result))
  }

  return {
    toasts,
    confirmState,
    pushToast,
    dismissToast,
    clearToasts,
    openConfirm,
    resolveConfirm,
  }
})
