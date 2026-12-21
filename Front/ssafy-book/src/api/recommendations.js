/** AI 추천 API (명세 §4.8) */
import { api } from './http'

/** AI 응답은 LLM 호출 때문에 오래 걸릴 수 있다. */
const AI_TIMEOUT_MS = 60000

/** @returns {Promise<{categories:object[], moods:{value:string,label:string}[], difficulties:{value:string,label:string}[]}>} */
export const getRecommendationOptions = (config) => api.get('/recommendations/options/', config)

/**
 * 🔐 throttle ai(20/hour)
 * @param {{category:number|null, mood:string, difficulty:string, extra_request?:string}} payload
 *   category 가 null(또는 생략)이면 전체 분야. extra_request ≤ 300자
 * @returns {Promise<{id:number, source:'AI'|'FALLBACK',
 *   fallback_reason:null|'not_configured'|'unavailable'|'no_candidates'|'partial',
 *   items:{book:object, reason:string}[]}>}
 */
export const createRecommendation = (payload, config) =>
  api.post('/recommendations/', payload, { timeout: AI_TIMEOUT_MS, ...config })

/** 🔐 📄 `{id, params, source, fallback_reason, items: [RecItem + feedback: 1|-1|null], created_at}` */
export const getRecommendationHistory = (params, config) =>
  api.get('/recommendations/history/', { ...config, params })

/**
 * 🔐 204
 * @param {number} id  추천 로그 id
 * @param {{book_id:number, value:1|-1}} payload
 */
export const sendRecommendationFeedback = (id, payload) =>
  api.post(`/recommendations/${id}/feedback/`, payload)

/** 🔐 최대 12개 `[RecItem]` */
export const getForYou = (config) => api.get('/recommendations/for-you/', config)

/** 👑 `{vector_count, book_count, embedding_model, api_configured}` */
export const getRecommendationHealth = (config) => api.get('/recommendations/health/', config)
