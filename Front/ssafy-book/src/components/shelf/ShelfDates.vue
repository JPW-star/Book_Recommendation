<script setup>
/**
 * ShelfDates — 읽기 시작한 날 / 다 읽은 날 입력(type=date). '다 읽음'일 때만 다 읽은 날을 보여 준다.
 * 다 읽은 날이 시작한 날보다 앞서면 에러를 보여 주고 내보내지 않는다. 미래 날짜는 고를 수 없다.
 *
 * Props: status('READING'|'READ'), startedAt, finishedAt ('YYYY-MM-DD'|null), disabled
 * Emits: update({ started_at, finished_at? })
 */
import { computed, ref, watch } from 'vue'

import { SHELF_STATUS } from '@/utils/constants'
import FormField from '@/components/common/FormField.vue'
import { todayInSeoul } from './useShelfEntry'

const props = defineProps({
  status: { type: String, required: true },
  startedAt: { type: String, default: null },
  finishedAt: { type: String, default: null },
  disabled: { type: Boolean, default: false },
})

const emit = defineEmits(['update'])

const today = todayInSeoul()
const started = ref(props.startedAt ?? '')
const finished = ref(props.finishedAt ?? '')

watch(
  () => props.startedAt,
  (value) => (started.value = value ?? ''),
)
watch(
  () => props.finishedAt,
  (value) => (finished.value = value ?? ''),
)

const showFinished = computed(() => props.status === SHELF_STATUS.READ.value)

const error = computed(() =>
  showFinished.value && started.value && finished.value && finished.value < started.value
    ? '다 읽은 날은 시작한 날보다 앞설 수 없어요.'
    : '',
)

function onChange(field, value) {
  if (field === 'started') started.value = value
  else finished.value = value
  if (error.value) return
  const dates = { started_at: started.value || null }
  if (showFinished.value) dates.finished_at = finished.value || null
  emit('update', dates)
}
</script>

<template>
  <div class="shelf-dates">
    <FormField
      label="읽기 시작한 날"
      type="date"
      :model-value="started"
      :max="finished && showFinished ? finished : today"
      :disabled="disabled"
      @update:model-value="onChange('started', $event)"
    />
    <FormField
      v-if="showFinished"
      label="다 읽은 날"
      type="date"
      :model-value="finished"
      :min="started || undefined"
      :max="today"
      :error="error"
      hint="비워 두면 오늘 날짜로 저장돼요."
      :disabled="disabled"
      @update:model-value="onChange('finished', $event)"
    />
  </div>
</template>

<style scoped>
.shelf-dates {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: var(--sp-3);
}
</style>
