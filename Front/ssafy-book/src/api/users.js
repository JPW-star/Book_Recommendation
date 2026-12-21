/** 사용자 API (명세 §4.3). 목록 응답은 `{count, next, previous, results}`. */
import { api } from './http'

const u = (username) => `/users/${encodeURIComponent(username)}`

/** @returns {Promise<object>} Me (출석이 기록된다) */
export const getMe = (config) => api.get('/users/me/', config)

/**
 * @param {{email?:string, bio?:string, favorite_category_ids?:number[]}} payload
 * @returns {Promise<object>} Me
 */
export const updateMe = (payload) => api.patch('/users/me/', payload)

/**
 * 회원 탈퇴. 비밀번호 계정은 {password}, 구글 전용 계정은 {confirm: '탈퇴'}.
 * @param {{password?:string, confirm?:string}} payload
 */
export const deleteMe = (payload) => api.delete('/users/me/', { data: payload })

/** 📄 reputation 내림차순 `UserMini + reputation` */
export const getRanking = (params, config) => api.get('/users/ranking/', { ...config, params })

/** @returns {Promise<object>} UserPublic */
export const getUser = (username, config) => api.get(`${u(username)}/`, config)

/** @returns {Promise<{following:boolean, followers_count:number}>} */
export const followUser = (username) => api.post(`${u(username)}/follow/`)

/** @returns {Promise<{following:boolean, followers_count:number}>} */
export const unfollowUser = (username) => api.delete(`${u(username)}/follow/`)

/** 📄 `UserMini + is_following` */
export const getFollowers = (username, params, config) =>
  api.get(`${u(username)}/followers/`, { ...config, params })

/** 📄 `UserMini + is_following` */
export const getFollowings = (username, params, config) =>
  api.get(`${u(username)}/followings/`, { ...config, params })

/** 📄 ThreadList */
export const getUserThreads = (username, params, config) =>
  api.get(`${u(username)}/threads/`, { ...config, params })

/** 📄 ShelfEntry. params: {status?: 'WISH'|'READING'|'READ', page?} */
export const getUserShelf = (username, params, config) =>
  api.get(`${u(username)}/shelf/`, { ...config, params })

/**
 * @param {string} username
 * @param {{year?:number}} [params]
 * @returns {Promise<{activity:Record<string,number>, read_by_month:Record<string,number>,
 *   genre_distribution:{category:string,count:number}[], shelf_counts:{WISH:number,READING:number,READ:number}}>}
 */
export const getUserStats = (username, params, config) =>
  api.get(`${u(username)}/stats/`, { ...config, params })
