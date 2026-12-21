/**
 * 설정 > 프로필 폼의 순수 로직(스냅샷, 변경 감지, 요청 본문, 관심 장르 토글).
 * PATCH /users/me/ {email?, bio?, favorite_category_ids?} → Me (명세 §4.3)
 */

/** 관심 장르는 AI 콜드스타트용이라 몇 개면 충분하다. */
export const FAVORITE_CATEGORY_MAX = 5

/** 서버 필드명 → 폼 필드명 */
export const PROFILE_FIELD_MAP = Object.freeze({ favorite_category_ids: 'favorite_categories' })

const sortIds = (ids) => [...ids].map(Number).sort((a, b) => a - b)

/**
 * Me → 폼 초기값
 * @param {object|null} me
 * @returns {{email:string, bio:string, categoryIds:number[]}}
 */
export function snapshotMe(me) {
  return {
    email: me?.email ?? '',
    bio: me?.bio ?? '',
    categoryIds: sortIds((me?.favorite_categories ?? []).map((c) => c.id)),
  }
}

/** @param {{email:string, bio:string, categoryIds:number[]}} snapshot */
export function cloneSnapshot(snapshot) {
  return { ...snapshot, categoryIds: [...snapshot.categoryIds] }
}

/** 두 id 목록이 순서와 무관하게 같은지 */
export function sameIds(a, b) {
  if (a.length !== b.length) return false
  const left = sortIds(a)
  const right = sortIds(b)
  return left.every((id, i) => id === right[i])
}

/** 공백만 다른 경우는 바뀐 것으로 보지 않는다(저장할 때 trim 하므로). */
export function isProfileDirty(form, initial) {
  return (
    form.email.trim() !== initial.email.trim() ||
    form.bio.trim() !== initial.bio.trim() ||
    !sameIds(form.categoryIds, initial.categoryIds)
  )
}

/** @returns {{email:string, bio:string, favorite_category_ids:number[]}} */
export function buildProfilePayload(form) {
  return {
    email: form.email.trim(),
    bio: form.bio.trim(),
    favorite_category_ids: sortIds(form.categoryIds),
  }
}

/**
 * 관심 장르 칩 토글. 최대 개수를 넘기면 바꾸지 않고 limited=true.
 * @param {number[]} selected
 * @param {number} id
 * @param {number} [max]
 * @returns {{next:number[], limited:boolean}}
 */
export function toggleCategory(selected, id, max = FAVORITE_CATEGORY_MAX) {
  if (selected.includes(id)) return { next: selected.filter((x) => x !== id), limited: false }
  if (selected.length >= max) return { next: selected, limited: true }
  return { next: [...selected, id], limited: false }
}
