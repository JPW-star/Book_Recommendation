/** 커뮤니티 피드(ThreadFeedView)의 탭·쿼리 규칙. (명세 §4.5 GET /threads/) */

export const FEED_TABS = Object.freeze([
  { value: 'latest', label: '최신' },
  { value: 'popular', label: '인기' },
  { value: 'following', label: '팔로잉' },
])
export const DEFAULT_FEED_TAB = 'latest'

/** URL ?tab= 값 → 탭 value (모르는 값이면 기본 탭) */
export function resolveFeedTab(value) {
  return FEED_TABS.some((t) => t.value === value) ? value : DEFAULT_FEED_TAB
}

/**
 * 탭·검색어 → GET /threads/ 쿼리. 팔로잉은 feed=following(🔐), 나머지는 ordering.
 * @param {'latest'|'popular'|'following'} tab
 * @param {string} [search]
 */
export function buildFeedParams(tab, search = '') {
  const base = search ? { search } : {}
  if (tab === 'following') return { ...base, feed: 'following' }
  return { ...base, ordering: tab === 'popular' ? '-like_count' : '-created_at' }
}

/** 빈 목록 안내 문구 */
export function getFeedEmptyCopy(tab, search = '') {
  if (search) {
    return {
      icon: '🔍',
      title: `'${search}'에 대한 스레드가 없어요`,
      description: '다른 검색어로 찾아보세요.',
    }
  }
  if (tab === 'following') {
    return {
      icon: '🤝',
      title: '팔로잉한 독자의 기록이 아직 없어요',
      description: '랭킹에서 마음에 드는 독자를 찾아 팔로우해 보세요.',
    }
  }
  return {
    icon: '📝',
    title: '아직 스레드가 없어요',
    description: '첫 기록의 주인공이 되어 보세요.',
  }
}
