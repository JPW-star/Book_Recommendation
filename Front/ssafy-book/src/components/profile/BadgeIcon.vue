<script setup>
/**
 * BadgeIcon — 배지 그림(원형). THREAD_5 · ATTENDANCE_10 은 PNG, 나머지는 이모지.
 *
 * Props
 * - badge (필수): BadgeOut 또는 badge code 문자열 (resolveBadge 로 보충)
 * - size: 'sm'(40) | 'md'(64) | 'lg'(96) | 'xl'(128)
 * - locked: 아직 얻지 못한 배지(흑백 + 자물쇠 표시)
 * - decorative: 기본 true(옆에 이름이 보이는 경우). false 면 role=img + aria-label
 */
import { computed } from 'vue'

import { resolveBadge } from './badges'

const props = defineProps({
  badge: { type: [Object, String], required: true },
  size: { type: String, default: 'md', validator: (v) => ['sm', 'md', 'lg', 'xl'].includes(v) },
  locked: { type: Boolean, default: false },
  decorative: { type: Boolean, default: true },
})

const info = computed(() => resolveBadge(props.badge))
const label = computed(() => `${info.value.name}${props.locked ? ' (미획득)' : ''}`)
</script>

<template>
  <span
    class="badge-icon"
    :class="[`badge-icon--${size}`, { 'is-locked': locked, 'has-image': info.image }]"
    :role="decorative ? undefined : 'img'"
    :aria-label="decorative ? undefined : label"
    :aria-hidden="decorative ? 'true' : undefined"
  >
    <img v-if="info.image" class="badge-icon__img" :src="info.image" alt="" decoding="async" />
    <span v-else class="badge-icon__emoji">{{ info.icon }}</span>
    <span v-if="locked" class="badge-icon__lock">🔒</span>
  </span>
</template>

<style scoped>
.badge-icon {
  --badge-size: 64px;

  position: relative;
  display: inline-grid;
  place-items: center;
  flex-shrink: 0;
  width: var(--badge-size);
  height: var(--badge-size);
  border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, var(--surface), var(--gold-soft));
  box-shadow:
    inset 0 0 0 2px var(--gold),
    var(--shadow-xs);
}

.badge-icon.has-image {
  background: var(--warm-100);
  box-shadow:
    inset 0 0 0 2px var(--warm-300),
    var(--shadow-xs);
}

.badge-icon__img {
  width: 82%;
  height: 82%;
  object-fit: contain;
}

.badge-icon__emoji {
  font-size: calc(var(--badge-size) * 0.48);
  line-height: 1;
}

.badge-icon.is-locked {
  background: var(--warm-100);
  box-shadow: inset 0 0 0 2px var(--warm-300);
}

.badge-icon.is-locked .badge-icon__img,
.badge-icon.is-locked .badge-icon__emoji {
  filter: grayscale(1);
  opacity: 0.4;
}

.badge-icon__lock {
  position: absolute;
  right: -2px;
  bottom: -2px;
  display: grid;
  place-items: center;
  width: calc(var(--badge-size) * 0.38);
  height: calc(var(--badge-size) * 0.38);
  min-width: 18px;
  min-height: 18px;
  font-size: calc(var(--badge-size) * 0.2);
  background: var(--surface);
  border: 1px solid var(--warm-300);
  border-radius: 50%;
}

.badge-icon--sm {
  --badge-size: 40px;
}

.badge-icon--md {
  --badge-size: 64px;
}

.badge-icon--lg {
  --badge-size: 96px;
}

.badge-icon--xl {
  --badge-size: 128px;
}
</style>
