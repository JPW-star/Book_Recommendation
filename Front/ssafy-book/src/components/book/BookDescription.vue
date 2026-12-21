<script setup>
/**
 * BookDescription — '책 소개' 섹션. 길면 5줄로 접고 '더 보기'(aria-expanded) 버튼으로 펼친다.
 *
 * Props
 * - text: 소개 본문(줄바꿈 유지, HTML 아님)
 * - collapseAt: 이 글자 수를 넘으면 접는다(기본 220)
 */
import { computed, ref, useId, watch } from 'vue'

const props = defineProps({
  text: { type: String, default: '' },
  collapseAt: { type: Number, default: 220 },
})

const uid = useId()
const headingId = `desc-${uid}-title`
const bodyId = `desc-${uid}-body`

const content = computed(() => (props.text ?? '').trim())
const collapsible = computed(() => Array.from(content.value).length > props.collapseAt)
const expanded = ref(false)

watch(
  () => props.text,
  () => (expanded.value = false),
)
</script>

<template>
  <section class="description" :aria-labelledby="headingId">
    <h2 :id="headingId" class="description__title">책 소개</h2>
    <p
      v-if="content"
      :id="bodyId"
      class="description__body"
      :class="{ 'is-collapsed': collapsible && !expanded }"
    >
      {{ content }}
    </p>
    <p v-else class="description__empty">등록된 소개가 없어요.</p>
    <button
      v-if="collapsible"
      type="button"
      class="description__toggle"
      :aria-expanded="String(expanded)"
      :aria-controls="bodyId"
      @click="expanded = !expanded"
    >
      {{ expanded ? '접기' : '더 보기' }}
    </button>
  </section>
</template>

<style scoped>
.description {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--sp-3);
}

.description__title {
  font-size: var(--fs-20);
  color: var(--text-strong);
}

.description__body {
  color: var(--text);
  line-height: 1.8;
  white-space: pre-line;
  word-break: keep-all;
  overflow-wrap: anywhere;
}

.description__body.is-collapsed {
  display: -webkit-box;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 5;
  line-clamp: 5;
  overflow: hidden;
}

.description__empty {
  color: var(--text-muted);
}

.description__toggle {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--garden-700);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.description__toggle:hover {
  color: var(--garden-900);
}
</style>
