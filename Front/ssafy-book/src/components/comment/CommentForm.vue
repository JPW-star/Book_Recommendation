<script setup>
/**
 * CommentForm — 댓글 작성/수정 입력창. Ctrl(⌘)+Enter 로 제출, 수정 모드에서는 Esc 로 취소.
 * 요청은 부모가 보낸다(제출 상태·에러를 props 로 받는다).
 *
 * v-model: 내용(string)
 * Props
 * - mode: 'create' | 'edit'
 * - submitting: 요청 중(버튼 로딩, 입력 잠금)
 * - error: 필드 에러 문구
 * - label: 접근 가능한 이름(시각적으로 숨김)
 * Emits: submit, cancel(수정 모드)
 */
import { computed, nextTick, onMounted, ref } from 'vue'

import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import { LIMITS } from '@/utils/constants'

const content = defineModel({ type: String, default: '' })

const props = defineProps({
  mode: { type: String, default: 'create', validator: (v) => ['create', 'edit'].includes(v) },
  submitting: { type: Boolean, default: false },
  error: { type: String, default: '' },
  label: { type: String, default: '댓글 내용' },
  autofocus: { type: Boolean, default: false },
})

const emit = defineEmits(['submit', 'cancel'])

const root = ref(null)
const isEmpty = computed(() => !content.value.trim())

function submit() {
  if (props.submitting || isEmpty.value) return
  emit('submit')
}

function onKeydown(event) {
  if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
    event.preventDefault()
    submit()
  } else if (event.key === 'Escape' && props.mode === 'edit') {
    event.preventDefault()
    emit('cancel')
  }
}

onMounted(async () => {
  if (!props.autofocus) return
  await nextTick()
  const textarea = root.value?.querySelector('textarea')
  textarea?.focus()
  textarea?.setSelectionRange(textarea.value.length, textarea.value.length)
})
</script>

<template>
  <form ref="root" class="comment-form" :class="`comment-form--${mode}`" @submit.prevent="submit">
    <FormField
      v-model="content"
      as="textarea"
      :label="label"
      hide-label
      :rows="3"
      :maxlength="LIMITS.COMMENT_MAX"
      show-count
      :placeholder="mode === 'create' ? '책에 대한 생각을 나눠 주세요.' : ''"
      :hint="mode === 'create' ? 'Ctrl + Enter로 등록' : 'Ctrl + Enter로 저장, Esc로 취소'"
      :error="error"
      :readonly="submitting"
      @keydown="onKeydown"
    />
    <div class="comment-form__actions">
      <BaseButton v-if="mode === 'edit'" variant="ghost" size="sm" @click="emit('cancel')">
        취소
      </BaseButton>
      <BaseButton type="submit" size="sm" :loading="submitting" :disabled="isEmpty">
        {{ mode === 'edit' ? '저장' : '댓글 등록' }}
      </BaseButton>
    </div>
  </form>
</template>

<style scoped>
.comment-form {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
}

.comment-form__actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--sp-2);
}
</style>
