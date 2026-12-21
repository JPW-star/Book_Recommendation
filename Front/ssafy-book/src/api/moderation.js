/** 신고·모더레이션 API (명세 §4.7) */
import { api } from './http'

/**
 * 🔐 신고. 중복이면 409, 자기 글이면 400.
 * @param {{target_type:'thread'|'comment', target_id:number,
 *   reason:'SPAM'|'ABUSE'|'SPOILER'|'INAPPROPRIATE'|'OTHER', detail?:string}} payload
 */
export const createReport = (payload) => api.post('/reports/', payload)

/** 👑 📄 params: {status?: 'PENDING'|'RESOLVED'|'DISMISSED', page?} */
export const listReports = (params, config) =>
  api.get('/moderation/reports/', { ...config, params })

/**
 * 👑 hide: 대상을 숨기고 같은 대상의 PENDING 신고를 모두 RESOLVED 로 바꾼다.
 * @param {number} id
 * @param {'hide'|'dismiss'} action
 */
export const resolveReport = (id, action) =>
  api.post(`/moderation/reports/${id}/resolve/`, { action })

/**
 * 👑 숨김 해제
 * @param {'thread'|'comment'} targetType
 * @param {number} id
 */
export const unhideContent = (targetType, id) => api.post(`/moderation/${targetType}/${id}/unhide/`)
