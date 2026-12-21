/**
 * 스레드·댓글 권한 규칙 (명세 §4.5). 화면에 보일 버튼을 정할 뿐이고 최종 판단은 서버가 한다.
 *
 * - 스레드: 수정 = 작성자, 삭제 = 작성자·staff, 신고 = 로그인한 다른 사용자
 * - 댓글:   수정 = 작성자, 삭제 = 작성자·스레드 작성자·staff, 신고 = 로그인한 다른 사용자
 *
 * 소유 여부는 서버가 준 `is_owner` 를 우선 쓰고, 없으면 `user.id` 와 내 id 를 비교한다.
 */

/**
 * @typedef {{isLoggedIn:boolean, isStaff?:boolean, meId?:number|null}} Viewer
 * @typedef {{canEdit:boolean, canDelete:boolean, canReport:boolean}} Permissions
 */

const NONE = Object.freeze({ canEdit: false, canDelete: false, canReport: false })

/** @param {{is_owner?:boolean, user?:{id?:number}}|null|undefined} item @param {Viewer} viewer */
export function isOwnedBy(item, viewer) {
  if (!item || !viewer?.isLoggedIn) return false
  if (typeof item.is_owner === 'boolean') return item.is_owner
  return viewer.meId != null && item.user?.id === viewer.meId
}

/**
 * @param {object|null|undefined} thread  ThreadDetail
 * @param {Viewer} viewer
 * @returns {Permissions}
 */
export function getThreadPermissions(thread, viewer) {
  if (!thread || !viewer?.isLoggedIn) return NONE
  const own = isOwnedBy(thread, viewer)
  return {
    canEdit: own,
    canDelete: own || Boolean(viewer.isStaff),
    canReport: !own,
  }
}

/**
 * @param {object|null|undefined} comment  CommentOut
 * @param {Viewer & {isThreadOwner?:boolean}} viewer  isThreadOwner: 보고 있는 스레드의 작성자인지
 * @returns {Permissions}
 */
export function getCommentPermissions(comment, viewer) {
  if (!comment || !viewer?.isLoggedIn) return NONE
  const own = isOwnedBy(comment, viewer)
  return {
    canEdit: own,
    canDelete: own || Boolean(viewer.isThreadOwner) || Boolean(viewer.isStaff),
    canReport: !own,
  }
}
