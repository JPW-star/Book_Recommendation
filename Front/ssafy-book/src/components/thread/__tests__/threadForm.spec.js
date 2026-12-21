import { describe, expect, it } from 'vitest'

import {
  buildThreadPayload,
  formFromThread,
  isSameForm,
  todayISO,
  validateThreadForm,
} from '@/components/thread/threadForm'

describe('threadForm', () => {
  const form = { title: '  제목  ', content: ' 내용\n둘째 줄 ', readDate: '2025-01-03' }

  it('작성 payload 에 book 과 read_date 를 포함한다 (기존 버그: readDate 를 보내지 않음)', () => {
    expect(buildThreadPayload(form, { mode: 'create', bookId: 7 })).toEqual({
      book: 7,
      title: '제목',
      content: '내용\n둘째 줄',
      read_date: '2025-01-03',
    })
  })

  it('수정 payload 에는 book 이 없고, 비운 읽은 날은 null 로 보낸다', () => {
    expect(buildThreadPayload({ ...form, readDate: '' }, { mode: 'edit', bookId: 7 })).toEqual({
      title: '제목',
      content: '내용\n둘째 줄',
      read_date: null,
    })
  })

  it('필수값·길이·미래 날짜를 검증한다', () => {
    expect(validateThreadForm({ title: ' ', content: '', readDate: '' })).toEqual({
      title: '제목을 입력해 주세요.',
      content: '내용을 입력해 주세요.',
    })
    const long = validateThreadForm({ title: '가'.repeat(201), content: 'x', readDate: '' })
    expect(long.title).toContain('200자')
    const future = validateThreadForm(
      { title: 't', content: 'c', readDate: '2025-02-01' },
      { today: '2025-01-31' },
    )
    expect(future.read_date).toBeTruthy()
    expect(
      validateThreadForm(
        { title: 't', content: 'c', readDate: '2025-01-31' },
        { today: '2025-01-31' },
      ),
    ).toEqual({})
  })

  it('스레드로 폼을 채우고 변경 여부를 비교한다', () => {
    const initial = formFromThread({ title: 'a', content: 'b', read_date: null })
    expect(initial).toEqual({ title: 'a', content: 'b', readDate: '' })
    expect(isSameForm(initial, { ...initial })).toBe(true)
    expect(isSameForm(initial, { ...initial, readDate: '2025-01-01' })).toBe(false)
  })

  it('todayISO 는 로컬 날짜를 YYYY-MM-DD 로 만든다', () => {
    expect(todayISO(new Date(2025, 0, 5))).toBe('2025-01-05')
  })
})
