<template>
    <header class="header" ref="headerRef" :class="{ 'header--scrolled': hasScrolled }">
        <div class="header__container">
            <!-- Brand & Logo -->
            <div class="header__brand">
                <RouterLink :to="{ name: 'main' }" class="header__logo">
                    <div class="header__logo-icon">
                        <!-- Book with leaf/garden motif -->
                        <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <g class="logo-book">
                                <rect x="8" y="10" width="24" height="20" rx="2" fill="currentColor" opacity="0.1"/>
                                <path d="M10 12C10 11.4477 10.4477 11 11 11H19V29H11C10.4477 29 10 28.5523 10 28V12Z" fill="currentColor" opacity="0.2"/>
                                <path d="M21 11H29C29.5523 11 30 11.4477 30 12V28C30 28.5523 29.5523 29 29 29H21V11Z" fill="currentColor" opacity="0.3"/>
                                <line x1="20" y1="11" x2="20" y2="29" stroke="currentColor" stroke-width="1" opacity="0.4"/>
                            </g>
                            <g class="logo-leaf">
                                <path d="M20 6C20 6 24 9 24 14C24 19 20 22 20 22C20 22 16 19 16 14C16 9 20 6 20 6Z" fill="currentColor"/>
                                <path d="M20 10V18" stroke="#fdfcf8" stroke-width="1.5" stroke-linecap="round"/>
                            </g>
                        </svg>
                    </div>
                    <div class="header__logo-text">
                        <span class="header__logo-title">Book the Garden</span>
                        <span class="header__logo-subtitle">Your Reading Sanctuary</span>
                    </div>
                </RouterLink>
            </div>

            <!-- Navigation -->
            <nav class="header__nav">
                <!-- <RouterLink :to="{ name: 'main' }" class="header__nav-link">
                    <span class="header__nav-icon">
                        <svg viewBox="0 0 20 20" fill="currentColor">
                            <path d="M10.707 2.293a1 1 0 00-1.414 0l-7 7a1 1 0 001.414 1.414L4 10.414V17a1 1 0 001 1h2a1 1 0 001-1v-2a1 1 0 011-1h2a1 1 0 011 1v2a1 1 0 001 1h2a1 1 0 001-1v-6.586l.293.293a1 1 0 001.414-1.414l-7-7z"/>
                        </svg>
                    </span>
                    Home
                </RouterLink> -->
                <RouterLink :to="{ name: 'category' }" class="header__nav-link">
                    <span class="header__nav-icon">
                        <svg viewBox="0 0 20 20" fill="currentColor">
                            <path d="M5 3a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2V5a2 2 0 00-2-2H5zM5 11a2 2 0 00-2 2v2a2 2 0 002 2h2a2 2 0 002-2v-2a2 2 0 00-2-2H5zM11 5a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V5zM11 13a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"/>
                        </svg>
                    </span>
                    카테고리
                </RouterLink>
                <!-- <RouterLink :to="{ name: 'bestseller' }" class="header__nav-link">
                    <span class="header__nav-icon">
                        <svg viewBox="0 0 20 20" fill="currentColor">
                            <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/>
                        </svg>
                    </span>
                    Bestsellers
                </RouterLink> -->
                <RouterLink :to="{ name: 'thread' }" class="header__nav-link">
                    <span class="header__nav-icon">
                        <svg viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M18 5v8a2 2 0 01-2 2h-5l-5 4v-4H4a2 2 0 01-2-2V5a2 2 0 012-2h12a2 2 0 012 2zM7 8H5v2h2V8zm2 0h2v2H9V8zm6 0h-2v2h2V8z" clip-rule="evenodd"/>
                        </svg>
                    </span>
                    커뮤니티
                </RouterLink>
            </nav>

            <!-- Search Bar -->
            <div class="header__search">
                <form @submit.prevent="search" class="header__search-form">
                    <span class="header__search-icon">
                        <svg viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8zM2 8a6 6 0 1110.89 3.476l4.817 4.817a1 1 0 01-1.414 1.414l-4.816-4.816A6 6 0 012 8z" clip-rule="evenodd"/>
                        </svg>
                    </span>
                    <input 
                        type="text" 
                        v-model.trim="searchText"
                        class="header__search-input" 
                        placeholder="검색어를 입력해주세요."
                    />
                    <button type="submit" class="header__search-submit">
                        <svg viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M10.293 3.293a1 1 0 011.414 0l6 6a1 1 0 010 1.414l-6 6a1 1 0 01-1.414-1.414L14.586 11H3a1 1 0 110-2h11.586l-4.293-4.293a1 1 0 010-1.414z" clip-rule="evenodd"/>
                        </svg>
                    </button>
                </form>
            </div>

            <!-- Actions -->
            <div class="header__actions">
                <!-- AI Recommendation Button -->
                <RouterLink :to="{ name: 'ai' }" class="header__ai-btn">
                    <span class="header__ai-icon">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                            <path d="M2 17l10 5 10-5"/>
                            <path d="M2 12l10 5 10-5"/>
                        </svg>
                    </span>
                    <span class="header__ai-text">AI 추천</span>
                </RouterLink>

                <!-- Bookmark Icon -->
                <button 
                    v-if="accountStore.isLogin"
                    class="header__bookmark-btn" 
                    @click="toggleBookmarks" 
                    title="My Bookmarks"
                >
                    <svg viewBox="0 0 20 20" fill="currentColor">
                        <path d="M5 4a2 2 0 012-2h6a2 2 0 012 2v14l-5-2.5L5 18V4z"/>
                    </svg>
                </button>

                <!-- Auth Buttons (Not Logged In) -->
                <template v-if="!accountStore.isLogin">
                    <RouterLink :to="{ name: 'signin' }" class="header__auth-btn header__auth-btn--signin">
                        로그인
                    </RouterLink>
                    <RouterLink :to="{ name: 'signup' }" class="header__auth-btn header__auth-btn--signup">
                        회원가입
                    </RouterLink>
                </template>

                <!-- User Profile (Logged In) -->
                <template v-else>
                    <div class="header__user-menu" @click="toggleUserMenu">
                        <div class="header__user-avatar">
                            <span class="header__user-initial">
                                {{ userStore.user?.username?.charAt(0).toUpperCase() }}
                            </span>
                        </div>
                        <span class="header__user-name">{{ userStore.user?.username }}</span>
                        <svg class="header__user-chevron" viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd"/>
                        </svg>
                        
                        <!-- User Dropdown -->
                        <div v-if="showUserMenu" class="header__user-dropdown">
                            <RouterLink :to="{ name: 'profile', params: { name: userStore.user?.username } }" class="header__dropdown-item">
                                <svg viewBox="0 0 20 20" fill="currentColor">
                                    <path fill-rule="evenodd" d="M10 9a3 3 0 100-6 3 3 0 000 6zm-7 9a7 7 0 1114 0H3z" clip-rule="evenodd"/>
                                </svg>
                                My Profile
                            </RouterLink>
                            <div class="header__dropdown-divider"></div>
                            <button @click="logOut" class="header__dropdown-item header__dropdown-item--danger">
                                <svg viewBox="0 0 20 20" fill="currentColor">
                                    <path fill-rule="evenodd" d="M3 3a1 1 0 00-1 1v12a1 1 0 102 0V4a1 1 0 00-1-1zm10.293 9.293a1 1 0 001.414 1.414l3-3a1 1 0 000-1.414l-3-3a1 1 0 10-1.414 1.414L14.586 9H7a1 1 0 100 2h7.586l-1.293 1.293z" clip-rule="evenodd"/>
                                </svg>
                                Logout
                            </button>
                        </div>
                    </div>
                </template>
            </div>
        </div>
    </header>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { useAccountStore } from '@/stores/accounts';
