import { describe, expect, it } from 'vitest'

import {
  getCommentPermissions,
  getThreadPermissions,
  isOwnedBy,
} from '@/components/thread/permissions'

const comment = (overrides = {}) => ({ id: 1, user: { id: 10 }, is_owner: false, ...overrides })
const viewer = (overrides = {}) => ({
  isLoggedIn: true,
  isStaff: false,
  meId: 99,
  isThreadOwner: false,
  ...overrides,
})

describe('getCommentPermissions', () => {
  it('로그아웃 상태에서는 아무 버튼도 보이지 않는다', () => {
    expect(getCommentPermissions(comment({ is_owner: true }), { isLoggedIn: false })).toEqual({
      canEdit: false,
      canDelete: false,
      canReport: false,
    })
  })

  it('댓글 작성자: 수정·삭제 가능, 신고 불가', () => {
    expect(getCommentPermissions(comment({ is_owner: true }), viewer())).toEqual({
      canEdit: true,
      canDelete: true,
      canReport: false,
    })
  })

  it('다른 사용자: 신고만 가능 (기존 버그: 모두에게 삭제 버튼이 보였음)', () => {
    expect(getCommentPermissions(comment(), viewer())).toEqual({
      canEdit: false,
      canDelete: false,
      canReport: true,
    })
  })

  it('스레드 작성자는 남의 댓글을 삭제할 수 있지만 수정은 못 한다', () => {
    expect(getCommentPermissions(comment(), viewer({ isThreadOwner: true }))).toEqual({
      canEdit: false,
      canDelete: true,
      canReport: true,
    })
  })

  it('staff 는 남의 댓글을 삭제할 수 있지만 수정은 못 한다', () => {
    const perms = getCommentPermissions(comment(), viewer({ isStaff: true }))
    expect(perms.canDelete).toBe(true)
    expect(perms.canEdit).toBe(false)
  })

  it('is_owner 가 없으면 user.id 와 내 id 를 비교한다', () => {
    const noFlag = { id: 2, user: { id: 99 } }
    expect(getCommentPermissions(noFlag, viewer()).canEdit).toBe(true)
    expect(getCommentPermissions({ id: 3, user: { id: 1 } }, viewer()).canEdit).toBe(false)
    expect(isOwnedBy(noFlag, viewer({ meId: null }))).toBe(false)
  })

  it('서버의 is_owner=false 가 id 비교보다 우선한다', () => {
    expect(getCommentPermissions(comment({ user: { id: 99 } }), viewer()).canEdit).toBe(false)
  })
})

describe('getThreadPermissions', () => {
  const thread = (overrides = {}) => ({ id: 5, user: { id: 10 }, is_owner: false, ...overrides })

  it('작성자: 수정·삭제, 신고 불가', () => {
    expect(getThreadPermissions(thread({ is_owner: true }), viewer())).toEqual({
      canEdit: true,
      canDelete: true,
      canReport: false,
    })
  })

  it('staff(작성자 아님): 삭제·신고 가능, 수정 불가', () => {
    expect(getThreadPermissions(thread(), viewer({ isStaff: true }))).toEqual({
      canEdit: false,
      canDelete: true,
      canReport: true,
    })
  })

  it('로그아웃·스레드 없음이면 모두 false', () => {
    expect(getThreadPermissions(thread(), { isLoggedIn: false }).canReport).toBe(false)
    expect(getThreadPermissions(null, viewer()).canEdit).toBe(false)
  })
})
