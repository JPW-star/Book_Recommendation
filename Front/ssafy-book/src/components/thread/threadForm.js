/**
 * 스레드 작성/수정 폼의 순수 로직(초기값, 검증, 요청 본문). 화면(ThreadFormView)과 테스트가 함께 쓴다.
 */
import { LIMITS } from '@/utils/constants'

/** @typedef {{title:string, content:string, readDate:string}} ThreadFormState */

const charLength = (text) => Array.from(String(text ?? '')).length

/** @returns {ThreadFormState} */
export function createEmptyForm() {
  return { title: '', content: '', readDate: '' }
}

/** ThreadDetail → 폼 상태 @returns {ThreadFormState} */
export function formFromThread(thread) {
  return {
    title: thread?.title ?? '',
    content: thread?.content ?? '',
    readDate: thread?.read_date ?? '',
  }
}

/** 두 폼 상태가 같은지(작성 중 이탈 확인용). */
export function isSameForm(a, b) {
  return a.title === b.title && a.content === b.content && (a.readDate || '') === (b.readDate || '')
}

/** 오늘 날짜(브라우저 로컬) 'YYYY-MM-DD' — 읽은 날의 max 값. */
export function todayISO(now = new Date()) {
  const pad = (n) => String(n).padStart(2, '0')
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`
}

/**
 * 클라이언트 검증. 서버도 같은 규칙으로 검증한다.
 * @param {ThreadFormState} form
 * @param {{today?:string}} [options]
 * @returns {Record<string,string>} 필드 이름(API 필드명)별 메시지. 비어 있으면 통과.
 */
export function validateThreadForm(form, { today = todayISO() } = {}) {
  const errors = {}
  const title = form.title.trim()
  if (!title) errors.title = '제목을 입력해 주세요.'
  else if (charLength(title) > LIMITS.THREAD_TITLE_MAX) {
    errors.title = `제목은 ${LIMITS.THREAD_TITLE_MAX}자 이내로 입력해 주세요.`
  }
  if (!form.content.trim()) errors.content = '내용을 입력해 주세요.'
  if (form.readDate) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(form.readDate))
      errors.read_date = '날짜 형식이 올바르지 않아요.'
    else if (form.readDate > today) errors.read_date = '읽은 날은 오늘 이후로 정할 수 없어요.'
  }
  return errors
}

/**
 * API 요청 본문. 작성은 POST /threads/ {book, title, content, read_date},
 * 수정은 PATCH /threads/{id}/ {title, content, read_date} (book 은 바꿀 수 없다).
 * read_date 는 비어 있으면 null 로 보낸다(수정 시 지우기 위해서도 필요).
 *
 * @param {ThreadFormState} form
 * @param {{mode:'create'|'edit', bookId?:number|null}} options
 */
export function buildThreadPayload(form, { mode, bookId = null }) {
  const payload = {
    title: form.title.trim(),
    content: form.content.trim(),
    read_date: form.readDate || null,
  }
  return mode === 'create' ? { book: bookId, ...payload } : payload
}
