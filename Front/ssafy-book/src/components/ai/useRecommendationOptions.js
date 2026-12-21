import { getRecommendationOptions } from '@/api/recommendations'
import { useAsync } from '@/composables/useAsync'
import { useBookStore } from '@/stores/books'
import { DIFFICULTIES, MOODS } from '@/utils/constants'

/**
 * 추천 폼 선택지(GET /recommendations/options/). 실패하면 카테고리 캐시(books 스토어)와
 * constants 의 MOODS/DIFFICULTIES 로 대신한다(fallback=true). 카테고리마저 실패하면 error.
 *
 * @returns {ReturnType<typeof useAsync>} data: {categories, moods, difficulties, fallback}
 */
export function useRecommendationOptions() {
  const books = useBookStore()

  return useAsync(
    async () => {
      try {
        const data = await getRecommendationOptions()
        return {
          categories: data?.categories ?? [],
          moods: data?.moods?.length ? data.moods : MOODS,
          difficulties: data?.difficulties?.length ? data.difficulties : DIFFICULTIES,
          fallback: false,
        }
      } catch {
        const categories = await books.fetchCategories()
        return { categories, moods: MOODS, difficulties: DIFFICULTIES, fallback: true }
      }
    },
    { immediate: true },
  )
}

/**
 * value → label (없으면 value 그대로)
 * @param {{value:string|number, label:string}[]|undefined} list
 * @param {string|number} value
 */
export function labelOf(list, value) {
  return list?.find((item) => item.value === value)?.label ?? (value == null ? '' : String(value))
}
