<script setup>
/**
 * ReportModal — 스레드·댓글 신고 대화상자 (POST /reports/).
 *
 * v-model: boolean (열림)
 * Props
 * - targetType (필수): 'thread' | 'comment'
 * - targetId (필수): 대상 id
 * - excerpt: 신고 대상 미리보기 문구(선택)
 * Emits: reported({targetType, targetId}) — 접수됐거나 이미 신고된 상태(409)일 때
 *
 * 409 → "이미 신고한 글입니다" 안내 토스트 후 닫는다. 400 → 필드 에러 또는 서버 메시지(자기 글 신고 등).
 */
import { reactive, ref, useId, watch } from 'vue'

import { getFieldErrors } from '@/api/http'
import { createReport } from '@/api/moderation'
import BaseButton from '@/components/common/BaseButton.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import FormField from '@/components/common/FormField.vue'
import { useToast } from '@/composables/useToast'
import { LIMITS, REPORT_REASONS } from '@/utils/constants'
import { buildReportPayload, targetNoun, validateReport } from './reportForm'

const open = defineModel({ type: Boolean, default: false })

const props = defineProps({
  targetType: {
    type: String,
    required: true,
    validator: (v) => ['thread', 'comment'].includes(v),
  },
  targetId: { type: Number, required: true },
  excerpt: { type: String, default: '' },
})

const emit = defineEmits(['reported'])

const toast = useToast()
const uid = useId()
const formId = `${uid}-report-form`
const reasonErrorId = `${uid}-reason-error`

const form = reactive({ reason: null, detail: '' })
const errors = ref({})
const submitting = ref(false)

function resetForm() {
  form.reason = null
  form.detail = ''
  errors.value = {}
}

watch(open, (value) => value && resetForm())

async function submit() {
  if (submitting.value) return
  errors.value = validateReport(form)
  if (Object.keys(errors.value).length) return

  const target = { targetType: props.targetType, targetId: props.targetId }
  submitting.value = true
  try {
    await createReport(buildReportPayload(target, form))
    toast.success('신고가 접수되었어요. 검토 후 조치할게요.')
    emit('reported', target)
    open.value = false
  } catch (error) {
    if (error.status === 409) {
      toast.info(`이미 신고한 ${targetNoun(props.targetType)}입니다.`)
      emit('reported', target)
      open.value = false
      return
    }
    const fieldErrors = getFieldErrors(error)
    if (fieldErrors.reason || fieldErrors.detail) errors.value = fieldErrors
    else toast.error(error)
  } finally {
    submitting.value = false
  }
}
</script>

<template>
  <BaseModal
    v-model="open"
    :title="targetType === 'comment' ? '댓글 신고' : '스레드 신고'"
    description="운영 정책에 어긋나는 내용을 알려 주세요. 신고한 사람은 공개되지 않아요."
    size="sm"
    :close-on-backdrop="!submitting"
  >
    <form :id="formId" class="report-form" novalidate @submit.prevent="submit">
      <blockquote v-if="excerpt" class="report-form__excerpt">{{ excerpt }}</blockquote>

      <fieldset
        class="report-form__reasons"
        :aria-describedby="errors.reason ? reasonErrorId : undefined"
        :aria-invalid="errors.reason ? 'true' : undefined"
      >
        <legend class="report-form__legend">
          신고 사유 <span class="report-form__required" aria-hidden="true">*</span>
        </legend>
        <label
          v-for="reason in REPORT_REASONS"
          :key="reason.value"
          class="report-form__reason"
          :class="{ 'is-selected': form.reason === reason.value }"
        >
          <input
            v-model="form.reason"
            type="radio"
            name="report-reason"
            :value="reason.value"
            required
            :disabled="submitting"
          />
          <span>{{ reason.label }}</span>
        </label>
        <p v-if="errors.reason" :id="reasonErrorId" class="report-form__error" role="alert">
          {{ errors.reason }}
        </p>
      </fieldset>

      <FormField
        v-model="form.detail"
        as="textarea"
        label="자세한 내용 (선택)"
        placeholder="어떤 부분이 문제인지 적어 주시면 검토에 도움이 돼요."
        :rows="4"
        :maxlength="LIMITS.REPORT_DETAIL_MAX"
        show-count
        :error="errors.detail"
        :disabled="submitting"
      />
    </form>

    <template #footer="{ close }">
      <BaseButton variant="secondary" :disabled="submitting" @click="close">취소</BaseButton>
      <BaseButton type="submit" :form="formId" variant="danger" :loading="submitting">
        신고하기
      </BaseButton>
    </template>
  </BaseModal>
</template>

<style scoped>
.report-form {
  display: flex;
  flex-direction: column;
  gap: var(--sp-5);
}

.report-form__excerpt {
  margin: 0;
  padding: var(--sp-3) var(--sp-4);
  font-size: var(--fs-14);
  color: var(--text);
  background: var(--warm-100);
  border-left: 3px solid var(--warm-400);
  border-radius: var(--radius-sm);
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  overflow: hidden;
  white-space: pre-line;
}

.report-form__reasons {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.report-form__legend {
  margin-bottom: var(--sp-2);
  padding: 0;
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-strong);
}

.report-form__required {
  color: var(--danger-strong);
}

.report-form__reason {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  min-height: 44px;
  padding: 0 var(--sp-4);
  font-size: var(--fs-14);
  color: var(--text-strong);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition:
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease);
}

.report-form__reason:hover {
  border-color: var(--border-strong);
}

.report-form__reason.is-selected {
  background: var(--danger-soft);
  border-color: var(--danger);
}

.report-form__reason:has(input:focus-visible) {
  box-shadow: var(--focus-ring);
}

.report-form__reason input {
  width: 18px;
  height: 18px;
  margin: 0;
  accent-color: var(--danger-strong);
}

.report-form__reason input:focus-visible {
  box-shadow: none;
}

.report-form__error {
  font-size: var(--fs-14);
  color: var(--danger-strong);
}
</style>
