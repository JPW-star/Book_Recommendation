<template>
    <section class="hero">
        <!-- Background Elements - 바깥으로 이동 -->
        <div class="hero__bg-elements">
            <div class="hero__bg-circle hero__bg-circle--1"></div>
            <div class="hero__bg-circle hero__bg-circle--2"></div>
            <div class="hero__bg-leaves">
                <svg class="hero__leaf hero__leaf--1" viewBox="0 0 60 60" fill="none">
                    <path d="M30 10C30 10 40 18 40 30C40 42 30 50 30 50C30 50 20 42 20 30C20 18 30 10 30 10Z"
                        fill="currentColor" opacity="0.1" />
                </svg>
                <svg class="hero__leaf hero__leaf--2" viewBox="0 0 40 40" fill="none">
                    <path d="M20 5C20 5 28 11 28 20C28 29 20 35 20 35C20 35 12 29 12 20C12 11 20 5 20 5Z"
                        fill="currentColor" opacity="0.08" />
                </svg>
                <svg class="hero__leaf hero__leaf--3" viewBox="0 0 50 50" fill="none">
                    <path d="M25 8C25 8 35 15 35 25C35 35 25 42 25 42C25 42 15 35 15 25C15 15 25 8 25 8Z"
                        fill="currentColor" opacity="0.06" />
                </svg>
            </div>
        </div>
        
        <div class="hero__container">
            <div class="hero__content">
                <!-- Main Heading -->
                <div class="hero__header">
                    <h1 class="hero__title">
                        읽을수록 성장하는 <br>
                        <span class="hero__title-highlight">독서 정원</span>
                    </h1>
                    <p class="hero__subtitle">
                        한 권의 책, 하나의 기록이 성장이 됩니다.
                        <br>
                        독서 활동으로 뱃지를 모으고, 나만의 랭킹을 만들어보세요.
                    </p>
                </div>

                <!-- Actions -->
                <div class="hero__actions">
                    <div class="hero__cta-group">
                        <RouterLink :to="{ name: 'ai' }" class="hero__cta hero__cta--primary">
                            <span class="hero__cta-icon">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M12 2L2 7l10 5 10-5-10-5z" />
                                    <path d="M2 17l10 5 10-5" />
                                    <path d="M2 12l10 5 10-5" />
                                </svg>
                            </span>
                            <span class="hero__cta-text">AI 추천 바로가기</span>
                        </RouterLink>

                        <RouterLink :to="{ name: 'category' }" class="hero__cta hero__cta--secondary">
                            <span class="hero__cta-icon">
                                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <rect x="3" y="3" width="7" height="7" />
                                    <rect x="14" y="3" width="7" height="7" />
                                    <rect x="14" y="14" width="7" height="7" />
                                    <rect x="3" y="14" width="7" height="7" />
                                </svg>
                            </span>
                            <span class="hero__cta-text">Browse Categories</span>
                        </RouterLink>
                    </div>
                </div>

                <!-- Features -->
                <div class="hero__features">
                    <div class="hero__feature">
                        <div class="hero__feature-bg"></div>
                        <div class="hero__feature-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M9 11H1v3h8v3l3-4-3-4v2z" />
                                <path d="M22 12c0 5.523-4.477 10-10 10s-10-4.477-10-10S6.477 2 12 2s10 4.477 10 10z" />
                            </svg>
                        </div>
                        <div class="hero__feature-content">
                            <h3 class="hero__feature-title">AI 맞춤형 큐레이션</h3>
                            <p class="hero__feature-text">나의 독서 취향을 분석해 취향 저격 도서를 추천해 드립니다.</p>
                        </div>
                    </div>

                    <div class="hero__feature">
                        <div class="hero__feature-bg"></div>
                        <div class="hero__feature-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                                <circle cx="9" cy="7" r="4" />
                                <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
                                <path d="M16 3.13a4 4 0 0 1 0 7.75" />
                            </svg>
                        </div>
                        <div class="hero__feature-content">
                            <h3 class="hero__feature-title">함께 읽는 즐거움</h3>
                            <p class="hero__feature-text">같은 책을 읽은 사람들과 스레드로 소통하며 생각을 나눠보세요.</p>
                        </div>
                    </div>

                    <div class="hero__feature">
                        <div class="hero__feature-bg"></div>
                        <div class="hero__feature-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path
                                    d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.29 1.51 4.04 3 5.5Z" />
                                <path d="M12 5L8 21l4-7 4 7-4-16" />
                            </svg>
                        </div>
                        <div class="hero__feature-content">
                            <h3 class="hero__feature-title">나만의 독서 정원</h3>
                            <p class="hero__feature-text">인상 깊은 구절과 서평을 기록하여 나만의 서재를 가꿔보세요.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Visual Elements -->
            <div class="hero__visual">
                <div class="hero__books">
                    <!-- Real book cards -->
                    <div v-for="(book, index) in top3Books" :key="book.id"
                        :class="`hero__book-card hero__book-card--${index + 1}`"
                        @click="$router.push({ name: 'bookDetail', params: { id: book.id } })">
                        <div class="hero__book-cover">
                            <img :src="book.cover" :alt="book.title" />
                            <div class="hero__book-overlay">
                                <div class="hero__book-overlay-content">
                                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                        <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                                        <circle cx="12" cy="12" r="3" />
                                    </svg>
                                    <span>View Details</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Background abstract books (fewer) -->
                    <div class="hero__bg-book hero__bg-book--1">
                        <div class="hero__bg-book-spine"></div>
                        <div class="hero__bg-book-pages"></div>
                    </div>
                    <div class="hero__bg-book hero__bg-book--2">
                        <div class="hero__bg-book-spine"></div>
                        <div class="hero__bg-book-pages"></div>
                    </div>
                    <div class="hero__bg-book hero__bg-book--3">
                        <div class="hero__bg-book-spine"></div>
                        <div class="hero__bg-book-pages"></div>
                    </div>
                </div>

                <!-- Floating elements -->
                <div class="hero__floating-elements">
                    <div class="hero__floating-element hero__floating-element--1">✨</div>
                    <div class="hero__floating-element hero__floating-element--2">🌸</div>
                    <div class="hero__floating-element hero__floating-element--3">🌿</div>
                    <div class="hero__floating-element hero__floating-element--4">☘️</div>
                    <div class="hero__floating-element hero__floating-element--5">🌼</div>
                </div>
            </div>
        </div>
    </section>
