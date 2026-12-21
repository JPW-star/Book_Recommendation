<script setup>
/**
 * AiFeedbackButtons — 추천 한 권에 대한 👍/👎 (POST /recommendations/{id}/feedback/).
 * 누르면 바로 눌린 상태로 바뀌고(낙관적), 실패하면 이전 상태로 되돌린다. 같은 버튼을 다시 누르면 아무 일도 없다.
 *
 * Props: logId(추천 로그 id), bookId, bookTitle(접근 가능한 이름용)
 */
import { ref } from 'vue'

import { sendRecommendationFeedback } from '@/api/recommendations'
import AppIcon from '@/components/common/AppIcon.vue'
import { useToast } from '@/composables/useToast'

const props = defineProps({
  logId: { type: Number, required: true },
  bookId: { type: Number, required: true },
  bookTitle: { type: String, default: '' },
})

const toast = useToast()

/** @type {import('vue').Ref<1|-1|null>} */
const vote = ref(null)
const pending = ref(false)

async function send(value) {
  if (pending.value || vote.value === value) return
  const previous = vote.value
  vote.value = value
  pending.value = true
  try {
    await sendRecommendationFeedback(props.logId, { book_id: props.bookId, value })
  } catch (error) {
    vote.value = previous
    toast.error(error)
  } finally {
    pending.value = false
  }
}
</script>

<template>
  <div class="feedback" role="group" :aria-label="`'${bookTitle}' 추천이 어땠나요?`">
    <span class="feedback__label" aria-hidden="true">추천이 어땠나요?</span>
    <button
      type="button"
      class="feedback__button feedback__button--up"
      :class="{ 'is-on': vote === 1 }"
      :aria-pressed="String(vote === 1)"
      :aria-disabled="pending ? 'true' : undefined"
      aria-label="마음에 들어요"
      @click="send(1)"
    >
      <AppIcon name="thumbs-up" :size="18" />
    </button>
    <button
      type="button"
      class="feedback__button feedback__button--down"
      :class="{ 'is-on': vote === -1 }"
      :aria-pressed="String(vote === -1)"
      :aria-disabled="pending ? 'true' : undefined"
      aria-label="별로예요"
      @click="send(-1)"
    >
      <AppIcon name="thumbs-down" :size="18" />
    </button>
    <span class="feedback__thanks" role="status">
      {{ vote !== null ? '의견 고마워요!' : '' }}
    </span>
  </div>
</template>

<style scoped>
.feedback {
  display: flex;
  align-items: center;
  gap: var(--sp-2);
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.feedback__label {
  margin-right: var(--sp-1);
}

.feedback__button {
  display: inline-grid;
  place-items: center;
  width: 36px;
  height: 36px;
  color: var(--text-muted);
  background: var(--surface);
  border: 1.5px solid var(--border);
  border-radius: var(--radius-pill);
  transition:
    color var(--dur-fast) var(--ease),
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease);
}

.feedback__button:hover {
  color: var(--text-strong);
  border-color: var(--border-strong);
}

.feedback__button--up.is-on {
  color: var(--text-inverse);
  background: var(--garden-600);
  border-color: var(--garden-600);
}

.feedback__button--down.is-on {
  color: var(--text-inverse);
  background: var(--rank-r1);
  border-color: var(--rank-r1);
}

.feedback__button[aria-disabled='true'] {
  cursor: progress;
}

.feedback__thanks {
  font-size: var(--fs-12);
  color: var(--garden-600);
}
</style>
