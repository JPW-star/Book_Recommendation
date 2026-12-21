<script setup>
/**
 * BookCover — 책 표지(2:3 비율, lazy 로딩). 이미지가 없거나 실패하면 제목이 적힌 대체 표지를 보여 준다.
 *
 * Props
 * - src: 표지 URL
 * - title (필수): alt 텍스트
 * - author: 대체 표지에 함께 표시
 * - width: CSS 너비(기본 100% — 부모가 크기를 정함)
 * - eager: 첫 화면(히어로 등)에서 lazy 로딩 끄기
 * - decorative: 옆에 제목이 이미 있으면 true(alt="")
 * - rounded: 'sm' | 'md' | 'lg'
 */
import { ref, watch } from 'vue'

const props = defineProps({
  src: { type: String, default: '' },
  title: { type: String, required: true },
  author: { type: String, default: '' },
  width: { type: String, default: '' },
  eager: { type: Boolean, default: false },
  decorative: { type: Boolean, default: false },
  rounded: { type: String, default: 'md' },
})

const failed = ref(false)
watch(
  () => props.src,
  () => (failed.value = false),
)
</script>

<template>
  <div class="cover" :class="`cover--${rounded}`" :style="width ? { width } : undefined">
    <img
      v-if="src && !failed"
      class="cover__img"
      :src="src"
      :alt="decorative ? '' : title"
      :loading="eager ? 'eager' : 'lazy'"
      :fetchpriority="eager ? 'high' : undefined"
      decoding="async"
      referrerpolicy="no-referrer"
      @error="failed = true"
    />
    <div
      v-else
      class="cover__fallback"
      :role="decorative ? undefined : 'img'"
      :aria-label="decorative ? undefined : title"
    >
      <span class="cover__fallback-title" aria-hidden="true">{{ title }}</span>
      <span v-if="author" class="cover__fallback-author" aria-hidden="true">{{ author }}</span>
    </div>
  </div>
</template>

<style scoped>
.cover {
  position: relative;
  width: 100%;
  aspect-ratio: 2 / 3;
  overflow: hidden;
  background: var(--warm-200);
  box-shadow: var(--shadow-sm);
}

.cover--sm {
  border-radius: var(--radius-sm);
}

.cover--md {
  border-radius: var(--radius-md);
}

.cover--lg {
  border-radius: var(--radius-lg);
}

.cover__img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.cover__fallback {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: var(--sp-2);
  width: 100%;
  height: 100%;
  padding: 12%;
  background:
    linear-gradient(90deg, rgba(0, 0, 0, 0.08) 0 6%, transparent 6% 100%),
    linear-gradient(160deg, var(--garden-600), var(--garden-800));
  color: var(--text-inverse);
}

.cover__fallback-title {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 4;
  line-clamp: 4;
  overflow: hidden;
  font-family: var(--font-serif);
  font-weight: 700;
  font-size: clamp(0.7rem, 9cqi, 1.1rem);
  line-height: 1.35;
}

.cover__fallback-author {
  font-size: clamp(0.6rem, 6cqi, 0.8rem);
  opacity: 0.85;
}

.cover {
  container-type: inline-size;
}
</style>