import { useUserStore } from '@/stores/user';
import { ref, watch, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';

const accountStore = useAccountStore()
const userStore = useUserStore()
const searchText = ref('')
const router = useRouter()
const headerRef = ref(null)
const hasScrolled = ref(false)
const showUserMenu = ref(false)

const handleScroll = () => {
    hasScrolled.value = window.scrollY > 10
}

const toggleUserMenu = () => {
    showUserMenu.value = !showUserMenu.value
}

const toggleBookmarks = () => {
    // Navigate to bookmarks page or show bookmarks dropdown
    router.push({ name: 'bookmarks' })
}

const handleClickOutside = (event) => {
    if (!event.target.closest('.header__user-menu')) {
        showUserMenu.value = false
    }
}

onMounted(() => {
    window.addEventListener('scroll', handleScroll)
    document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
    window.removeEventListener('scroll', handleScroll)
    document.removeEventListener('click', handleClickOutside)
})

const logOut = function () {
    accountStore.logOut()
    showUserMenu.value = false
}

const search = function () {
    if (searchText.value.trim() === '') {
        return
    }
    router.push({ name: 'search', query: { target: searchText.value } })
    searchText.value = ''
}

watch(
    () => accountStore.token,
    (newToken) => {
        if (newToken) {
            userStore.getUser()
        } else {
            userStore.user = null
        }
    },
    { immediate: true }
)
</script>

<style scoped>
/* ========================================
   Header - Book the Garden Design System
   ======================================== */

/* Root Variables */
.header {
    --color-garden-50: #f0f5f1;
    --color-garden-100: #dce8df;
    --color-garden-200: #b8d1be;
    --color-garden-300: #8fb89a;
    --color-garden-400: #6a9d78;
    --color-garden-500: #4a7c5a;
    --color-garden-600: #3d6a4b;
    --color-garden-700: #2f4f3a;
    --color-garden-800: #243d2d;
    --color-garden-900: #1a2c21;

    --color-warm-50: #fdfcf8;
    --color-warm-100: #f9f6ef;
    --color-warm-200: #f3ede0;
    --color-warm-300: #e8dcc6;
    --color-warm-400: #d4c4a8;
    --color-warm-500: #bfa882;

    --color-ai-start: #667eea;
    --color-ai-end: #764ba2;

    --shadow-soft: 0 2px 8px rgba(47, 79, 58, 0.06);
    --shadow-medium: 0 8px 20px rgba(47, 79, 58, 0.12);
    --shadow-ai: 0 8px 24px rgba(102, 126, 234, 0.3);

    --transition-smooth: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    --transition-fast: all 0.2s ease;
}

/* Header Base */
.header {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 100;
    background: rgba(253, 252, 248, 0.85);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid transparent;
    transition: var(--transition-smooth);
}

.header--scrolled {
    background: rgba(255, 255, 255, 0.95);
    border-bottom-color: rgba(47, 79, 58, 0.08);
    box-shadow: var(--shadow-soft);
}

.header__container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 0 40px;
    height: 72px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 32px;
}

