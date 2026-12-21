/**
 * 앱 전역 상수. 라벨은 화면 표시용 한국어, value 는 API 값(명세 §2, §4)과 같다.
 * 색은 tokens.css 변수만 참조한다.
 */

export const APP_NAME = 'Book the Garden'

/** 서재 상태 (ShelfEntry.status) */
export const SHELF_STATUS = Object.freeze({
  WISH: { value: 'WISH', label: '읽고 싶은', icon: '🔖' },
  READING: { value: 'READING', label: '읽는 중', icon: '📖' },
  READ: { value: 'READ', label: '다 읽음', icon: '✅' },
})
export const SHELF_STATUS_OPTIONS = Object.values(SHELF_STATUS)

/** 랭크 (User.rank). minPoints 는 백엔드 기준과 같다. */
export const RANKS = Object.freeze({
  R1: { code: 'R1', label: '씨앗', minPoints: 0, icon: '🌰', color: 'var(--rank-r1)' },
  R2: { code: 'R2', label: '새싹', minPoints: 50, icon: '🌱', color: 'var(--rank-r2)' },
  R3: { code: 'R3', label: '잎새', minPoints: 200, icon: '🍃', color: 'var(--rank-r3)' },
  R4: { code: 'R4', label: '꽃봉오리', minPoints: 500, icon: '🌷', color: 'var(--rank-r4)' },
  R5: { code: 'R5', label: '꽃', minPoints: 1000, icon: '🌸', color: 'var(--rank-r5)' },
})
export const RANK_ORDER = ['R1', 'R2', 'R3', 'R4', 'R5']

/** @param {string} [code] @returns {typeof RANKS.R1} 알 수 없는 값이면 R1 */
export function getRank(code) {
  return RANKS[code] ?? RANKS.R1
}

/** 다음 랭크(없으면 null)와 남은 점수 */
export function getNextRank(code, reputation = 0) {
  const index = RANK_ORDER.indexOf(getRank(code).code)
  const next = RANKS[RANK_ORDER[index + 1]]
  if (!next) return null
  return { ...next, remaining: Math.max(0, next.minPoints - reputation) }
}

/** 신고 사유 (Report.reason) */
export const REPORT_REASONS = Object.freeze([
  { value: 'SPAM', label: '스팸·광고' },
  { value: 'ABUSE', label: '욕설·비방' },
  { value: 'SPOILER', label: '스포일러' },
  { value: 'INAPPROPRIATE', label: '부적절한 내용' },
  { value: 'OTHER', label: '기타' },
])

/** 신고 처리 상태 (Report.status) */
export const REPORT_STATUS = Object.freeze({
  PENDING: { value: 'PENDING', label: '대기' },
  RESOLVED: { value: 'RESOLVED', label: '처리됨' },
  DISMISSED: { value: 'DISMISSED', label: '기각' },
})

/** 알림 타입 (Notification.type). 문장은 서버의 `message` 를 쓴다. */
export const NOTIFICATION_TYPES = Object.freeze({
  FOLLOW: { value: 'FOLLOW', label: '팔로우', icon: '🤝' },
  THREAD_LIKE: { value: 'THREAD_LIKE', label: '좋아요', icon: '💚' },
  THREAD_COMMENT: { value: 'THREAD_COMMENT', label: '댓글', icon: '💬' },
  LEVEL_UP: { value: 'LEVEL_UP', label: '랭크 업', icon: '🌸' },
  BADGE_ACQUIRED: { value: 'BADGE_ACQUIRED', label: '배지 획득', icon: '🏅' },
  CONTENT_HIDDEN: { value: 'CONTENT_HIDDEN', label: '숨김 처리', icon: '🙈' },
})

/** 도서 목록 정렬 (GET /books/?ordering=) */
export const BOOK_ORDERING = Object.freeze([
  { value: '-popularity', label: '인기순' },
  { value: '-rating', label: '별점순' },
  { value: '-pubdate', label: '최신 출간순' },
  { value: '-customer_review_rank', label: '알라딘 평점순' },
  { value: 'title', label: '제목순' },
])
export const DEFAULT_BOOK_ORDERING = '-popularity'

/** 스레드 목록 정렬 (GET /threads/?ordering=) */
export const THREAD_ORDERING = Object.freeze([
  { value: '-created_at', label: '최신순' },
  { value: '-like_count', label: '인기순' },
])

/**
 * AI 추천 옵션 폴백. 정식 값은 GET /recommendations/options/ 응답을 쓴다.
 * 그 요청이 실패했을 때만 화면 표시용으로 쓴다. value는 백엔드가 검증하는 고정 코드(spec §4.8).
 */
export const MOODS = Object.freeze(
  [
    ['calm', '잔잔한'],
    ['warm', '따뜻한'],
    ['healing', '힐링되는'],
    ['cheerful', '유쾌한'],
    ['melancholy', '우울한'],
    ['realistic', '현실적인'],
    ['solitary', '고독한'],
    ['tragic', '비극적인'],
    ['intense', '강렬한'],
    ['suspense', '긴장감 있는'],
    ['immersive', '몰입되는'],
    ['dark', '어두운'],
    ['dreamy', '몽환적인'],
    ['philosophical', '철학적인'],
    ['reflective', '사색적인'],
    ['romantic', '로맨틱한'],
  ].map(([value, label]) => ({ value, label })),
)
export const DIFFICULTIES = Object.freeze(
  [
    ['light', '가볍게 읽기'],
    ['easy', '편하게 읽기'],
    ['normal', '일반 독서'],
    ['focused', '집중 독서'],
    ['challenging', '도전 독서'],
  ].map(([value, label]) => ({ value, label })),
)

/** 입력 길이 제한 (백엔드 검증과 같다) */
export const LIMITS = Object.freeze({
  USERNAME_MIN: 3,
  USERNAME_MAX: 20,
  BIO_MAX: 300,
  THREAD_TITLE_MAX: 200,
  COMMENT_MAX: 1000,
  REPORT_DETAIL_MAX: 500,
  AI_EXTRA_REQUEST_MAX: 300,
})

/** 알림 폴링 주기 */
export const NOTIFICATION_POLL_MS = 60_000
