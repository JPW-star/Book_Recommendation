<script setup>
/**
 * HeaderSearch — 도서 검색 combobox(WAI-ARIA 1.2 list autocomplete).
 * 입력 250ms 후 /books/autocomplete/ 로 최대 8개 제안. ↑↓ 이동, Enter 로 선택(선택 없으면 /books?q= 검색), Esc 로 닫기.
 *
 * Props: placeholder, autofocus
 * Emits: navigate — 검색/도서 이동 직후(모바일 드로어 닫기용)
 */
import { computed, onBeforeUnmount, ref, useId, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { autocompleteBooks } from '@/api/books'
import { useClickOutside } from '@/composables/useClickOutside'
import AppIcon from '@/components/common/AppIcon.vue'
import BookCover from '@/components/common/BookCover.vue'

const props = defineProps({
  placeholder: { type: String, default: '책 제목, 저자, 출판사 검색' },
  autofocus: { type: Boolean, default: false },
})

const emit = defineEmits(['navigate'])

const router = useRouter()
const route = useRoute()

const uid = useId()
const inputId = `search-${uid}`
const listboxId = `search-${uid}-listbox`

const root = ref(null)
const input = ref(null)
const query = ref('')
const suggestions = ref([])
const open = ref(false)
const activeIndex = ref(-1)
const loading = ref(false)

let timer = null
let controller = null

const expanded = computed(() => open.value && suggestions.value.length > 0)
const activeId = computed(() =>
  expanded.value && activeIndex.value >= 0 ? `${listboxId}-opt-${activeIndex.value}` : undefined,
)
const statusText = computed(() => {
  if (!open.value || query.value.trim().length < 2 || loading.value) return ''
  return suggestions.value.length
    ? `추천 도서 ${suggestions.value.length}개. 위아래 방향키로 이동하세요.`
    : '추천 도서가 없습니다.'
})

function cancelPending() {
  clearTimeout(timer)
  controller?.abort()
  controller = null
}

async function fetchSuggestions(q) {
  cancelPending()
  const current = new AbortController()
  controller = current
  loading.value = true
  try {
    const data = await autocompleteBooks(q, { signal: current.signal })
    if (controller !== current) return
    suggestions.value = Array.isArray(data) ? data.slice(0, 8) : []
    activeIndex.value = -1
  } catch {
    if (controller === current) suggestions.value = []
  } finally {
    if (controller === current) {
      loading.value = false
      controller = null
    }
  }
}

function onInput(event) {
  query.value = event.target.value
  open.value = true
  const q = query.value.trim()
  cancelPending()
  if (q.length < 2) {
    suggestions.value = []
    loading.value = false
    return
  }
  timer = setTimeout(() => fetchSuggestions(q), 250)
}

function close() {
  open.value = false
  activeIndex.value = -1
}

function goToBook(book) {
  cancelPending()
  close()
  query.value = ''
  suggestions.value = []
  input.value?.blur()
  router.push({ name: 'bookDetail', params: { id: book.id } })
  emit('navigate')
}

function submit() {
  if (activeIndex.value >= 0 && suggestions.value[activeIndex.value]) {
    goToBook(suggestions.value[activeIndex.value])
    return
  }
  const q = query.value.trim()
  if (!q) {
    input.value?.focus()
    return
  }
  cancelPending()
  close()
  input.value?.blur()
  router.push({ name: 'books', query: { q } })
  emit('navigate')
}

function onKeydown(event) {
  const count = suggestions.value.length
  switch (event.key) {
    case 'ArrowDown':
      if (!count) return
      event.preventDefault()
      open.value = true
      activeIndex.value = (activeIndex.value + 1) % count
      break
    case 'ArrowUp':
      if (!count) return
      event.preventDefault()
      open.value = true
      activeIndex.value = activeIndex.value <= 0 ? count - 1 : activeIndex.value - 1
      break
    case 'Escape':
      if (expanded.value) {
        event.preventDefault()
        event.stopPropagation()
        close()
      } else if (query.value) {
        event.preventDefault()
        query.value = ''
        suggestions.value = []
      }
      break
    default:
      break
  }
}

useClickOutside(root, close, { enabled: open })

// /books?q= 페이지에서는 입력창에 현재 검색어를 보여 준다.
watch(
  () => (route.name === 'books' ? String(route.query.q ?? '') : null),
  (q) => {
    if (q !== null) query.value = q
    else if (document.activeElement !== input.value) query.value = ''
  },
  { immediate: true },
)

onBeforeUnmount(cancelPending)

defineExpose({ focus: () => input.value?.focus() })
</script>

<template>
  <div ref="root" class="search">
    <form class="search__form" role="search" aria-label="도서 검색" @submit.prevent="submit">
      <label :for="inputId" class="sr-only">도서 검색</label>
      <AppIcon name="search" class="search__icon" :size="18" />
      <input
        :id="inputId"
        ref="input"
        class="search__input"
        type="search"
        :value="query"
        :placeholder="props.placeholder"
        :autofocus="autofocus"
        autocomplete="off"
        enterkeyhint="search"
        role="combobox"
        aria-autocomplete="list"
        :aria-expanded="String(expanded)"
        :aria-controls="listboxId"
        :aria-activedescendant="activeId"
        @input="onInput"
        @keydown="onKeydown"
        @focus="open = true"
      />
      <button type="submit" class="search__submit" aria-label="검색">
        <AppIcon name="arrow-right" :size="16" />
      </button>
    </form>

    <ul
      v-show="expanded"
      :id="listboxId"
      class="search__listbox list-reset"
      role="listbox"
      aria-label="추천 도서"
    >
      <li
        v-for="(book, index) in suggestions"
        :id="`${listboxId}-opt-${index}`"
        :key="book.id"
        class="search__option"
        :class="{ 'is-active': index === activeIndex }"
        role="option"
        :aria-selected="String(index === activeIndex)"
        @mousedown.prevent
        @click="goToBook(book)"
        @mouseenter="activeIndex = index"
      >
        <BookCover :src="book.cover" :title="book.title" width="32px" rounded="sm" decorative />
        <span class="search__option-text">
          <span class="search__option-title">{{ book.title }}</span>
          <span class="search__option-author">{{ book.author }}</span>
        </span>
      </li>
    </ul>
    <p class="sr-only" role="status" aria-live="polite">{{ statusText }}</p>
  </div>
</template>

<style scoped>
.search {
  position: relative;
  width: 100%;
}

.search__form {
  position: relative;
  display: flex;
  align-items: center;
}

.search__icon {
  position: absolute;
  left: var(--sp-4);
  color: var(--garden-600);
  pointer-events: none;
}

.search__input {
  width: 100%;
  height: 44px;
  padding: 0 52px 0 44px;
  font-size: var(--fs-14);
  color: var(--text-strong);
  background: var(--warm-100);
  border: 1.5px solid transparent;
  border-radius: var(--radius-md);
  transition:
    background-color var(--dur-fast) var(--ease),
    border-color var(--dur-fast) var(--ease),
    box-shadow var(--dur-fast) var(--ease);
}

.search__input::-webkit-search-cancel-button {
  display: none;
}

.search__input:hover {
  background: var(--surface);
  border-color: var(--garden-200);
}

.search__input:focus,
.search__input:focus-visible {
  background: var(--surface);
  border-color: var(--garden-500);
  box-shadow: var(--focus-ring);
}

.search__submit {
  position: absolute;
  right: 4px;
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  color: var(--text-inverse);
  background: var(--garden-600);
  border-radius: var(--radius-sm);
  transition: background-color var(--dur-fast) var(--ease);
}

.search__submit:hover {
  background: var(--garden-800);
}

.search__listbox {
  position: absolute;
  top: calc(100% + var(--sp-2));
  left: 0;
  right: 0;
  z-index: var(--z-dropdown);
  max-height: min(420px, 60vh);
  padding: var(--sp-2);
  overflow-y: auto;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.search__option {
  display: flex;
  align-items: center;
  gap: var(--sp-3);
  padding: var(--sp-2);
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.search__option.is-active {
  background: var(--garden-50);
  box-shadow: inset 3px 0 0 var(--garden-600);
}

.search__option-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.search__option-title {
  font-size: var(--fs-14);
  font-weight: 600;
  color: var(--text-strong);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.search__option-author {
  font-size: var(--fs-12);
  color: var(--text-muted);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
</style>