/* Brand & Logo */
.header__brand {
    flex-shrink: 0;
}

.header__logo {
    display: flex;
    align-items: center;
    gap: 12px;
    text-decoration: none;
    transition: var(--transition-fast);
}

.header__logo:hover {
    transform: translateY(-1px);
}

.header__logo-icon {
    width: 40px;
    height: 40px;
    color: var(--color-garden-600);
    transition: var(--transition-fast);
}

.header__logo:hover .header__logo-icon {
    color: var(--color-garden-700);
}

.logo-book {
    transition: transform 0.3s ease;
}

.logo-leaf {
    transition: transform 0.3s ease;
}

.header__logo:hover .logo-leaf {
    transform: scale(1.1) translateY(-1px);
}

.header__logo-text {
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.header__logo-title {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 20px;
    font-weight: 700;
    color: var(--color-garden-800);
    letter-spacing: -0.02em;
    line-height: 1.1;
}

.header__logo-subtitle {
    font-size: 11px;
    font-weight: 500;
    color: var(--color-garden-500);
    letter-spacing: 0.025em;
    opacity: 0.8;
}

/* Navigation */
.header__nav {
    display: flex;
    align-items: center;
    gap: 4px;
}

.header__nav-link {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 10px 16px;
    font-size: 14px;
    font-weight: 500;
    color: var(--color-garden-700);
    text-decoration: none;
    border-radius: 10px;
    transition: var(--transition-fast);
    position: relative;
    overflow: hidden;
}

.header__nav-link::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: var(--color-garden-50);
    opacity: 0;
    transition: opacity var(--transition-fast);
    z-index: -1;
}

