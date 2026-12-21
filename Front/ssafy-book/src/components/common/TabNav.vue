<script setup>
/**
 * TabNav — WAI-ARIA 탭 목록(role=tablist). 방향키/Home/End 로 이동하며 선택된다(자동 활성화).
 * 패널은 부모가 그린다: <div role="tabpanel" :id="`${idPrefix}-panel-${value}`" :aria-labelledby="`${idPrefix}-tab-${value}`">
 * 보통은 선택된 탭의 패널만 DOM 에 있으므로 aria-controls 는 선택된 탭에만 붙인다(없는 id 를 가리키지 않게).
 * 모든 패널을 늘 그려 두는 화면(v-show 등)은 allPanelsRendered 를 켠다.
 *
 * v-model: 선택된 탭 value
 * Props
 * - tabs: [{ value, label, count?, disabled? }]
 * - ariaLabel: 탭 목록 이름(필수 권장)
 * - idPrefix: 탭/패널 id 접두사 (기본 자동)
 * - variant: 'underline' | 'pill'
 * - allPanelsRendered: 모든 탭의 패널이 DOM 에 있으면 true → 모든 탭에 aria-controls
 * Emits: update:modelValue, change(value)
 */
import { nextTick, ref, useId } from 'vue'

const model = defineModel({ type: [String, Number], default: null })

const props = defineProps({
  tabs: { type: Array, required: true },
  ariaLabel: { type: String, default: '' },
  idPrefix: { type: String, default: '' },
  variant: {
    type: String,
    default: 'underline',
    validator: (v) => ['underline', 'pill'].includes(v),
  },
  allPanelsRendered: { type: Boolean, default: false },
})

const emit = defineEmits(['change'])

const autoId = useId()
const prefix = props.idPrefix || `tabs-${autoId}`
const tabRefs = ref([])

function select(tab) {
  if (tab.disabled || tab.value === model.value) return
  model.value = tab.value
  emit('change', tab.value)
}

async function onKeydown(event, index) {
  const enabled = props.tabs.map((t, i) => (t.disabled ? -1 : i)).filter((i) => i >= 0)
  const pos = enabled.indexOf(index)
  let next = null
  if (event.key === 'ArrowRight') next = enabled[(pos + 1) % enabled.length]
  else if (event.key === 'ArrowLeft') next = enabled[(pos - 1 + enabled.length) % enabled.length]
  else if (event.key === 'Home') next = enabled[0]
  else if (event.key === 'End') next = enabled[enabled.length - 1]
  if (next === null || next === undefined) return
  event.preventDefault()
  select(props.tabs[next])
  await nextTick()
  tabRefs.value[next]?.focus()
}

const isSelected = (tab, index) =>
  model.value === null || model.value === undefined ? index === 0 : tab.value === model.value
</script>

<template>
  <div class="tabs" :class="`tabs--${variant}`" role="tablist" :aria-label="ariaLabel || undefined">
    <button
      v-for="(tab, index) in tabs"
      :id="`${prefix}-tab-${tab.value}`"
      :key="tab.value"
      ref="tabRefs"
      type="button"
      role="tab"
      class="tabs__tab"
      :class="{ 'is-selected': isSelected(tab, index) }"
      :aria-selected="String(isSelected(tab, index))"
      :aria-controls="
        allPanelsRendered || isSelected(tab, index) ? `${prefix}-panel-${tab.value}` : undefined
      "
      :tabindex="isSelected(tab, index) ? 0 : -1"
      :disabled="tab.disabled"
      @click="select(tab)"
      @keydown="onKeydown($event, index)"
    >
      {{ tab.label }}
      <span v-if="tab.count !== undefined && tab.count !== null" class="tabs__count">
        {{ tab.count }}
      </span>
    </button>
  </div>
</template>

<style scoped>
.tabs {
  display: flex;
  gap: var(--sp-1);
  overflow-x: auto;
  scrollbar-width: none;
}

.tabs--underline {
  border-bottom: 1px solid var(--border);
}

.tabs__tab {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: var(--sp-2);
  min-height: 44px;
  padding: 0 var(--sp-4);
  font-size: var(--fs-16);
  font-weight: 500;
  color: var(--text-muted);
  white-space: nowrap;
  border-radius: var(--radius-sm) var(--radius-sm) 0 0;
  transition:
    color var(--dur-fast) var(--ease),
    background-color var(--dur-fast) var(--ease);
}

.tabs__tab:hover:not(:disabled) {
  color: var(--text-strong);
  background: var(--garden-50);
}

.tabs__tab:disabled {
  opacity: 0.5;
}

.tabs--underline .tabs__tab.is-selected {
  color: var(--text-strong);
  font-weight: 700;
}

.tabs--underline .tabs__tab.is-selected::after {
  content: '';
  position: absolute;
  left: var(--sp-2);
  right: var(--sp-2);
  bottom: -1px;
  height: 3px;
  background: var(--garden-600);
  border-radius: var(--radius-pill) var(--radius-pill) 0 0;
}

.tabs--pill {
  gap: var(--sp-2);
}

.tabs--pill .tabs__tab {
  min-height: 40px;
  border-radius: var(--radius-pill);
  background: var(--surface);
  border: 1px solid var(--border);
  font-size: var(--fs-14);
}

.tabs--pill .tabs__tab.is-selected {
  background: var(--garden-600);
  border-color: var(--garden-600);
  color: var(--text-inverse);
}

.tabs__count {
  min-width: 22px;
  padding: 0 6px;
  font-size: var(--fs-12);
  font-weight: 600;
  line-height: 20px;
  text-align: center;
  color: var(--garden-700);
  background: var(--garden-100);
  border-radius: var(--radius-pill);
}

.tabs--pill .tabs__tab.is-selected .tabs__count {
  background: var(--garden-800);
  color: var(--text-inverse);
}
</style>
