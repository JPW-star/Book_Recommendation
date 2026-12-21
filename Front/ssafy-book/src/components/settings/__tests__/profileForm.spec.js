import { describe, expect, it } from 'vitest'

import {
  FAVORITE_CATEGORY_MAX,
  buildProfilePayload,
  cloneSnapshot,
  isProfileDirty,
  snapshotMe,
  toggleCategory,
} from '@/components/settings/profileForm'

const ME = {
  username: 'garden',
  email: 'g@example.com',
  bio: '정원을 가꿔요',
  favorite_categories: [
    { id: 7, name: '소설' },
    { id: 2, name: '에세이' },
  ],
}

describe('snapshotMe / isProfileDirty', () => {
  it('Me 를 폼 초기값으로 바꾼다(카테고리 id 정렬)', () => {
    expect(snapshotMe(ME)).toEqual({
      email: 'g@example.com',
      bio: '정원을 가꿔요',
      categoryIds: [2, 7],
    })
    expect(snapshotMe(null)).toEqual({ email: '', bio: '', categoryIds: [] })
  })

  it('공백만 다르거나 카테고리 순서만 다르면 바뀌지 않은 것으로 본다', () => {
    const initial = snapshotMe(ME)
    const form = cloneSnapshot(initial)
    form.email = ' g@example.com '
    form.categoryIds = [7, 2]
    expect(isProfileDirty(form, initial)).toBe(false)

    form.bio = '새 소개'
    expect(isProfileDirty(form, initial)).toBe(true)
  })

  it('cloneSnapshot 은 배열을 복사한다', () => {
    const initial = snapshotMe(ME)
    const form = cloneSnapshot(initial)
    form.categoryIds.push(9)
    expect(initial.categoryIds).toEqual([2, 7])
  })
})

describe('buildProfilePayload', () => {
  it('trim 하고 서버 필드명(favorite_category_ids)으로 보낸다', () => {
    expect(buildProfilePayload({ email: ' a@b.co ', bio: ' hi ', categoryIds: [3, 1] })).toEqual({
      email: 'a@b.co',
      bio: 'hi',
      favorite_category_ids: [1, 3],
    })
  })
})

describe('toggleCategory', () => {
  it('선택돼 있으면 빼고, 아니면 더한다', () => {
    expect(toggleCategory([1, 2], 2)).toEqual({ next: [1], limited: false })
    expect(toggleCategory([1], 2)).toEqual({ next: [1, 2], limited: false })
  })

  it('최대 개수에 닿으면 더하지 않고 limited=true', () => {
    const full = Array.from({ length: FAVORITE_CATEGORY_MAX }, (_, i) => i + 1)
    expect(toggleCategory(full, 99)).toEqual({ next: full, limited: true })
    // 빼는 것은 언제나 된다
    expect(toggleCategory(full, 1).next).toHaveLength(FAVORITE_CATEGORY_MAX - 1)
  })
})
