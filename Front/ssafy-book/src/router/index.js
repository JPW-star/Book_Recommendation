/**
 * 라우터 (명세 §6.2). 모든 화면은 lazy import 로 분리된다.
 *
 * meta
 * - title: 문서 제목('제목 · Book the Garden'). 데이터에 따라 바뀌면 화면에서 useDocumentTitle 사용
 * - requiresAuth: 비로그인 → /signin?redirect=<원래 경로>
 * - guestOnly: 로그인 상태 → redirect 쿼리(안전한 내부 경로) 또는 홈
 * - staffOnly: staff 가 아니면 404 화면(경로는 유지)
 *
 * 가드는 auth.bootstrap() 을 한 번 기다린 뒤 판단한다(새로고침 직후 refresh 쿠키로 로그인 복원).
 * :id 파라미터는 숫자만 매칭하고, props 로 Number 를 넘긴다 → 화면에서 defineProps({ id: Number }).
 */
import { createRouter, createWebHistory } from 'vue-router'

import { formatDocumentTitle } from '@/composables/useDocumentTitle'
import { useAuthStore } from '@/stores/auth'
import { safeRedirect } from '@/utils/redirect'

const numericId = (route) => ({ id: Number(route.params.id) })

export const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/home/HomeView.vue'),
    meta: { title: '' },
  },
  {
    path: '/books',
    name: 'books',
    component: () => import('@/views/books/BookBrowseView.vue'),
    meta: { title: '도서 둘러보기' },
  },
  {
    path: '/books/:id(\\d+)',
    name: 'bookDetail',
    component: () => import('@/views/books/BookDetailView.vue'),
    props: numericId,
    meta: { title: '도서 상세' },
  },
  {
    path: '/books/:id(\\d+)/threads/new',
    name: 'threadCreate',
    component: () => import('@/views/threads/ThreadFormView.vue'),
    props: (route) => ({ bookId: Number(route.params.id), mode: 'create' }),
    meta: { title: '새 스레드', requiresAuth: true },
  },
  {
    path: '/threads',
    name: 'threads',
    component: () => import('@/views/threads/ThreadFeedView.vue'),
    meta: { title: '커뮤니티' },
  },
  {
    path: '/threads/:id(\\d+)',
    name: 'threadDetail',
    component: () => import('@/views/threads/ThreadDetailView.vue'),
    props: numericId,
    meta: { title: '스레드' },
  },
  {
    path: '/threads/:id(\\d+)/edit',
    name: 'threadEdit',
    component: () => import('@/views/threads/ThreadFormView.vue'),
    props: (route) => ({ threadId: Number(route.params.id), mode: 'edit' }),
    meta: { title: '스레드 수정', requiresAuth: true },
  },
  {
    path: '/users/:username',
    name: 'profile',
    component: () => import('@/views/profile/ProfileView.vue'),
    props: true,
    meta: { title: '프로필' },
  },
  {
    path: '/ranking',
    name: 'ranking',
    component: () => import('@/views/profile/RankingView.vue'),
    meta: { title: '랭킹' },
  },
  {
    path: '/ai',
    name: 'ai',
    component: () => import('@/views/ai/AiView.vue'),
    meta: { title: 'AI 추천', requiresAuth: true },
  },
  {
    path: '/notifications',
    name: 'notifications',
    component: () => import('@/views/notifications/NotificationsView.vue'),
    meta: { title: '알림', requiresAuth: true },
  },
  {
    path: '/settings',
    name: 'settings',
    component: () => import('@/views/settings/SettingsView.vue'),
    meta: { title: '설정', requiresAuth: true },
  },
  {
    path: '/signin',
    name: 'signin',
    component: () => import('@/views/auth/SignInView.vue'),
    meta: { title: '로그인', guestOnly: true },
  },
  {
    path: '/signup',
    name: 'signup',
    component: () => import('@/views/auth/SignUpView.vue'),
    meta: { title: '회원가입', guestOnly: true },
  },
  {
    path: '/admin/reports',
    name: 'adminReports',
    component: () => import('@/views/admin/ReportsView.vue'),
    meta: { title: '신고 관리', requiresAuth: true, staffOnly: true },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'notFound',
    component: () => import('@/views/errors/NotFoundView.vue'),
    meta: { title: '페이지를 찾을 수 없음' },
  },
]

/** 같은 경로에서 쿼리만 바뀌면(필터·탭) 스크롤을 유지한다. 페이지 이동은 맨 위로, 뒤로 가기는 위치 복원. */
export function scrollBehavior(to, from, savedPosition) {
  if (savedPosition) return savedPosition
  if (to.hash) return { el: to.hash, top: 88, behavior: 'smooth' }
  if (to.path === from.path) return false
  return { top: 0 }
}

/**
 * 전역 가드 — 라우터 인스턴스에 설치한다(테스트에서도 재사용).
 * @param {import('vue-router').Router} router
 */
export function installGuards(router) {
  router.beforeEach(async (to) => {
    const auth = useAuthStore()
    await auth.bootstrap()

    if (to.meta.requiresAuth && !auth.isLoggedIn) {
      return { name: 'signin', query: { redirect: to.fullPath } }
    }
    if (to.meta.guestOnly && auth.isLoggedIn) {
      return safeRedirect(to.query.redirect, '/')
    }
    if (to.meta.staffOnly && !auth.isStaff) {
      // 존재를 드러내지 않도록 같은 URL 에서 404 화면을 보여 준다.
      return {
        name: 'notFound',
        params: { pathMatch: to.path.slice(1).split('/') },
        query: to.query,
        hash: to.hash,
        replace: true,
      }
    }
    return true
  })

  router.afterEach((to, from, failure) => {
    if (failure) return
    // 같은 화면에서 쿼리·해시만 바뀌면(필터·탭) 화면이 정한 동적 제목(useDocumentTitle)을 덮지 않는다.
    // 첫 이동(from 이 START_LOCATION, matched 가 비어 있음)은 항상 정한다.
    if (from.matched.length && to.path === from.path && to.name === from.name) return
    document.title = formatDocumentTitle(to.meta.title)
  })
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior,
})

installGuards(router)

export default router
