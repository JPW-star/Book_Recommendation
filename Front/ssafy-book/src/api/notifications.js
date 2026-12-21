/** 알림 API (명세 §4.6). 폴링·카운트 상태는 notifications 스토어. */
import { api } from './http'

/** 🔐 📄 Notification. params: {unread?: true, page?} */
export const listNotifications = (params, config) =>
  api.get('/notifications/', { ...config, params })

/** @returns {Promise<{count:number}>} */
export const getUnreadCount = (config) => api.get('/notifications/unread-count/', config)

/** 204 (남의 알림이면 404) */
export const markNotificationRead = (id) => api.post(`/notifications/${id}/read/`)

/** 204 */
export const markAllNotificationsRead = () => api.post('/notifications/read-all/')
