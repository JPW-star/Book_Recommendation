/** 서재 + 별점 API (명세 §4.4). '관심 도서'는 status=WISH 다. */
import { api } from './http'

/**
 * 서재 항목 upsert. status 가 READ 이고 finished_at 이 없으면 서버가 오늘 날짜를 넣는다.
 * @param {number} bookId
 * @param {{status:'WISH'|'READING'|'READ', rating?:number|null, started_at?:string|null, finished_at?:string|null}} payload
 * @returns {Promise<object>} ShelfOut
 */
export const upsertShelfEntry = (bookId, payload) => api.put(`/books/${bookId}/shelf/`, payload)

/** 204 */
export const removeShelfEntry = (bookId) => api.delete(`/books/${bookId}/shelf/`)

/** 🔐 📄 내 서재 ShelfEntry. params: {status?, page?} */
export const getMyShelf = (params, config) => api.get('/shelf/', { ...config, params })
