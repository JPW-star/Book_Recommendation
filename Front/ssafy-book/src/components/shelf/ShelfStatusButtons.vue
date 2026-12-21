<script setup>
/**
 * ShelfStatusButtons — 서재 상태 세그먼트 버튼(읽고 싶은 / 읽는 중 / 다 읽음). 토글 버튼 그룹(aria-pressed).
 *
 * Props: status — 현재 상태 값(없으면 null)
 * Emits: select(status) — 이미 선택된 버튼을 눌러도 내보낸다(부모가 판단)
 * Expose: focus() — 첫 버튼으로 포커스(서재에서 뺀 뒤 포커스 복귀용)
 */
import { ref } from 'vue'

import { SHELF_STATUS_OPTIONS } from '@/utils/constants'

defineProps({
  status: { type: String, default: null },
})

const emit = defineEmits(['select'])

const group = ref(null)

defineExpose({
  focus: () => group.value?.querySelector('button')?.focus(),
})
</script>

<template>
  <div ref="group" class="shelf-status" role="group" aria-label="독서 상태">
    <button
      v-for="option in SHELF_STATUS_OPTIONS"
      :key="option.value"
      type="button"
      class="shelf-status__button"
      :class="{ 'is-active': status === option.value }"
      :aria-pressed="String(status === option.value)"
      @click="emit('select', option.value)"
    >
      <span aria-hidden="true">{{ option.icon }}</span>
      {{ option.label }}
    </button>
  </div>
</template>

<style scoped>
.shelf-status {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--sp-1);
  padding: var(--sp-1);
  background: var(--warm-100);
  border-radius: var(--radius-md);
}

.shelf-status__button {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  min-height: 56px;
  padding: var(--sp-2) var(--sp-1);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text);
  border-radius: var(--radius-sm);
  transition:
    background-color var(--dur-fast) var(--ease),
    color var(--dur-fast) var(--ease),
    box-shadow var(--dur-fast) var(--ease);
}

.shelf-status__button:hover {
  background: var(--surface);
}

.shelf-status__button.is-active {
  color: var(--text-inverse);
  background: var(--garden-600);
  box-shadow: var(--shadow-xs);
}
</style>
