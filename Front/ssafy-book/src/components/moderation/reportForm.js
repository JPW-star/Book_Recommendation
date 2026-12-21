/** 신고 폼의 순수 로직(검증·요청 본문). ReportModal 과 테스트가 함께 쓴다. (명세 §4.7) */
import { LIMITS, REPORT_REASONS } from '@/utils/constants'

const REASON_VALUES = new Set(REPORT_REASONS.map((r) => r.value))

/** @param {string} value @returns {string} 사유 라벨(모르면 값 그대로) */
export function getReasonLabel(value) {
  return REPORT_REASONS.find((r) => r.value === value)?.label ?? value ?? ''
}

/**
 * @param {{reason:string|null, detail:string}} form
 * @returns {{reason?:string, detail?:string}} 비어 있으면 통과
 */
export function validateReport(form) {
  const errors = {}
  if (!form.reason || !REASON_VALUES.has(form.reason)) errors.reason = '신고 사유를 선택해 주세요.'
  if (Array.from(form.detail ?? '').length > LIMITS.REPORT_DETAIL_MAX) {
    errors.detail = `자세한 내용은 ${LIMITS.REPORT_DETAIL_MAX}자 이내로 입력해 주세요.`
  }
  return errors
}

/**
 * POST /reports/ 본문. detail 은 공백을 정리하고 비어 있으면 뺀다.
 * @param {{targetType:'thread'|'comment', targetId:number}} target
 * @param {{reason:string, detail:string}} form
 */
export function buildReportPayload({ targetType, targetId }, form) {
  const detail = (form.detail ?? '').trim()
  return {
    target_type: targetType,
    target_id: targetId,
    reason: form.reason,
    ...(detail ? { detail } : {}),
  }
}

/** 신고 대상 이름(토스트 문구용) */
export const targetNoun = (targetType) => (targetType === 'comment' ? '댓글' : '글')