</template>

<script setup>
import { RouterLink } from 'vue-router';
import { useBookStore } from '@/stores/book';
import { onMounted, computed } from 'vue';

const bookStore = useBookStore();

onMounted(() => {
    bookStore.getTopBooks()
})

const top3Books = computed(() => {
    return bookStore.topBooks.slice(0, 3);
})
</script>

<style scoped>
/* ========================================
   Hero Section - Book the Garden
   ======================================== */

/* Design Variables */
.hero {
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

    --shadow-soft: 0 4px 20px rgba(47, 79, 58, 0.08);
    --shadow-medium: 0 8px 32px rgba(47, 79, 58, 0.12);
    --shadow-strong: 0 16px 48px rgba(47, 79, 58, 0.15);

    --gradient-garden: linear-gradient(135deg, var(--color-garden-600) 0%, var(--color-garden-700) 100%);
    --gradient-warm: linear-gradient(135deg, var(--color-warm-50) 0%, var(--color-warm-200) 100%);

    --transition-smooth: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
    --transition-gentle: all 0.4s cubic-bezier(0.23, 1, 0.320, 1);
}

/* Main Hero Container */
.hero {
    position: relative;
    min-height: 100vh;
    background: var(--gradient-warm);
    overflow: hidden;
    display: flex;
    align-items: center;
    padding-top: 80px;
    /* Account for fixed header */
}

.hero__container {
    max-width: 1440px;
    margin: 0 auto;
    padding: 80px 0px;
    position: relative;
    z-index: 5;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 80px;
    align-items: center;
}

/* Background Elements */
.hero__bg-elements {
    position: absolute;
    inset: 0;
    overflow: hidden;
    z-index: 1;
}

.hero__bg-circle {
    position: absolute;
    border-radius: 50%;
    background: var(--color-garden-100);
    opacity: 0.6;
}

.hero__bg-circle--1 {
    width: 300px;
    height: 300px;
    top: 10%;
    right: -5%;
    animation: float 6s ease-in-out infinite;
}

.hero__bg-circle--2 {
    width: 200px;
    height: 200px;
    bottom: 20%;
    left: -10%;
    animation: float 8s ease-in-out infinite reverse;
}

.hero__bg-leaves {
    position: absolute;
    inset: 0;
}

.hero__leaf {
    position: absolute;
    color: var(--color-garden-400);
    animation: sway 4s ease-in-out infinite;
}

.hero__leaf--1 {
    width: 60px;
    height: 60px;
    top: 20%;
    left: 15%;
    animation-delay: -1s;
}

.hero__leaf--2 {
    width: 40px;
    height: 40px;
    top: 60%;
    right: 20%;
    animation-delay: -3s;
}

.hero__leaf--3 {
    width: 50px;
    height: 50px;
    bottom: 30%;
    left: 70%;
    animation-delay: -2s;
}

/* Content Section */
.hero__content {
    display: flex;
    flex-direction: column;
    gap: 48px;
    position: relative;
    z-index: 10;
}

