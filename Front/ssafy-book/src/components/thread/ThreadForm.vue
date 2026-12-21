<script setup>
/**
 * ThreadForm — 스레드 작성/수정 입력 필드(제목, 내용, 읽은 날)와 제출 버튼. 요청은 부모가 보낸다.
 *
 * v-model: {title, content, readDate} (threadForm.js 의 ThreadFormState)
 * Props
 * - errors: {title?, content?, read_date?} 필드 에러
 * - submitting: 제출 중
 * - mode: 'create' | 'edit' (버튼 문구)
 * Emits: submit, cancel
 */
import { computed } from 'vue'

import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import { LIMITS } from '@/utils/constants'
import { formatNumber } from '@/utils/format'
import { todayISO } from './threadForm'

const form = defineModel({ type: Object, required: true })

defineProps({
  errors: { type: Object, default: () => ({}) },
  submitting: { type: Boolean, default: false },
  mode: { type: String, default: 'create', validator: (v) => ['create', 'edit'].includes(v) },
})

const emit = defineEmits(['submit', 'cancel'])

const today = todayISO()
const contentLength = computed(() => Array.from(form.value.content ?? '').length)

function update(key, value) {
  form.value = { ...form.value, [key]: value }
}
</script>

<template>
  <form class="thread-form" novalidate @submit.prevent="emit('submit')">
    <FormField
      :model-value="form.title"
      label="제목"
      placeholder="이 책에서 남기고 싶은 한 문장"
      :maxlength="LIMITS.THREAD_TITLE_MAX"
      show-count
      required
      :error="errors.title"
      autocomplete="off"
      @update:model-value="update('title', $event)"
    />

    <FormField
      :model-value="form.content"
      as="textarea"
      label="내용"
      placeholder="책을 읽으며 느낀 점, 기억에 남는 구절, 함께 나누고 싶은 생각을 자유롭게 적어 주세요."
      :rows="14"
      required
      :error="errors.content"
      :hint="`${formatNumber(contentLength)}자 · 줄바꿈은 그대로 보여요`"
      @update:model-value="update('content', $event)"
    />

    <FormField
      :model-value="form.readDate"
      type="date"
      label="읽은 날 (선택)"
      hint="다 읽은 날을 남겨 두면 나중에 독서 기록을 돌아보기 좋아요."
      :max="today"
      :error="errors.read_date"
      class="thread-form__date"
      @update:model-value="update('readDate', $event)"
    />

    <div class="thread-form__actions">
      <BaseButton variant="secondary" :disabled="submitting" @click="emit('cancel')">
        취소
      </BaseButton>
      <BaseButton type="submit" :loading="submitting">
        {{ mode === 'edit' ? '수정 완료' : '기록 남기기' }}
      </BaseButton>
    </div>
  </form>
</template>

<style scoped>
.thread-form {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.thread-form__date {
  max-width: 280px;
}

.thread-form__actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--sp-3);
  padding-top: var(--sp-2);
}

@media (max-width: 480px) {
  .thread-form__date {
    max-width: none;
  }

  .thread-form__actions > * {
    flex: 1;
  }
}
</style>
