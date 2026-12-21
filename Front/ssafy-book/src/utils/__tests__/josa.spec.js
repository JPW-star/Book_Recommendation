import { describe, expect, it } from 'vitest'

import { finalConsonant, josa } from '@/utils/josa'

describe('josa', () => {
  it('받침 유무로 을/를, 이/가, 은/는, 과/와 를 고른다', () => {
    expect(josa('스레드', '을/를')).toBe('스레드를')
    expect(josa('댓글', '을/를')).toBe('댓글을')
    expect(josa('스레드', '이/가')).toBe('스레드가')
    expect(josa('댓글', '이/가')).toBe('댓글이')
    expect(josa('책', '은/는')).toBe('책은')
    expect(josa('서재', '은/는')).toBe('서재는')
    expect(josa('책', '과/와')).toBe('책과')
    expect(josa('서재', '과/와')).toBe('서재와')
  })

  it('으로/로 는 받침이 없거나 ㄹ 받침이면 로', () => {
    expect(josa('책', '으로/로')).toBe('책으로')
    expect(josa('서재', '으로/로')).toBe('서재로')
    expect(josa('서울', '으로/로')).toBe('서울로')
    expect(josa('댓글', '(으)로')).toBe('댓글로')
  })

  it('숫자와 영문 끝 글자도 읽는 소리로 판단한다', () => {
    expect(josa('3', '을/를')).toBe('3을')
    expect(josa('2', '을/를')).toBe('2를')
    expect(josa('1', '으로/로')).toBe('1로')
    expect(josa('book', '을/를')).toBe('book을')
    expect(josa('SF', '을/를')).toBe('SF를')
    expect(josa('mail', '으로/로')).toBe('mail로')
  })

  it('끝의 따옴표·괄호·공백은 무시한다', () => {
    expect(josa('‘데미안’', '을/를')).toBe('‘데미안’을')
    expect(finalConsonant('스레드 ')).toEqual({ has: false, rieul: false })
  })

  it('판단할 수 없으면 병기 형태를 쓴다', () => {
    expect(josa('', '을/를')).toBe('을(를)')
    expect(josa('🌱', '이/가')).toBe('🌱이(가)')
    expect(josa('🌱', '으로/로')).toBe('🌱(으)로')
  })

  it('모르는 조사는 오류', () => {
    expect(() => josa('책', '의')).toThrow()
  })
})