.hero__header {
    text-align: left;
}

.hero__title {
    font-family: 'Playfair Display', Georgia, serif;
    font-size: clamp(2.5rem, 5vw, 4rem);
    font-weight: 700;
    line-height: 1.1;
    color: var(--color-garden-900);
    margin-bottom: 24px;
    letter-spacing: -0.02em;
}

.hero__title-highlight {
    color: var(--color-garden-600);
    position: relative;
}

.hero__title-highlight::after {
    content: '';
    position: absolute;
    bottom: 4px;
    left: 0;
    right: 0;
    height: 3px;
    background: var(--color-garden-200);
    opacity: 0.6;
    z-index: -1;
}

.hero__subtitle {
    font-size: 1.25rem;
    line-height: 1.6;
    color: var(--color-garden-700);
    max-width: 540px;
    font-weight: 400;
    opacity: 0.9;
}

/* Search & Actions */
.hero__actions {
    display: flex;
    flex-direction: column;
    gap: 24px;
}

/* CTA Buttons */
.hero__cta-group {
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
}

.hero__cta {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 16px 24px;
    font-size: 15px;
    font-weight: 600;
    text-decoration: none;
    border-radius: 12px;
    transition: var(--transition-smooth);
    position: relative;
    overflow: hidden;
    z-index: 15;
}

.hero__cta--primary {
    background: var(--gradient-garden);
    color: white;
    box-shadow: var(--shadow-medium);
}

.hero__cta--primary:hover {
    transform: translateY(-3px);
    box-shadow: var(--shadow-strong);
}

.hero__cta--secondary {
    background: rgba(255, 255, 255, 0.8);
    color: var(--color-garden-700);
    border: 2px solid var(--color-garden-200);
    backdrop-filter: blur(10px);
}

.hero__cta--secondary:hover {
    background: rgba(255, 255, 255, 0.95);
    border-color: var(--color-garden-400);
    transform: translateY(-2px);
}

.hero__cta-icon {
    width: 20px;
    height: 20px;
    flex-shrink: 0;
}

.hero__cta-badge {
    background: rgba(255, 255, 255, 0.25);
    color: white;
    padding: 4px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* Features */
.hero__features {
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-top: 32px;
}

.hero__feature {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 16px 20px;
    position: relative;
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.4);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.6);
    transition: var(--transition-smooth);
    overflow: hidden;
    cursor: default;
}

.hero__feature:hover {
    background: rgba(255, 255, 255, 0.7);
    transform: translateX(8px);
    box-shadow: var(--shadow-soft);
    border-color: rgba(255, 255, 255, 0.9);
}

.hero__feature-icon {
    width: 44px;
    height: 44px;
    background: white;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--color-garden-600);
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(47, 79, 58, 0.06);
    transition: var(--transition-smooth);
}

.hero__feature:hover .hero__feature-icon {
    background: var(--color-garden-600);
    color: white;
    transform: scale(1.1) rotate(-5deg);
}

.hero__feature-icon svg {
    width: 22px;
    height: 22px;
}

.hero__feature-content {
    flex: 1;
}

.hero__feature-title {
    font-size: 16px;
    font-weight: 700;
    color: var(--color-garden-900);
    margin-bottom: 2px;
    letter-spacing: -0.01em;
}

.hero__feature-text {
    font-size: 14px;
    color: var(--color-garden-700);
    line-height: 1.4;
    opacity: 0.85;
    font-weight: 500;
}

/* Visual Elements */
.hero__visual {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 500px;
}

.hero__books {
    position: relative;
    width: 500px;
    height: 500px;
}

/* Real Book Cards */
.hero__book-card {
    position: absolute;
    width: 140px;
    height: 200px;
    background: white;
    border-radius: 12px;
    box-shadow: var(--shadow-medium);
    transition: var(--transition-gentle);
    cursor: pointer;
    animation: cardFloat 4s ease-in-out infinite;
    overflow: hidden;
}

.hero__book-card:hover {
    transform: translateY(-8px) scale(1.05) !important;
    box-shadow: var(--shadow-strong);
    z-index: 10;
}

.hero__book-card--1 {
    top: 5%;
    left: 5%;
    animation-delay: 0s;
    z-index: 3;
}

.hero__book-card--2 {
    top: 60%;
    left: 35%;
    animation-delay: -1.3s;
    z-index: 2;
}

.hero__book-card--3 {
    top: 15%;
    right: 8%;
    animation-delay: -2.6s;
    z-index: 3;
}

.hero__book-cover {
    width: 100%;
    height: 100%;
    border-radius: 12px;
    overflow: hidden;
    position: relative;
}

.hero__book-cover img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
    background: white;
    transition: var(--transition-smooth);
}

