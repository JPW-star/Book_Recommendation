<script setup>
/**
 * AiRecommendForm — 추천 조건 입력(장르·분위기 칩, 난이도 세그먼트, 추가 요청). 요청은 부모가 보낸다.
 *
 * Props
 * - options (필수): {categories:[CategoryOut], moods:[{value,label}], difficulties:[{value,label}]}
 * - loading: 요청 중(제출 버튼 잠금 — 이중 제출 방지)
 * - serverErrors: 서버 검증 에러 {category?, mood?, difficulty?, extra_request?}
 * Emits: submit(form: RecommendationForm)
 */
import { computed, nextTick, reactive, ref, watch } from 'vue'

import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import FormField from '@/components/common/FormField.vue'
import { LIMITS } from '@/utils/constants'
import ChoiceChips from './ChoiceChips.vue'
import {
  ALL_CATEGORIES,
  ALL_CATEGORIES_LABEL,
  createRecommendationForm,
  validateRecommendationForm,
} from './useRecommendation'

const props = defineProps({
  options: { type: Object, required: true },
  loading: { type: Boolean, default: false },
  serverErrors: { type: Object, default: () => ({}) },
})

const emit = defineEmits(['submit'])

const form = reactive(createRecommendationForm())
const clientErrors = ref({})
const root = ref(null)

/** 맨 앞은 '전체 분야'(category: null 로 보낸다). 기본은 여전히 아무것도 고르지 않은 상태다. */
const categoryOptions = computed(() => [
  { value: ALL_CATEGORIES, label: ALL_CATEGORIES_LABEL },
  ...(props.options.categories ?? []).map((c) => ({ value: c.id, label: c.name })),
])
const errors = computed(() => ({ ...props.serverErrors, ...clientErrors.value }))

// 값을 고치면 그 필드의 클라이언트 에러는 지운다.
watch(form, () => {
  if (!Object.keys(clientErrors.value).length) return
  const still = validateRecommendationForm(form)
  clientErrors.value = Object.fromEntries(
    Object.keys(clientErrors.value)
      .filter((key) => still[key])
      .map((key) => [key, still[key]]),
  )
})

async function submit() {
  if (props.loading) return
  clientErrors.value = validateRecommendationForm(form)
  if (Object.keys(clientErrors.value).length) {
    await nextTick()
    root.value?.querySelector('[aria-invalid="true"] input, textarea[aria-invalid="true"]')?.focus()
    return
  }
  emit('submit', { ...form })
}

function reset() {
  Object.assign(form, createRecommendationForm())
  clientErrors.value = {}
}
</script>

<template>
  <form
    ref="root"
    class="ai-form"
    novalidate
    :aria-busy="loading ? 'true' : 'false'"
    @submit.prevent="submit"
  >
    <ChoiceChips
      v-model="form.category"
      name="ai-category"
      legend="어떤 장르가 끌리나요?"
      :options="categoryOptions"
      :error="errors.category"
      :disabled="loading"
      required
    />
    <ChoiceChips
      v-model="form.mood"
      name="ai-mood"
      legend="지금 기분에 맞는 분위기는?"
      :options="options.moods"
      :collapsed-count="8"
      :error="errors.mood"
      :disabled="loading"
      required
    />
    <ChoiceChips
      v-model="form.difficulty"
      name="ai-difficulty"
      legend="얼마나 깊이 읽고 싶나요?"
      variant="segmented"
      :options="options.difficulties"
      :error="errors.difficulty"
      :disabled="loading"
      required
    />
    <FormField
      v-model="form.extraRequest"
      as="textarea"
      label="추가 요청 (선택)"
      placeholder="예: 주인공이 성장하는 이야기면 좋겠어요. 너무 길지 않은 책이면 좋아요."
      :rows="3"
      :maxlength="LIMITS.AI_EXTRA_REQUEST_MAX"
      show-count
      :error="errors.extra_request"
      :disabled="loading"
    />

    <div class="ai-form__actions">
      <BaseButton variant="ghost" :disabled="loading" @click="reset">초기화</BaseButton>
      <BaseButton type="submit" size="lg" :loading="loading">
        <template #icon><AppIcon name="sparkles" :size="20" /></template>
        {{ loading ? '추천을 고르는 중' : '추천 받기' }}
      </BaseButton>
    </div>
  </form>
</template>

<style scoped>
.ai-form {
  display: flex;
  flex-direction: column;
  gap: var(--sp-6);
}

.ai-form__actions {
  display: flex;
  justify-content: flex-end;
  gap: var(--sp-3);
}

@media (max-width: 480px) {
  .ai-form__actions > :last-child {
    flex: 1;
  }
}
</style>
