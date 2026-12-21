<script setup>
/**
 * ThreadFeedSearch — 커뮤니티 검색창(role=search). 제출하거나 지울 때만 search 를 내보낸다
 * (입력할 때마다 URL 을 바꾸지 않는다).
 *
 * Props: modelValue — 현재 적용된 검색어(URL ?search=)
 * Emits: search(value: string) — 공백을 정리한 값, 지우면 ''
 */
import { ref, watch } from 'vue'

import AppIcon from '@/components/common/AppIcon.vue'
import BaseButton from '@/components/common/BaseButton.vue'

const props = defineProps({
  modelValue: { type: String, default: '' },
})

const emit = defineEmits(['search'])

const draft = ref(props.modelValue)
const input = ref(null)

watch(
  () => props.modelValue,
  (value) => (draft.value = value),
)

function submit() {
  emit('search', draft.value.trim())
}

function clear() {
  draft.value = ''
  emit('search', '')
  input.value?.focus()
}
</script>

<template>
  <form class="feed-search" role="search" aria-label="스레드 검색" @submit.prevent="submit">
    <label for="thread-feed-search" class="sr-only">스레드 제목·내용 검색</label>
    <span class="feed-search__icon" aria-hidden="true"><AppIcon name="search" :size="18" /></span>
    <input
      id="thread-feed-search"
      ref="input"
      v-model="draft"
      class="feed-search__input"
      type="search"
      enterkeyhint="search"
      placeholder="제목이나 내용으로 검색"
      maxlength="100"
      @keydown.esc="draft && clear()"
    />
    <button
      v-if="draft || modelValue"
      type="button"
      class="feed-search__clear"
      aria-label="검색어 지우기"
      @click="clear"
    >
      <AppIcon name="close" :size="16" />
    </button>
    <BaseButton type="submit" size="sm" class="feed-search__submit">검색</BaseButton>
  </form>
</template>

<style scoped>
.feed-search {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--sp-2);
  width: 100%;
  max-width: 420px;
  padding: var(--sp-1) var(--sp-1) var(--sp-1) var(--sp-3);
  background: var(--surface);
  border: 1.5px solid var(--border-strong);
  border-radius: var(--radius-md);
  transition: box-shadow var(--dur-fast) var(--ease);
}

.feed-search:focus-within {
  box-shadow: var(--focus-ring);
}

.feed-search__icon {
  display: inline-flex;
  color: var(--text-muted);
}

.feed-search__input {
  flex: 1;
  min-width: 0;
  height: 36px;
  font: inherit;
  font-size: var(--fs-14);
  color: var(--text-strong);
  background: transparent;
  border: 0;
}

.feed-search__input:focus,
.feed-search__input:focus-visible {
  outline: none;
  box-shadow: none;
}

.feed-search__input::-webkit-search-cancel-button {
  display: none;
}

.feed-search__clear {
  display: inline-grid;
  place-items: center;
  width: 28px;
  height: 28px;
  padding: 0;
  color: var(--text-muted);
  background: none;
  border: 0;
  border-radius: var(--radius-pill);
  cursor: pointer;
}

.feed-search__clear:hover {
  color: var(--text-strong);
  background: var(--warm-100);
}

@media (max-width: 768px) {
  .feed-search {
    max-width: none;
  }
}
</style>
