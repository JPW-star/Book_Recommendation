<script setup>
/**
 * BrowseSearchForm — 도서 목록 검색 입력(제목·저자·출판사). URL 반영(debounce)은 부모가 한다.
 *
 * v-model: 입력 중인 검색어
 * Emits: submit(Enter/검색 버튼), clear(× 버튼 또는 Esc)
 */
import { ref, useId } from 'vue'

import AppIcon from '@/components/common/AppIcon.vue'
import { MAX_SEARCH_LENGTH } from './browseQuery'

const model = defineModel({ type: String, default: '' })

const emit = defineEmits(['submit', 'clear'])

const inputId = `browse-search-${useId()}`
const input = ref(null)

function clear() {
  emit('clear')
  input.value?.focus()
}

function onEscape(event) {
  if (!model.value) return
  event.preventDefault()
  clear()
}
</script>

<template>
  <form
    class="browse-search"
    role="search"
    aria-label="도서 목록 검색"
    @submit.prevent="emit('submit')"
  >
    <label :for="inputId" class="sr-only">책 제목, 저자, 출판사로 검색</label>
    <AppIcon name="search" :size="18" class="browse-search__icon" />
    <input
      :id="inputId"
      ref="input"
      v-model="model"
      class="browse-search__input"
      type="search"
      placeholder="책 제목, 저자, 출판사"
      autocomplete="off"
      enterkeyhint="search"
      :maxlength="MAX_SEARCH_LENGTH"
      @keydown.esc="onEscape"
    />
    <button
      v-if="model"
      type="button"
      class="browse-search__clear"
      aria-label="검색어 지우기"
      @click="clear"
    >
      <AppIcon name="close" :size="16" />
    </button>
    <button type="submit" class="browse-search__submit">검색</button>
  </form>
</template>

<style scoped>
.browse-search {
  position: relative;
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 0;
  height: 48px;
  padding: 0 var(--sp-1) 0 var(--sp-4);
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  transition: box-shadow var(--dur-fast) var(--ease);
}

.browse-search:focus-within {
  box-shadow: var(--focus-ring);
}

.browse-search__icon {
  flex-shrink: 0;
  color: var(--text-muted);
}

.browse-search__input {
  flex: 1;
  min-width: 0;
  height: 100%;
  padding: 0 var(--sp-3);
  background: transparent;
  border: 0;
}

.browse-search__input:focus-visible {
  box-shadow: none;
}

/* 브라우저 기본 지우기 버튼 대신 직접 만든 버튼을 쓴다 */
.browse-search__input::-webkit-search-cancel-button {
  appearance: none;
}

.browse-search__clear {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  color: var(--text-muted);
  border-radius: var(--radius-pill);
}

.browse-search__clear:hover {
  background: var(--warm-100);
  color: var(--text-strong);
}

.browse-search__submit {
  flex-shrink: 0;
  height: 38px;
  margin-left: var(--sp-1);
  padding: 0 var(--sp-4);
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-inverse);
  background: var(--garden-600);
  border-radius: var(--radius-pill);
  transition: background-color var(--dur-fast) var(--ease);
}

.browse-search__submit:hover {
  background: var(--garden-700);
}
</style>
