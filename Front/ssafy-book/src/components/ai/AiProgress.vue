<script setup>
/**
 * AiProgress — AI 추천을 기다리는 동안 보여 주는 단계별 진행 안내(최대 수십 초). 취소 버튼을 둔다.
 * 단계는 시간 경과로 넘어가는 안내 문구일 뿐 서버 진행률과는 무관하다.
 *
 * Emits: cancel
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'
import Spinner from '@/components/common/Spinner.vue'

const emit = defineEmits(['cancel'])

const STEPS = [
  { at: 0, text: '고른 취향을 정리하고 있어요' },
  { at: 3, text: '어울리는 책을 서가에서 찾고 있어요' },
  { at: 8, text: 'AI가 후보 중에서 세 권을 고르고 있어요' },
  { at: 16, text: '추천 이유를 다듬고 있어요' },
  { at: 28, text: '거의 다 됐어요. 조금만 더 기다려 주세요' },
]

const elapsed = ref(0)
let timer = null

onMounted(() => {
  timer = setInterval(() => (elapsed.value += 1), 1000)
})
onBeforeUnmount(() => clearInterval(timer))

const currentIndex = computed(() => {
  let index = 0
  STEPS.forEach((step, i) => {
    if (elapsed.value >= step.at) index = i
  })
  return index
})
/** 목록에 보이는 단계(마지막 '거의 다 됐어요' 는 안내 문구로만 쓴다) */
const VISIBLE_STEPS = STEPS.slice(0, 4)
const activeStep = computed(() => Math.min(currentIndex.value, VISIBLE_STEPS.length - 1))
const stepState = (index) =>
  index < activeStep.value ? 'done' : index === activeStep.value ? 'current' : 'waiting'
const STATE_LABEL = { done: '(완료)', current: '(진행 중)', waiting: '(대기)' }
</script>

<template>
  <div class="ai-progress">
    <div class="ai-progress__visual" aria-hidden="true">
      <span class="ai-progress__leaf"><AppIcon name="sparkles" :size="32" /></span>
    </div>
    <p class="ai-progress__current" role="status" aria-live="polite">
      {{ STEPS[currentIndex].text }}
    </p>
    <ol class="ai-progress__steps">
      <li
        v-for="(step, index) in VISIBLE_STEPS"
        :key="step.at"
        class="ai-progress__step"
        :class="`is-${stepState(index)}`"
      >
        <span class="ai-progress__marker" aria-hidden="true">
          <AppIcon v-if="stepState(index) === 'done'" name="check" :size="14" :stroke-width="3" />
          <Spinner v-else-if="stepState(index) === 'current'" size="sm" decorative />
        </span>
        <span>
          {{ step.text }}
          <span class="sr-only">{{ STATE_LABEL[stepState(index)] }}</span>
        </span>
      </li>
    </ol>
    <p class="ai-progress__hint">
      AI가 책을 고르는 데 30초 정도 걸릴 수 있어요 · {{ elapsed }}초 경과
    </p>
    <BaseButton variant="secondary" size="sm" @click="emit('cancel')">요청 취소</BaseButton>
  </div>
</template>

<style scoped>
.ai-progress {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--sp-4);
  padding: var(--sp-8) var(--sp-6);
  text-align: center;
}

.ai-progress__visual {
  display: grid;
  place-items: center;
  width: 80px;
  height: 80px;
  color: var(--garden-600);
  background: radial-gradient(circle, var(--garden-100), var(--garden-50) 70%);
  border-radius: 50%;
}

.ai-progress__leaf {
  display: inline-flex;
  animation: ai-breathe 1.8s var(--ease) infinite;
}

.ai-progress__current {
  font-family: var(--font-serif);
  font-size: var(--fs-20);
  font-weight: 700;
  color: var(--text-strong);
}

.ai-progress__steps {
  display: flex;
  flex-direction: column;
  gap: var(--sp-2);
  padding: 0;
  list-style: none;
  text-align: left;
}

.ai-progress__step {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.ai-progress__step.is-done {
  color: var(--text);
}

.ai-progress__step.is-current {
  font-weight: 700;
  color: var(--text-strong);
}

.ai-progress__marker {
  display: grid;
  place-items: center;
  width: 24px;
  height: 24px;
  flex-shrink: 0;
  color: var(--text-inverse);
  background: var(--warm-200);
  border-radius: 50%;
}

.ai-progress__step.is-done .ai-progress__marker {
  background: var(--garden-500);
}

.ai-progress__step.is-current .ai-progress__marker {
  color: var(--garden-600);
  background: var(--garden-50);
}

.ai-progress__hint {
  font-size: var(--fs-12);
  color: var(--text-muted);
}

@keyframes ai-breathe {
  50% {
    transform: scale(1.15) rotate(8deg);
  }
}
</style>
