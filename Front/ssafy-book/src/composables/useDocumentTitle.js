import { onBeforeUnmount, toValue, watchEffect } from 'vue'

import { APP_NAME } from '@/utils/constants'

/** '제목 · Book the Garden' 형태로 만든다. 값이 없으면 앱 이름만. */
export function formatDocumentTitle(title) {
  return title ? `${title} · ${APP_NAME}` : APP_NAME
}

/**
 * 데이터에 따라 바뀌는 문서 제목(도서명, 사용자명 등). 정적 제목은 라우트 meta.title 로 충분하다.
 * @param {import('vue').MaybeRefOrGetter<string|null|undefined>} title
 *
 * @example useDocumentTitle(() => book.value?.title)
 */
export function useDocumentTitle(title) {
  const stop = watchEffect(() => {
    const value = toValue(title)
    if (value) document.title = formatDocumentTitle(value)
  })
  onBeforeUnmount(stop)
}
