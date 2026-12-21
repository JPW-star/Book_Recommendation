/** 모달·드로어가 공유하는 DOM 헬퍼(포커스 가능한 요소, 스크롤 잠금, 열린 레이어 스택). */

const FOCUSABLE = [
  'a[href]',
  'area[href]',
  'button:not([disabled])',
  'input:not([disabled]):not([type="hidden"])',
  'select:not([disabled])',
  'textarea:not([disabled])',
  'iframe',
  '[tabindex]:not([tabindex="-1"])',
  '[contenteditable="true"]',
].join(',')

/** @param {HTMLElement|null} root @returns {HTMLElement[]} */
export function getFocusableElements(root) {
  if (!root) return []
  return Array.from(root.querySelectorAll(FOCUSABLE)).filter(
    (el) => !el.closest('[hidden], [inert], [aria-hidden="true"]'),
  )
}

let lockCount = 0

/** 배경 스크롤을 잠근다. 중첩 호출을 센다. */
export function lockScroll() {
  lockCount += 1
  if (lockCount === 1) {
    const scrollbar = window.innerWidth - document.documentElement.clientWidth
    document.documentElement.style.setProperty('--scrollbar-gap', `${Math.max(0, scrollbar)}px`)
    document.documentElement.classList.add('is-scroll-locked')
  }
}

export function unlockScroll() {
  lockCount = Math.max(0, lockCount - 1)
  if (lockCount === 0) {
    document.documentElement.classList.remove('is-scroll-locked')
    document.documentElement.style.removeProperty('--scrollbar-gap')
  }
}

/** 열린 레이어(모달) 스택. Esc·포커스 트랩은 맨 위 레이어만 처리한다. */
const layers = []

export const layerStack = {
  push(id) {
    layers.push(id)
  },
  remove(id) {
    const index = layers.lastIndexOf(id)
    if (index !== -1) layers.splice(index, 1)
  },
  isTop(id) {
    return layers[layers.length - 1] === id
  },
}
