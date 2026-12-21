<script setup>
/**
 * CategorySection — '카테고리 둘러보기'. books 스토어의 카테고리 캐시(GET /books/categories/)를 쓰고,
 * 각 카테고리는 /books?category=<id> 링크다.
 */
import { ref, shallowRef } from 'vue'
import { RouterLink } from 'vue-router'

import { normalizeError } from '@/api/http'
import { useBookStore } from '@/stores/books'
import { formatNumber } from '@/utils/format'
import BaseButton from '@/components/common/BaseButton.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import Skeleton from '@/components/common/Skeleton.vue'
import HomeSection from './HomeSection.vue'
import { categoryIcon } from './categoryIcon'

const bookStore = useBookStore()
const loading = ref(false)
const error = shallowRef(null)

async function load() {
  loading.value = true
  error.value = null
  try {
    await bookStore.fetchCategories()
  } catch (e) {
    error.value = normalizeError(e)
  } finally {
    loading.value = false
  }
}
load()
</script>

<template>
  <HomeSection
    eyebrow="Categories"
    title="카테고리 둘러보기"
    description="관심 분야의 책을 만나 보세요."
    :more-to="{ name: 'books' }"
    more-label="모든 도서"
  >
    <EmptyState
      v-if="error && !bookStore.categories.length"
      tone="error"
      icon="⚠️"
      title="카테고리를 불러오지 못했어요"
      :description="error.message"
      :heading-level="3"
      compact
    >
      <template #action>
        <BaseButton variant="secondary" size="sm" @click="load">다시 시도</BaseButton>
      </template>
    </EmptyState>
    <div v-else-if="loading && !bookStore.categories.length" class="categories" aria-busy="true">
      <Skeleton v-for="n in 8" :key="n" height="88px" radius="lg" />
    </div>
    <ul v-else class="categories">
      <li v-for="category in bookStore.categories" :key="category.id">
        <RouterLink
          :to="{ name: 'books', query: { category: String(category.id) } }"
          class="categories__link"
        >
          <span class="categories__icon" aria-hidden="true">{{ categoryIcon(category.name) }}</span>
          <span class="categories__name">{{ category.name }}</span>
          <span class="categories__count">{{ formatNumber(category.book_count) }}권</span>
        </RouterLink>
      </li>
    </ul>
  </HomeSection>
</template>

<style scoped>
.categories {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: var(--sp-3);
  margin: 0;
  padding: 0;
  list-style: none;
}

.categories__link {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  grid-template-areas:
    'icon name'
    'icon count';
  align-items: center;
  column-gap: var(--sp-3);
  height: 100%;
  padding: var(--sp-4);
  text-decoration: none;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  transition:
    border-color var(--dur-fast) var(--ease),
    background-color var(--dur-fast) var(--ease),
    transform var(--dur-fast) var(--ease);
}

.categories__link:hover {
  border-color: var(--garden-300);
  background: var(--garden-50);
  transform: translateY(-2px);
}

.categories__icon {
  grid-area: icon;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  font-size: var(--fs-20);
  background: var(--warm-100);
  border-radius: var(--radius-md);
}

.categories__name {
  grid-area: name;
  font-weight: 700;
  color: var(--text-strong);
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}

.categories__count {
  grid-area: count;
  font-size: var(--fs-12);
  color: var(--text-muted);
}

@media (max-width: 480px) {
  .categories {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .categories__link {
    padding: var(--sp-3);
  }
}
</style>