.header__nav-link:hover::before {
    opacity: 1;
}

.header__nav-link:hover {
    color: var(--color-garden-800);
    transform: translateY(-1px);
}

.header__nav-link.router-link-active {
    background: var(--color-garden-100);
    color: var(--color-garden-800);
    font-weight: 600;
}

.header__nav-icon {
    width: 16px;
    height: 16px;
    opacity: 0.7;
    transition: var(--transition-fast);
}

.header__nav-link:hover .header__nav-icon,
.header__nav-link.router-link-active .header__nav-icon {
    opacity: 1;
}

/* Search Bar */
.header__search {
    flex: 1;
    max-width: 420px;
}

.header__search-form {
    position: relative;
    display: flex;
    align-items: center;
}

.header__search-icon {
    position: absolute;
    left: 16px;
    width: 18px;
    height: 18px;
    color: var(--color-garden-400);
    pointer-events: none;
    transition: var(--transition-fast);
}

.header__search-input {
    width: 100%;
    height: 48px;
    padding: 0 52px 0 48px;
    font-size: 15px;
    color: var(--color-garden-800);
    background: var(--color-warm-50);
    border: 1.5px solid transparent;
    border-radius: 14px;
    outline: none;
    transition: var(--transition-fast);
    font-family: inherit;
}

.header__search-input:hover {
    background: #fff;
    border-color: var(--color-garden-200);
}

.header__search-input:focus {
    background: #fff;
    border-color: var(--color-garden-500);
    box-shadow: 0 0 0 4px var(--color-garden-50);
}

.header__search-input:focus + .header__search-icon {
    color: var(--color-garden-600);
}

.header__search-input::placeholder {
    color: var(--color-garden-400);
    font-weight: 400;
}

.header__search-submit {
    position: absolute;
    right: 6px;
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, var(--color-garden-600) 0%, var(--color-garden-700) 100%);
    color: #fff;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    transition: var(--transition-fast);
}

.header__search-submit:hover {
    transform: scale(1.05);
    background: linear-gradient(135deg, var(--color-garden-700) 0%, var(--color-garden-800) 100%);
}

.header__search-submit svg {
    width: 16px;
    height: 16px;
}

/* Actions */
.header__actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

/* AI Button */
.header__ai-btn {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 12px 18px;
    background: linear-gradient(135deg, var(--color-garden-600) 0%, var(--color-garden-700) 100%);
    color: #fff;
    font-size: 14px;
    font-weight: 600;
    text-decoration: none;
    border-radius: 12px;
    box-shadow: 0 8px 20px rgba(74, 124, 90, 0.3);
    transition: var(--transition-fast);
    position: relative;
    overflow: hidden;
}

.header__ai-btn::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s ease;
}

.header__ai-btn:hover::before {
    left: 100%;
}

.header__ai-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 32px rgba(74, 124, 90, 0.4);
}

.header__ai-icon {
    width: 18px;
    height: 18px;
}

/* Bookmark Button */
.header__bookmark-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    background: var(--color-warm-100);
    color: var(--color-garden-600);
    border: none;
    border-radius: 10px;
    cursor: pointer;
    transition: var(--transition-fast);
}

.header__bookmark-btn:hover {
    background: var(--color-garden-100);
    color: var(--color-garden-700);
    transform: translateY(-1px);
}

