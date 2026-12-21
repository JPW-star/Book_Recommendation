<script setup>
/**
 * UserAvatar — 사용자 이름에서 결정적으로 정한 배경색 + 첫 글자. 선택적으로 랭크 색 테두리.
 *
 * Props
 * - username (필수)
 * - size: 'xs'(24) | 'sm'(32) | 'md'(40) | 'lg'(64) | 'xl'(96)
 * - rank: 'R1'~'R5' — showRank 와 함께 테두리 색으로 표시
 * - showRank: 랭크 테두리 표시
 * - to: true 면 /users/:username 으로 링크(또는 RouteLocationRaw)
 * - decorative: 기본 true(옆에 이름이 보이는 경우). false 면 role=img + aria-label=username
 */
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

import { getRank } from '@/utils/constants'

const props = defineProps({
  username: { type: String, required: true },
  size: {
    type: String,
    default: 'md',
    validator: (v) => ['xs', 'sm', 'md', 'lg', 'xl'].includes(v),
  },
  rank: { type: String, default: '' },
  showRank: { type: Boolean, default: false },
  to: { type: [Boolean, String, Object], default: false },
  decorative: { type: Boolean, default: true },
})

const PALETTE_SIZE = 8

/** 문자열 → 0..PALETTE_SIZE-1 (FNV-1a) */
function hash(text) {
  let h = 2166136261
  for (const ch of text) {
    h ^= ch.codePointAt(0)
    h = Math.imul(h, 16777619)
  }
  return Math.abs(h) % PALETTE_SIZE
}

const initial = computed(() => Array.from(props.username.trim())[0]?.toUpperCase() ?? '?')
const background = computed(() => `var(--avatar-${hash(props.username) + 1})`)
const ringColor = computed(() => (props.showRank && props.rank ? getRank(props.rank).color : null))
const rankLabel = computed(() => (props.rank ? getRank(props.rank).label : ''))

const link = computed(() => {
  if (!props.to) return null
  if (props.to === true) return { name: 'profile', params: { username: props.username } }
  return props.to
})
</script>

<template>
  <component
    :is="link ? RouterLink : 'span'"
    :to="link || undefined"
    class="avatar"
    :class="[`avatar--${size}`, { 'avatar--ring': ringColor, 'avatar--link': link }]"
    :style="{ '--avatar-bg': background, '--avatar-ring': ringColor || 'transparent' }"
    :role="!link && !decorative ? 'img' : undefined"
    :aria-label="
      link || !decorative ? `${username}${rankLabel ? ` (${rankLabel})` : ''}` : undefined
    "
    :aria-hidden="!link && decorative ? 'true' : undefined"
    :title="showRank && rankLabel ? `${username} · ${rankLabel}` : undefined"
  >
    <span class="avatar__initial">{{ initial }}</span>
  </component>
</template>

<style scoped>
.avatar {
  --avatar-size: 40px;

  position: relative;
  display: inline-grid;
  place-items: center;
  flex-shrink: 0;
  width: var(--avatar-size);
  height: var(--avatar-size);
  border-radius: 50%;
  background: var(--avatar-bg);
  color: var(--text-inverse);
  font-weight: 700;
  font-size: calc(var(--avatar-size) * 0.42);
  line-height: 1;
  text-decoration: none;
  user-select: none;
}

.avatar--ring {
  box-shadow:
    0 0 0 2px var(--surface),
    0 0 0 4px var(--avatar-ring);
}

.avatar--link:hover {
  color: var(--text-inverse);
  filter: brightness(1.08);
}

.avatar--link:focus-visible {
  box-shadow: var(--focus-ring);
}

.avatar--xs {
  --avatar-size: 24px;
}

.avatar--sm {
  --avatar-size: 32px;
}

.avatar--md {
  --avatar-size: 40px;
}

.avatar--lg {
  --avatar-size: 64px;
}

.avatar--xl {
  --avatar-size: 96px;
}

.avatar--xs.avatar--ring {
  box-shadow:
    0 0 0 1px var(--surface),
    0 0 0 2px var(--avatar-ring);
}
</style>
