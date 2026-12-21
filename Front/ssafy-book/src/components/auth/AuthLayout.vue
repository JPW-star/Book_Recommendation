<script setup>
/**
 * AuthLayout — 로그인·회원가입 공용 카드 레이아웃(정원 배경 + 가운데 카드).
 *
 * Props: title(필수, h1), subtitle(줄바꿈 \n 허용)
 * Slots: default(폼), footer(다른 화면으로 가는 링크 등)
 */
defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
})
</script>

<template>
  <div class="auth">
    <div class="auth__backdrop" aria-hidden="true">
      <span class="auth__blob auth__blob--1" />
      <span class="auth__blob auth__blob--2" />
      <span class="auth__blob auth__blob--3" />
    </div>

    <section class="auth__card" aria-labelledby="auth-title">
      <header class="auth__header">
        <span class="auth__mark" aria-hidden="true">🌱</span>
        <h1 id="auth-title" class="auth__title">{{ title }}</h1>
        <p v-if="subtitle" class="auth__subtitle">{{ subtitle }}</p>
      </header>

      <slot />

      <footer v-if="$slots.footer" class="auth__footer">
        <slot name="footer" />
      </footer>
    </section>
  </div>
</template>

<style scoped>
.auth {
  position: relative;
  display: grid;
  place-items: center;
  min-height: calc(100vh - var(--header-h));
  min-height: calc(100dvh - var(--header-h));
  padding: var(--sp-12) var(--sp-5) var(--sp-16);
  overflow: hidden;
  background: linear-gradient(135deg, var(--warm-50) 0%, var(--warm-200) 100%);
}

.auth__backdrop {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.auth__blob {
  position: absolute;
  border-radius: 50%;
  opacity: 0.6;
  filter: blur(40px);
  animation: auth-float 14s var(--ease) infinite alternate;
}

.auth__blob--1 {
  top: -10%;
  left: -6%;
  width: 400px;
  height: 400px;
  background: var(--warm-300);
}

.auth__blob--2 {
  right: -10%;
  bottom: 4%;
  width: 320px;
  height: 320px;
  background: var(--garden-200);
  animation-delay: -5s;
}

.auth__blob--3 {
  top: 42%;
  left: 58%;
  width: 180px;
  height: 180px;
  background: var(--garden-100);
  animation-delay: -9s;
}

@keyframes auth-float {
  to {
    transform: translate3d(24px, -18px, 0) scale(1.06);
  }
}

.auth__card {
  position: relative;
  width: 100%;
  max-width: 440px;
  padding: var(--sp-12) var(--sp-10) var(--sp-10);
  background: var(--surface);
  border: 1px solid var(--warm-200);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
}

.auth__header {
  margin-bottom: var(--sp-8);
  text-align: center;
}

.auth__mark {
  display: inline-grid;
  place-items: center;
  width: 52px;
  height: 52px;
  margin-bottom: var(--sp-4);
  font-size: var(--fs-24);
  background: var(--garden-50);
  border-radius: 50%;
}

.auth__title {
  margin: 0 0 var(--sp-3);
  font-family: var(--font-serif);
  font-size: var(--fs-32);
  font-weight: 700;
  color: var(--text-strong);
}

.auth__subtitle {
  margin: 0;
  font-size: var(--fs-14);
  line-height: 1.6;
  color: var(--text-muted);
  white-space: pre-line;
}

.auth__footer {
  margin-top: var(--sp-8);
  font-size: var(--fs-14);
  text-align: center;
  color: var(--text-muted);
}

.auth__footer :deep(a) {
  margin-left: var(--sp-1);
  font-weight: 700;
  color: var(--garden-700);
}

@media (max-width: 480px) {
  .auth {
    padding: var(--sp-6) var(--sp-4) var(--sp-12);
  }

  .auth__card {
    padding: var(--sp-8) var(--sp-5);
    border-radius: var(--radius-lg);
  }

  .auth__title {
    font-size: var(--fs-24);
  }
}

@media (prefers-reduced-motion: reduce) {
  .auth__blob {
    animation: none;
  }
}
</style>
