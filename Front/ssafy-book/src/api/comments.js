/** 댓글 API (명세 §4.5) */
import { api } from './http'

/** 📄 CommentOut (오래된 순) */
export const listComments = (threadId, params, config) =>
  api.get(`/threads/${threadId}/comments/`, { ...config, params })

/**
 * @param {number} threadId
 * @param {{content:string}} payload  content 는 1000자 이하
 * @returns {Promise<object>} 201 CommentOut
 */
export const createComment = (threadId, payload) =>
  api.post(`/threads/${threadId}/comments/`, payload)

/** 작성자만. {content} → CommentOut */
export const updateComment = (id, payload) => api.patch(`/comments/${id}/`, payload)

/** 작성자·스레드 작성자·staff. 204 */
export const deleteComment = (id) => api.delete(`/comments/${id}/`)
