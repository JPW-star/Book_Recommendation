import { describe, expect, it, vi } from 'vitest'

import { createAchievementQueue } from '@/components/notification/achievementQueue'
import {
  getNotificationMessage,
  getNotificationTarget,
} from '@/components/notification/notificationMeta'

const actor = { id: 2, username: 'sprout', rank: 'R2' }

describe('getNotificationTarget', () => {
  it('좋아요·댓글 알림은 스레드로 간다', () => {
    expect(getNotificationTarget({ type: 'THREAD_LIKE', actor, thread: { id: 7 } })).toEqual({
      name: 'threadDetail',
      params: { id: 7 },
    })
    expect(
      getNotificationTarget({ type: 'THREAD_COMMENT', actor, thread: { id: 9 }, comment_id: 3 }),
    ).toMatchObject({ name: 'threadDetail', params: { id: 9 } })
  })

  it('팔로우 알림은 팔로우한 사람의 프로필로 간다', () => {
    expect(getNotificationTarget({ type: 'FOLLOW', actor })).toEqual({
      name: 'profile',
      params: { username: 'sprout' },
    })
  })

  it('랭크 업은 내 프로필, 배지는 내 프로필의 배지 탭으로 간다', () => {
    expect(getNotificationTarget({ type: 'LEVEL_UP' }, 'me')).toEqual({
      name: 'profile',
      params: { username: 'me' },
    })
    expect(getNotificationTarget({ type: 'BADGE_ACQUIRED' }, 'me')).toEqual({
      name: 'profile',
      params: { username: 'me' },
      query: { tab: 'badges' },
    })
  })

  it('숨김 처리 알림이나 대상이 사라진 알림은 이동하지 않는다', () => {
    expect(getNotificationTarget({ type: 'CONTENT_HIDDEN', thread: { id: 1 } }, 'me')).toBeNull()
    expect(getNotificationTarget({ type: 'THREAD_LIKE', actor: null, thread: null })).toBeNull()
    expect(getNotificationTarget({ type: 'LEVEL_UP' }, null)).toBeNull()
  })
})

describe('getNotificationMessage', () => {
  it('서버 message 가 있으면 그대로 쓴다', () => {
    expect(getNotificationMessage({ type: 'FOLLOW', actor, message: '서버 문장' })).toBe(
      '서버 문장',
    )
  })

  it('없으면 타입과 payload 로 문장을 만든다', () => {
    expect(getNotificationMessage({ type: 'FOLLOW', actor })).toContain('sprout')
    expect(getNotificationMessage({ type: 'LEVEL_UP', payload: { rank: 'R3' } })).toContain('잎새')
    expect(
      getNotificationMessage({ type: 'BADGE_ACQUIRED', payload: { badge: 'THREAD_5' } }),
    ).toContain('소통의 시작')
  })
})

const n = (id, type, created_at, extra = {}) => ({ id, type, created_at, is_read: false, ...extra })

describe('createAchievementQueue', () => {
  it('읽지 않은 랭크 업·배지 알림만 오래된 순서로 대기열에 넣는다', async () => {
    const fetchUnread = vi
      .fn()
      .mockResolvedValue([
        n(5, 'BADGE_ACQUIRED', '2026-12-21T10:05:00+09:00'),
        n(4, 'THREAD_LIKE', '2026-12-21T10:04:00+09:00'),
        n(3, 'LEVEL_UP', '2026-12-21T10:03:00+09:00'),
        n(2, 'LEVEL_UP', '2026-12-21T10:02:00+09:00', { is_read: true }),
      ])
    const q = createAchievementQueue({ fetchUnread, markRead: vi.fn() })

    await q.check()

    expect(q.queue.value.map((x) => x.id)).toEqual([3, 5])
    expect(q.current.value.id).toBe(3)
  })

  it('한 번 본 알림은 다시 확인해도 중복으로 넣지 않는다', async () => {
    const fetchUnread = vi.fn().mockResolvedValue([n(1, 'LEVEL_UP', '2026-12-21T10:00:00Z')])
    const q = createAchievementQueue({ fetchUnread, markRead: vi.fn() })

    await q.check()
    q.dismiss()
    await q.check()

    expect(q.queue.value).toHaveLength(0)
    expect(fetchUnread).toHaveBeenCalledTimes(2)
  })

  it('확인(acknowledge)은 맨 앞 알림을 읽음 처리하고 다음으로 넘긴다', async () => {
    const markRead = vi.fn().mockResolvedValue(undefined)
    const fetchUnread = vi
      .fn()
      .mockResolvedValue([
        n(1, 'LEVEL_UP', '2026-12-21T10:00:00Z'),
        n(2, 'BADGE_ACQUIRED', '2026-12-21T10:01:00Z'),
      ])
    const q = createAchievementQueue({ fetchUnread, markRead })
    await q.check()

    await q.acknowledge()

    expect(markRead).toHaveBeenCalledWith(expect.objectContaining({ id: 1 }))
    expect(q.current.value.id).toBe(2)
  })

  it('읽음 처리가 실패해도 대기열은 넘어가고 reject 하지 않는다', async () => {
    const markRead = vi.fn().mockRejectedValue(new Error('network'))
    const q = createAchievementQueue({
      fetchUnread: vi.fn().mockResolvedValue([n(1, 'LEVEL_UP', '2026-12-21T10:00:00Z')]),
      markRead,
    })
    await q.check()

    await expect(q.acknowledge()).resolves.toBeUndefined()
    expect(q.current.value).toBeNull()
  })

  it('확인 중에 다시 불리면 요청을 겹치지 않고 끝난 뒤 한 번 더 확인한다', async () => {
    let resolveFirst
    const fetchUnread = vi
      .fn()
      .mockImplementationOnce(() => new Promise((r) => (resolveFirst = r)))
      .mockResolvedValueOnce([n(9, 'BADGE_ACQUIRED', '2026-12-21T11:00:00Z')])
    const q = createAchievementQueue({ fetchUnread, markRead: vi.fn() })

    const first = q.check()
    q.check()
    expect(fetchUnread).toHaveBeenCalledTimes(1)
    resolveFirst([n(8, 'LEVEL_UP', '2026-12-21T10:00:00Z')])
    await first

    expect(fetchUnread).toHaveBeenCalledTimes(2)
    expect(q.queue.value.map((x) => x.id)).toEqual([8, 9])
  })

  it('불러오기가 실패하면 조용히 넘어가고 reset 은 대기열과 기록을 비운다', async () => {
    const fetchUnread = vi
      .fn()
      .mockRejectedValueOnce(new Error('500'))
      .mockResolvedValue([n(1, 'LEVEL_UP', '2026-12-21T10:00:00Z')])
    const q = createAchievementQueue({ fetchUnread, markRead: vi.fn() })

    await q.check()
    expect(q.queue.value).toHaveLength(0)
    await q.check()
    expect(q.queue.value).toHaveLength(1)

    q.reset()
    expect(q.current.value).toBeNull()
    await q.check()
    expect(q.queue.value).toHaveLength(1)
  })
})