.header__bookmark-btn svg {
    width: 18px;
    height: 18px;
}

/* Auth Buttons */
.header__auth-btn {
    padding: 10px 18px;
    font-size: 14px;
    font-weight: 500;
    text-decoration: none;
    border-radius: 10px;
    transition: var(--transition-fast);
    border: none;
    cursor: pointer;
}

.header__auth-btn--signin {
    color: var(--color-garden-700);
    background: transparent;
    border: 1.5px solid var(--color-garden-300);
}

.header__auth-btn--signin:hover {
    background: var(--color-garden-50);
    border-color: var(--color-garden-500);
    color: var(--color-garden-800);
}

.header__auth-btn--signup {
    background: linear-gradient(135deg, var(--color-garden-600) 0%, var(--color-garden-700) 100%);
    color: #fff;
    border: 1.5px solid transparent;
    box-shadow: 0 4px 12px rgba(47, 79, 58, 0.2);
}

.header__auth-btn--signup:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 16px rgba(47, 79, 58, 0.3);
}

/* User Menu */
.header__user-menu {
    position: relative;
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 6px 12px 6px 6px;
    background: var(--color-warm-100);
    border-radius: 100px;
    cursor: pointer;
    transition: var(--transition-fast);
}

.header__user-menu:hover {
    background: var(--color-garden-100);
}

.header__user-avatar {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: linear-gradient(135deg, var(--color-garden-600) 0%, var(--color-garden-700) 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}

.header__user-initial {
    font-size: 14px;
    font-weight: 600;
    color: #fff;
}

.header__user-name {
    font-size: 14px;
    font-weight: 500;
    color: var(--color-garden-800);
    max-width: 100px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.header__user-chevron {
    width: 16px;
    height: 16px;
    color: var(--color-garden-500);
    transition: transform var(--transition-fast);
}

.header__user-menu:hover .header__user-chevron {
    transform: rotate(180deg);
}

/* User Dropdown */
.header__user-dropdown {
    position: absolute;
    top: calc(100% + 8px);
    right: 0;
    min-width: 200px;
    padding: 8px;
    background: #fff;
    border-radius: 16px;
    box-shadow: var(--shadow-medium);
    border: 1px solid var(--color-garden-100);
    animation: fadeInUp 0.2s ease;
    z-index: 10;
}

.header__dropdown-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    width: 100%;
    font-size: 14px;
    color: var(--color-garden-700);
    background: transparent;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    text-decoration: none;
    text-align: left;
    transition: var(--transition-fast);
}

.header__dropdown-item:hover {
    background: var(--color-garden-50);
    color: var(--color-garden-800);
}

.header__dropdown-item svg {
    width: 18px;
    height: 18px;
    opacity: 0.6;
}

.header__dropdown-item--danger {
    color: #dc2626;
}

.header__dropdown-item--danger:hover {
    background: rgba(220, 38, 38, 0.08);
    color: #b91c1c;
}

.header__dropdown-divider {
    height: 1px;
    margin: 8px 0;
    background: var(--color-garden-100);
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(8px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Responsive Design */
@media (max-width: 1200px) {
    .header__nav {
        display: none;
    }
    
    .header__search {
        flex: 1;
        max-width: none;
    }
}

@media (max-width: 768px) {
    .header__container {
        padding: 0 20px;
        gap: 16px;
    }
    
    .header__logo-text {
        display: none;
    }
    
    .header__ai-text {
        display: none;
    }
    
    .header__user-name {
        display: none;
    }
    
    .header__bookmark-btn {
        width: 36px;
        height: 36px;
    }
    
    .header__search-input {
        font-size: 14px;
        height: 44px;
    }
}

@media (max-width: 640px) {
    .header__search-input::placeholder {
        content: 'Search...';
    }
    
    .header__auth-btn {
        padding: 8px 14px;
        font-size: 13px;
    }
}
</style>