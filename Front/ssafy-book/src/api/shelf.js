/** 서재 + 별점 API (명세 §4.4). '관심 도서'는 status=WISH 다. */
import { api } from './http'

/**
 * 서재 항목 upsert (명세 §8.1). 보내지 않은 필드는 서버가 저장된 값을 유지하고, null 은 지운다.
 * status 가 READ 이고 finished_at 이 없으면 서버가 오늘 날짜를 넣고, WISH 로 바꾸면 finished_at 을 지운다.
 * @param {number} bookId
 * @param {{status:'WISH'|'READING'|'READ', rating?:number|null, started_at?:string|null, finished_at?:string|null}} payload
 * @param {{keepalive?:boolean}} [options]  keepalive: 탭을 닫는 중에도 끝까지 보낸다(fetch keepalive)
 * @returns {Promise<object>} ShelfOut
 */
export const upsertShelfEntry = (bookId, payload, { keepalive = false } = {}) =>
  api.put(`/books/${bookId}/shelf/`, payload, keepalive ? { keepalive: true } : undefined)

/** 204 */
export const removeShelfEntry = (bookId) => api.delete(`/books/${bookId}/shelf/`)

/** 🔐 📄 내 서재 ShelfEntry. params: {status?, page?} */
export const getMyShelf = (params, config) => api.get('/shelf/', { ...config, params })
