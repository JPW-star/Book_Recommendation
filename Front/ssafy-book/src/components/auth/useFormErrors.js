import { nextTick, ref, toValue } from 'vue'

import { toFormErrors } from './formErrors'

/**
 * 폼 하나의 필드 에러 + 폼 전체 에러 상태.
 *
 * @param {string[]} fieldNames  폼에 있는 필드 이름(서버 에러 중 이 밖의 것은 formError 로 간다)
 * @param {{fieldMap?: Record<string,string>}} [options]
 *
 * @example
 * const { errors, formError, clear, setLocal, fromError, focusFirstInvalid } = useFormErrors(['username', 'password'])
 * <FormField v-model="form.username" :error="errors.username" @update:model-value="clear('username')" />
 */
export function useFormErrors(fieldNames, { fieldMap } = {}) {
  /** @type {import('vue').Ref<Record<string,string>>} */
  const errors = ref({})
  const formError = ref('')

  /** 사용자가 고친 필드의 에러와 폼 전체 에러를 지운다. */
  function clear(name) {
    if (name && errors.value[name]) {
      const { [name]: _removed, ...rest } = errors.value
      errors.value = rest
    }
    formError.value = ''
  }

  function reset() {
    errors.value = {}
    formError.value = ''
  }

  /** 클라이언트 검증 결과를 넣는다. 에러가 있으면 true. */
  function setLocal(map) {
    errors.value = { ...map }
    formError.value = ''
    return Object.keys(map).length > 0
  }

  /** 서버 에러(ApiError)를 필드/폼 에러로 나눠 넣는다. */
  function fromError(err) {
    const result = toFormErrors(err, { fields: fieldNames, fieldMap })
    errors.value = result.fields
    formError.value = result.form
    return result
  }

  /** 첫 번째 잘못된 컨트롤로 포커스를 옮긴다(없으면 아무것도 하지 않는다). */
  async function focusFirstInvalid(root) {
    await nextTick()
    toValue(root)?.querySelector?.('[aria-invalid="true"]')?.focus()
  }

  return { errors, formError, clear, reset, setLocal, fromError, focusFirstInvalid }
}
