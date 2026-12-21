/** 스레드 API (명세 §4.5). 댓글은 comments.js. */
import { api } from './http'

/**
 * 📄 ThreadList
 * @param {{book?:number, user?:string|number, feed?:'following', search?:string,
 *   ordering?:'-created_at'|'-like_count', page?:number, page_size?:number}} [params]
 */
export const listThreads = (params, config) => api.get('/threads/', { ...config, params })

/**
 * @param {{book:number, title:string, content:string, read_date?:string|null}} payload
 * @returns {Promise<object>} 201 ThreadDetail
 */
export const createThread = (payload) => api.post('/threads/', payload)

/** 최근 30일 좋아요 상위 5개 `[ThreadList]` */
export const getTopThreads = (config) => api.get('/threads/top/', config)

/** ThreadDetail */
export const getThread = (id, config) => api.get(`/threads/${id}/`, config)

/** 작성자만. {title?, content?, read_date?} → ThreadDetail */
export const updateThread = (id, payload) => api.patch(`/threads/${id}/`, payload)

/** 작성자·staff. 204 */
export const deleteThread = (id) => api.delete(`/threads/${id}/`)

/** 멱등 @returns {Promise<{liked:boolean, like_count:number}>} */
export const likeThread = (id) => api.post(`/threads/${id}/like/`)

/** 멱등 @returns {Promise<{liked:boolean, like_count:number}>} */
export const unlikeThread = (id) => api.delete(`/threads/${id}/like/`)
