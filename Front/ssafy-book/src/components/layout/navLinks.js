/** 헤더·모바일 내비가 공유하는 주요 메뉴. match 는 현재 경로가 이 메뉴에 속하는지 판단한다. */
export const NAV_LINKS = [
  { label: '홈', icon: 'home', to: { name: 'home' }, match: (path) => path === '/' },
  {
    label: '도서 둘러보기',
    icon: 'book',
    to: { name: 'books' },
    match: (path) => path.startsWith('/books'),
  },
  {
    label: '커뮤니티',
    icon: 'comment',
    to: { name: 'threads' },
    match: (path) => path.startsWith('/threads'),
  },
  {
    label: 'AI 추천',
    icon: 'sparkles',
    to: { name: 'ai' },
    match: (path) => path.startsWith('/ai'),
  },
  {
    label: '랭킹',
    icon: 'trophy',
    to: { name: 'ranking' },
    match: (path) => path.startsWith('/ranking'),
  },
]
