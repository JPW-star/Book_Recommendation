import { useUiStore } from '@/stores/ui'

/**
 * 확인 대화상자. window.confirm() 대신 쓴다. 문자열만 넘기면 message 로 쓴다.
 *
 * @example
 * const confirm = useConfirm()
 * if (await confirm({ title: '스레드 삭제', message: '삭제하면 되돌릴 수 없어요.', confirmText: '삭제', tone: 'danger' })) { ... }
 *
 * @returns {(options: string | {title?:string, message?:string, confirmText?:string, cancelText?:string, tone?:'default'|'danger'}) => Promise<boolean>}
 */
export function useConfirm() {
  const ui = useUiStore()
  return (options) => ui.openConfirm(typeof options === 'string' ? { message: options } : options)
}
