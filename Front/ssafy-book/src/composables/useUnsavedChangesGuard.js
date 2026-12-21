import { onBeforeUnmount, onMounted, toValue } from 'vue'
import { onBeforeRouteLeave } from 'vue-router'

import { useConfirm } from './useConfirm'

/**
 * 작성 중인 내용이 있을 때 페이지 이동을 확인한다(라우트 이동은 useConfirm, 새로고침/닫기는 beforeunload).
 * 라우트 컴포넌트(<RouterView> 가 직접 그리는 view)의 setup 에서만 쓴다.
 *
 * @param {import('vue').MaybeRefOrGetter<boolean>} isDirty
 * @param {{title?:string, message?:string}} [options]
 * @returns {{allowLeave:()=>void}} 저장 성공 후 이동하기 직전에 부르면 확인 없이 떠난다.
 *
 * @example
 * const { allowLeave } = useUnsavedChangesGuard(() => form.title !== initial.title)
 * async function submit() { await save(); allowLeave(); router.push(...) }
 */
export function useUnsavedChangesGuard(
  isDirty,
  {
    title = '작성 중인 내용이 있어요',
    message = '페이지를 떠나면 작성 중인 내용이 사라집니다. 그래도 나갈까요?',
  } = {},
) {
  const confirm = useConfirm()
  let bypass = false

  onBeforeRouteLeave(async () => {
    if (bypass || !toValue(isDirty)) return true
    return confirm({
      title,
      message,
      confirmText: '나가기',
      cancelText: '계속 작성',
      tone: 'danger',
    })
  })

  function onBeforeUnload(event) {
    if (bypass || !toValue(isDirty)) return
    event.preventDefault()
    event.returnValue = ''
  }

  onMounted(() => window.addEventListener('beforeunload', onBeforeUnload))
  onBeforeUnmount(() => window.removeEventListener('beforeunload', onBeforeUnload))

  return {
    allowLeave() {
      bypass = true
    },
  }
}
