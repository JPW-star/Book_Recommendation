import { getCurrentScope, onScopeDispose, ref, shallowRef } from 'vue'

import { normalizeError } from '@/api/http'

/**
 * 비동기 함수 하나의 loading/error/data 상태를 관리한다.
 * 겹쳐서 호출되면 마지막 호출의 결과만 반영한다(오래된 응답 무시).
 *
 * @template T
 * @param {(...args:any[]) => Promise<T>} fn
 * @param {{immediate?:boolean, initialData?:T, onError?:(e:import('@/api/http').ApiError)=>void,
 *   onSuccess?:(data:T)=>void}} [options]
 * @returns {{data:import('vue').Ref<T>, error:import('vue').Ref<import('@/api/http').ApiError|null>,
 *   loading:import('vue').Ref<boolean>, execute:(...args:any[]) => Promise<T|undefined>, reset:()=>void}}
 *   execute 는 성공하면 결과를, 실패하면 undefined 를 돌려준다(reject 하지 않음). 실패 여부는 error 를 본다.
 *
 * @example
 * const { data: book, loading, error, execute } = useAsync(() => getBook(props.id), { immediate: true })
 */
export function useAsync(fn, { immediate = false, initialData = null, onError, onSuccess } = {}) {
  const data = shallowRef(initialData)
  const error = shallowRef(null)
  const loading = ref(false)

  let callId = 0
  let disposed = false
  if (getCurrentScope()) onScopeDispose(() => (disposed = true))

  async function execute(...args) {
    const id = ++callId
    loading.value = true
    error.value = null
    try {
      const result = await fn(...args)
      if (id === callId && !disposed) {
        data.value = result
        onSuccess?.(result)
      }
      return result
    } catch (e) {
      const normalized = normalizeError(e)
      if (id === callId && !disposed && !normalized.isCanceled) {
        error.value = normalized
        onError?.(normalized)
      }
      return undefined
    } finally {
      if (id === callId && !disposed) loading.value = false
    }
  }

  function reset() {
    callId++
    data.value = initialData
    error.value = null
    loading.value = false
  }

  if (immediate) execute()

  return { data, error, loading, execute, reset }
}
