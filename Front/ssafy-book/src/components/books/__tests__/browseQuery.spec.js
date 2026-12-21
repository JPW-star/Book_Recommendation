import { describe, expect, it } from 'vitest'

import {
  buildBrowseQuery,
  describeBrowse,
  isFiltered,
  isNarrowed,
  isSameQuery,
  nextBrowseQuery,
  normalizeSearch,
  parseBrowseQuery,
  toApiParams,
} from '@/components/books/browseQuery'

describe('parseBrowseQuery', () => {
  it('빈 쿼리는 기본 상태(인기순)다', () => {
    expect(parseBrowseQuery({})).toEqual({ q: '', category: null, ordering: '-popularity' })
    expect(parseBrowseQuery(undefined)).toEqual({ q: '', category: null, ordering: '-popularity' })
  })

  it('q·category·ordering 을 읽는다', () => {
    expect(parseBrowseQuery({ q: '  해리   포터 ', category: '3', ordering: '-rating' })).toEqual({
      q: '해리 포터',
      category: 3,
      ordering: '-rating',
    })
  })

  it('잘못된 category·ordering 은 기본값으로 바꾼다', () => {
    expect(parseBrowseQuery({ category: 'abc', ordering: 'DROP TABLE' })).toEqual({
      q: '',
      category: null,
      ordering: '-popularity',
    })
    expect(parseBrowseQuery({ category: '0' }).category).toBeNull()
    expect(parseBrowseQuery({ category: '-2' }).category).toBeNull()
    expect(parseBrowseQuery({ category: '1.5' }).category).toBeNull()
  })

  it('배열 값(?q=a&q=b)은 첫 값만 쓴다', () => {
    expect(parseBrowseQuery({ q: ['a', 'b'], category: ['7', '8'] })).toMatchObject({
      q: 'a',
      category: 7,
    })
  })

  it('명세의 정렬 값을 모두 허용한다', () => {
    for (const ordering of [
      '-popularity',
      '-rating',
      '-pubdate',
      'title',
      '-customer_review_rank',
    ]) {
      expect(parseBrowseQuery({ ordering }).ordering).toBe(ordering)
    }
  })
})

describe('buildBrowseQuery', () => {
  it('기본값은 URL 에 쓰지 않는다', () => {
    expect(buildBrowseQuery({ q: '', category: null, ordering: '-popularity' })).toEqual({})
  })

  it('값이 있으면 문자열로 쓴다', () => {
    expect(buildBrowseQuery({ q: ' 데미안 ', category: 12, ordering: 'title' })).toEqual({
      q: '데미안',
      category: '12',
      ordering: 'title',
    })
  })

  it('parse → build → parse 가 같은 상태를 돌려준다(왕복)', () => {
    const state = parseBrowseQuery({ q: '코스모스', category: '5', ordering: '-pubdate' })
    expect(parseBrowseQuery(buildBrowseQuery(state))).toEqual(state)
  })
})

describe('nextBrowseQuery', () => {
  const current = { q: '소설', category: 2, ordering: '-popularity' }

  it('patch 를 적용한 쿼리를 만든다', () => {
    expect(nextBrowseQuery(current, { category: 4 })).toEqual({ q: '소설', category: '4' })
    expect(nextBrowseQuery(current, { ordering: '-rating' })).toEqual({
      q: '소설',
      category: '2',
      ordering: '-rating',
    })
  })

  it('category: null 이면 카테고리 필터를 지운다', () => {
    expect(nextBrowseQuery(current, { category: null })).toEqual({ q: '소설' })
  })

  it('결과가 같으면 null (공백만 다른 검색어 포함) — 불필요한 네비게이션 방지', () => {
    expect(nextBrowseQuery(current, {})).toBeNull()
    expect(nextBrowseQuery(current, { q: '  소설 ' })).toBeNull()
    expect(nextBrowseQuery(current, { category: '2' })).toBeNull()
  })
})

describe('toApiParams', () => {
  it('q → search, 빈 값은 보내지 않는다', () => {
    expect(toApiParams({ q: '', category: null, ordering: '-popularity' })).toEqual({
      ordering: '-popularity',
    })
    expect(toApiParams({ q: '토지', category: 3, ordering: '-rating' })).toEqual({
      search: '토지',
      category: 3,
      ordering: '-rating',
    })
  })
})

describe('helpers', () => {
  it('normalizeSearch 는 공백을 정리하고 100자로 자른다', () => {
    expect(normalizeSearch(null)).toBe('')
    expect(normalizeSearch('a\n\tb')).toBe('a b')
    expect(Array.from(normalizeSearch('가'.repeat(150)))).toHaveLength(100)
  })

  it('isSameQuery 는 키 순서와 무관하다', () => {
    expect(isSameQuery({ a: '1', b: '2' }, { b: '2', a: '1' })).toBe(true)
    expect(isSameQuery({ a: '1' }, { a: '1', b: '2' })).toBe(false)
  })

  it('isFiltered / isNarrowed', () => {
    const base = { q: '', category: null, ordering: '-popularity' }
    expect(isFiltered(base)).toBe(false)
    expect(isFiltered({ ...base, ordering: 'title' })).toBe(true)
    expect(isNarrowed({ ...base, ordering: 'title' })).toBe(false)
    expect(isNarrowed({ ...base, category: 1 })).toBe(true)
  })

  it('describeBrowse 는 검색어·카테고리에 맞는 제목을 만든다', () => {
    const base = { q: '', category: null, ordering: '-popularity' }
    expect(describeBrowse(base)).toBe('도서 둘러보기')
    expect(describeBrowse({ ...base, category: 1 }, '소설')).toBe('소설 도서')
    expect(describeBrowse({ ...base, q: '토지' })).toBe('‘토지’ 검색 결과')
    expect(describeBrowse({ ...base, q: '토지', category: 1 }, '소설')).toBe(
      '소설 · ‘토지’ 검색 결과',
    )
  })
})
