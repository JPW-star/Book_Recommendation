<script setup>
/** AiIntro — 아직 추천을 받기 전 결과 영역에 보여 주는 안내(3단계 설명). */
const STEPS = [
  { icon: '📚', title: '장르를 고르고', text: '지금 끌리는 분야를 하나 골라요.' },
  { icon: '🌤️', title: '기분을 알려 주면', text: '분위기와 읽고 싶은 깊이를 정해요.' },
  { icon: '🌱', title: 'AI가 세 권을 골라요', text: '서가에서 어울리는 책과 이유를 찾아 드려요.' },
]
</script>

<template>
  <div class="ai-intro">
    <p class="ai-intro__title">어떤 책을 읽을지 고민될 때</p>
    <ol class="ai-intro__steps" role="list">
      <li v-for="step in STEPS" :key="step.title" class="ai-intro__step">
        <span class="ai-intro__icon" aria-hidden="true">{{ step.icon }}</span>
        <span>
          <strong class="ai-intro__step-title">{{ step.title }}</strong>
          <span class="ai-intro__step-text">{{ step.text }}</span>
        </span>
      </li>
    </ol>
    <p class="ai-intro__note">추천은 한 시간에 20번까지 받을 수 있어요.</p>
  </div>
</template>

<style scoped>
.ai-intro {
  display: flex;
  flex-direction: column;
  gap: var(--sp-5);
  padding: var(--sp-6) var(--sp-2);
}

.ai-intro__title {
  font-family: var(--font-serif);
  font-size: var(--fs-24);
  font-weight: 700;
  color: var(--text-strong);
}

.ai-intro__steps {
  display: flex;
  flex-direction: column;
  gap: var(--sp-4);
  padding: 0;
  list-style: none;
}

.ai-intro__step {
  display: flex;
  align-items: flex-start;
  gap: var(--sp-4);
}

.ai-intro__icon {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  flex-shrink: 0;
  font-size: var(--fs-24);
  background: var(--surface);
  border: 1px solid var(--garden-100);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-xs);
}

.ai-intro__step-title {
  display: block;
  color: var(--text-strong);
}

.ai-intro__step-text {
  font-size: var(--fs-14);
  color: var(--text-muted);
}

.ai-intro__note {
  font-size: var(--fs-12);
  color: var(--text-muted);
}
</style>
