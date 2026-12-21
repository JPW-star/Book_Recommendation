/**
 * 한국어 조사 고르기. 앞 단어의 마지막 글자에 받침이 있는지 보고 '을/를', '이/가' 중 맞는 쪽을 붙인다.
 * "이 스레드을(를)" 같은 자리표시 대신 쓴다.
 *
 * - '으로/로': 받침이 없거나 받침이 ㄹ 이면 '로'(예: 서울로, 책으로).
 * - 한글이 아닌 끝 글자: 숫자는 읽는 소리로, 영문은 자주 쓰는 발음 규칙으로 판단한다(완벽하지 않다).
 *
 * @example josa('스레드', '을/를') // '스레드를'
 * @example josa('댓글', '이/가') // '댓글이'
 */

/** 받침 있는 형태 / 받침 없는 형태 */
const PAIRS = {
  '을/를': ['을', '를'],
  을를: ['을', '를'],
  '이/가': ['이', '가'],
  이가: ['이', '가'],
  '은/는': ['은', '는'],
  은는: ['은', '는'],
  '과/와': ['과', '와'],
  과와: ['과', '와'],
  '아/야': ['아', '야'],
  '이나/나': ['이나', '나'],
  '이랑/랑': ['이랑', '랑'],
  '으로/로': ['으로', '로'],
  '(으)로': ['으로', '로'],
}

const HANGUL_START = 0xac00
const HANGUL_END = 0xd7a3
const RIEUL = 8 // 종성 ㄹ 인덱스

/** 숫자 끝자리를 읽었을 때의 받침: 0(영) 1(일) 3(삼) 6(육) 7(칠) 8(팔) 은 받침, 2 4 5 9 는 없음 */
const DIGIT_FINAL = {
  0: 'ㅇ',
  1: 'ㄹ',
  2: null,
  3: 'ㅁ',
  4: null,
  5: null,
  6: 'ㄱ',
  7: 'ㄹ',
  8: 'ㄹ',
  9: null,
}

/**
 * 끝 글자의 받침 정보.
 * @param {string} word
 * @returns {{has:boolean, rieul:boolean}|null} 알 수 없으면 null
 */
export function finalConsonant(word) {
  const text = String(word ?? '')
    .trim()
    .replace(/[\s"'”’)\]}>.,!?…·]+$/u, '')
  if (!text) return null
  const ch = text[text.length - 1]
  const code = ch.charCodeAt(0)
  if (code >= HANGUL_START && code <= HANGUL_END) {
    const jong = (code - HANGUL_START) % 28
    return { has: jong !== 0, rieul: jong === RIEUL }
  }
  if (/[0-9]/.test(ch)) {
    const final = DIGIT_FINAL[ch]
    return { has: final !== null, rieul: final === 'ㄹ' }
  }
  if (/[a-z]/i.test(ch)) {
    const lower = text.toLowerCase()
    if (/[lr]$/.test(lower)) return { has: true, rieul: true }
    if (/(?:[mn]|ng|[bkp]|ck)$/.test(lower)) return { has: true, rieul: false }
    return { has: false, rieul: false }
  }
  return null
}

/**
 * 단어에 맞는 조사를 붙여 돌려준다. 받침을 알 수 없으면 '을(를)' 같은 병기 형태를 붙인다.
 * @param {string|number} word
 * @param {keyof typeof PAIRS} particle  예: '을/를', '이/가', '은/는', '과/와', '으로/로'
 * @returns {string}
 */
export function josa(word, particle) {
  const pair = PAIRS[particle]
  if (!pair) throw new Error(`지원하지 않는 조사입니다: ${particle}`)
  const [withFinal, withoutFinal] = pair
  const text = String(word ?? '')
  const info = finalConsonant(text)
  if (!info) return withFinal === '으로' ? `${text}(으)로` : `${text}${withFinal}(${withoutFinal})`
  if (withFinal === '으로') return `${text}${info.has && !info.rieul ? '으로' : '로'}`
  return `${text}${info.has ? withFinal : withoutFinal}`
}
