/** 도서 API (명세 §4.4). 서재 관련은 shelf.js. */
import { api } from './http'

/**
 * 📄 BookList
 * @param {{search?:string, category?:number|string, ordering?:string, page?:number, page_size?:number}} [params]
 */
export const listBooks = (params, config) => api.get('/books/', { ...config, params })

/**
 * 최대 8개 BookMini. q 가 2자 미만이면 요청하지 않고 [] 를 돌려준다.
 * @param {string} q
 * @param {{signal?:AbortSignal}} [config]
 */
export const autocompleteBooks = (q, config) => {
  const query = (q ?? '').trim()
  if (query.length < 2) return Promise.resolve([])
  return api.get('/books/autocomplete/', { ...config, params: { q: query } })
}

/** `[CategoryOut]` (페이지네이션 없음) — 보통은 books 스토어의 캐시를 쓴다. */
export const getCategories = (config) => api.get('/books/categories/', config)

/** 인기 10권 `[BookList]` */
export const getTopBooks = (config) => api.get('/books/top/', config)

/** 추천 3권 `[BookList]` */
export const getFeaturedBooks = (config) => api.get('/books/featured/', config)

/** BookDetail (로그인 시 my_shelf 포함) */
export const getBook = (id, config) => api.get(`/books/${id}/`, config)

/** 최대 8개 `[BookList]` */
export const getSimilarBooks = (id, config) => api.get(`/books/${id}/similar/`, config)
