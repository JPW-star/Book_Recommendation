import { onBeforeUnmount, onMounted, toValue } from 'vue'

/**
 * 지정한 요소들 바깥을 누르면 handler 를 부른다(드롭다운·팝오버 닫기용).
 *
 * @param {import('vue').MaybeRefOrGetter<HTMLElement|null> | Array<import('vue').MaybeRefOrGetter<HTMLElement|null>>} targets
 * @param {(event:PointerEvent) => void} handler
 * @param {{enabled?:import('vue').MaybeRefOrGetter<boolean>}} [options]
 */
export function useClickOutside(targets, handler, { enabled = true } = {}) {
  const list = Array.isArray(targets) ? targets : [targets]

  function onPointerDown(event) {
    if (!toValue(enabled)) return
    const path = event.composedPath?.() ?? []
    const inside = list.some((t) => {
      const el = toValue(t)
      return el && (path.includes(el) || el.contains(event.target))
    })
    if (!inside) handler(event)
  }

  onMounted(() => document.addEventListener('pointerdown', onPointerDown, true))
  onBeforeUnmount(() => document.removeEventListener('pointerdown', onPointerDown, true))
}