.hero__book-card:hover .hero__book-cover img {
    transform: scale(1.02);
}

/* Book Hover Overlay */
.hero__book-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(47, 79, 58, 0.9);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    visibility: hidden;
    transition: var(--transition-smooth);
    border-radius: 12px;
}

.hero__book-card:hover .hero__book-overlay {
    opacity: 1;
    visibility: visible;
}

.hero__book-overlay-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
    color: white;
    text-align: center;
}

.hero__book-overlay-content svg {
    width: 24px;
    height: 24px;
}

.hero__book-overlay-content span {
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.5px;
}

/* Background Abstract Books */
.hero__bg-book {
    position: absolute;
    width: 35px;
    height: 50px;
    border-radius: 4px 6px 6px 4px;
    box-shadow: var(--shadow-soft);
    transition: var(--transition-gentle);
    animation: bookFloat 3s ease-in-out infinite;
    opacity: 0.3;
}

.hero__bg-book--1 {
    top: 85%;
    left: 10%;
    animation-delay: -0.5s;
    background: linear-gradient(135deg, var(--color-garden-300) 0%, var(--color-garden-400) 100%);
}

.hero__bg-book--2 {
    top: 60%;
    right: 15%;
    animation-delay: -2s;
    background: linear-gradient(135deg, var(--color-warm-400) 0%, var(--color-warm-500) 100%);
}

.hero__bg-book--3 {
    top: 0%;
    left: 2%;
    animation-delay: -2s;
    background: linear-gradient(135deg, var(--color-warm-500) 0%, var(--color-warm-100) 100%);
}

.hero__bg-book-spine {
    width: 6px;
    height: 100%;
    background: rgba(0, 0, 0, 0.15);
    border-radius: 0 3px 3px 0;
    position: absolute;
    right: 0;
}

.hero__bg-book-pages {
    width: calc(100% - 6px);
    height: calc(100% - 3px);
    background: rgba(255, 255, 255, 0.9);
    margin: 1.5px;
    border-radius: 2px;
}

/* Floating Elements */
.hero__floating-elements {
    position: absolute;
    inset: 0;
}

.hero__floating-element {
    position: absolute;
    font-size: 24px;
    animation: float 4s ease-in-out infinite;
    z-index: 5;
}

.hero__floating-element--1 {
    top: 0%;
    right: 25%;
    animation-delay: -1s;
}

.hero__floating-element--2 {
    bottom: 15%;
    left: 25%;
    animation-delay: -2s;
}

.hero__floating-element--3 {
    top: 75%;
    right: 5%;
    animation-delay: -3s;
}

.hero__floating-element--4 {
    top: 8%;
    left: 0%;
    animation-delay: -1.5s;
    font-size: 20px;
}

.hero__floating-element--5 {
    top: 12%;
    right: 45%;
    animation-delay: -2.5s;
    font-size: 18px;
}

/* Animations */
@keyframes float {

    0%,
    100% {
        transform: translateY(0px);
    }

    50% {
        transform: translateY(-20px);
    }
}

@keyframes sway {

    0%,
    100% {
        transform: rotate(0deg);
    }

    25% {
        transform: rotate(3deg);
    }

    75% {
        transform: rotate(-3deg);
    }
}

@keyframes bookFloat {

    0%,
    100% {
        transform: translateY(0px) rotate(0deg);
    }

    33% {
        transform: translateY(-8px) rotate(1deg);
    }

    66% {
        transform: translateY(-4px) rotate(-1deg);
    }
}

@keyframes cardFloat {

    0%,
    100% {
        transform: translateY(0px);
    }

    50% {
        transform: translateY(-12px);
    }
}

/* Responsive Design */
@media (max-width: 1200px) {
    .hero__container {
        grid-template-columns: 1fr;
        gap: 60px;
        text-align: center;
    }

    .hero__visual {
        order: -1;
        min-height: 300px;
    }

    .hero__books {
        width: 350px;
        height: 400px;
    }

    .hero__book-card {
        width: 120px;
        height: 170px;
    }
}

@media (max-width: 768px) {
    .hero {
        min-height: auto;
    }

    .hero__container {
        padding: 40px 20px;
        gap: 40px;
    }

    .hero__title {
        font-size: 2.5rem;
    }

    .hero__subtitle {
        font-size: 1.1rem;
    }

    .hero__cta-group {
        flex-direction: column;
        align-items: stretch;
    }

    .hero__features {
        margin-top: 24px;
    }
}

@media (max-width: 480px) {
    .hero__container {
        padding: 20px 16px;
    }

    .hero__title {
        font-size: 2rem;
    }

    .hero__cta {
        padding: 14px 20px;
        font-size: 14px;
    }

    .hero__feature {
        padding: 12px 0;
    }
}
</style>