/** 도서 스토어 — 카테고리 목록 캐시만 둔다(도서 목록·상세는 화면 로컬 상태). */
import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import * as booksApi from '@/api/books'

export const useBookStore = defineStore('books', () => {
  /** @type {import('vue').Ref<{id:number,name:string,slug:string,book_count:number}[]>} */
  const categories = ref([])
  const loaded = ref(false)
  let pending = null

  const categoryById = computed(() => new Map(categories.value.map((c) => [c.id, c])))

  /**
   * 한 번만 요청하고 이후에는 캐시를 돌려준다. 동시에 불려도 요청은 하나다.
   * @param {{force?:boolean}} [options]
   */
  function fetchCategories({ force = false } = {}) {
    if (loaded.value && !force) return Promise.resolve(categories.value)
    if (!pending) {
      pending = booksApi
        .getCategories()
        .then((data) => {
          categories.value = Array.isArray(data) ? data : (data?.results ?? [])
          loaded.value = true
          return categories.value
        })
        .finally(() => {
          pending = null
        })
    }
    return pending
  }

  /** @param {number|string} id */
  function getCategory(id) {
    return categoryById.value.get(Number(id)) ?? null
  }

  return { categories, loaded, fetchCategories, getCategory }
})
