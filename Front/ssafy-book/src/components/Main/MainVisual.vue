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
                            <span class="hero__cta-text">카테고리 보기</span>
                        </RouterLink>
                    </div>
                </div>

                <!-- Features -->
                <div class="hero__features">
                    <div class="hero__feature">
                        <div class="hero__feature-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M9 11H1v3h8v3l3-4-3-4v2z" />
                                <path d="M22 12c0 5.523-4.477 10-10 10s-10-4.477-10-10S6.477 2 12 2s10 4.477 10 10z" />
                            </svg>
                        </div>
                        <div class="hero__feature-content">
                            <h3 class="hero__feature-title">AI 맞춤 큐레이션</h3>
                            <p class="hero__feature-text">독서 기록과 취향을 분석하여 당신에게 꼭 맞는 책을 추천해 드립니다.</p>
                        </div>
                    </div>

                    <div class="hero__feature">
                        <div class="hero__feature-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
                                <circle cx="9" cy="7" r="4" />
                                <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
                                <path d="M16 3.13a4 4 0 0 1 0 7.75" />
                            </svg>
                        </div>
                        <div class="hero__feature-content">
                            <h3 class="hero__feature-title">독서 커뮤니티</h3>
                            <p class="hero__feature-text">다른 독자들과 소통하며 다양한 생각과 새로운 책을 발견해 보세요.</p>
                        </div>
                    </div>

                    <div class="hero__feature">
                        <div class="hero__feature-icon">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path
                                    d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.29 1.51 4.04 3 5.5Z" />
                                <path d="M12 5L8 21l4-7 4 7-4-16" />
                            </svg>
                        </div>
                        <div class="hero__feature-content">
                            <h3 class="hero__feature-title">나만의 서재</h3>
                            <p class="hero__feature-text">북마크와 컬렉션 기능을 통해 나만의 독서 정원을 아름답게 가꾸어 보세요.</p>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Visual Elements -->
            <div class="hero__visual">
                <div class="hero__light-rays"></div>

                <div class="hero__books">
                    <!-- Real book cards with Glassmorphism tags -->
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
                                    <span>상세 보기</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Enhanced Floating Elements (Particles & Leaves) -->
                    <div class="hero__particles">
                        <div v-for="n in 12" :key="n" :class="`hero__particle hero__particle--${n}`"></div>
                    </div>

                    <div class="hero__floating-ornaments">
                        <svg class="hero__ornament hero__ornament--1" viewBox="0 0 24 24" fill="currentColor">
                            <path
                                d="M17,8C8,10 5.9,16.17 3.82,21.34L5.71,22L6.66,19.7C7.14,19.87 7.64,20 8,20C19,20 22,3 22,3C21,5 14,5.25 9,6.25C4,7.25 2,11.5 2,13.5C2,15.5 3.75,17.25 3.75,17.25C7,11 11,8.5 17,8Z" />
                        </svg>
                        <svg class="hero__ornament hero__ornament--2" viewBox="0 0 24 24" fill="currentColor">
                            <path
                                d="M17,8C8,10 5.9,16.17 3.82,21.34L5.71,22L6.66,19.7C7.14,19.87 7.64,20 8,20C19,20 22,3 22,3C21,5 14,5.25 9,6.25C4,7.25 2,11.5 2,13.5C2,15.5 3.75,17.25 3.75,17.25C7,11 11,8.5 17,8Z" />
                        </svg>
                    </div>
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
    bookStore.getFeaturedBooks()
})

const top3Books = computed(() => {
    return bookStore.featuredBooks.slice(0, 3);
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
    line-height: 1.3;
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
    gap: 20px;
    margin-top: 32px;
}

.hero__feature {
    display: flex;
    align-items: flex-start;
    gap: 16px;
    padding: 16px 0;
}

.hero__feature-icon {
    width: 40px;
    height: 40px;
    background: var(--color-garden-100);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--color-garden-600);
    flex-shrink: 0;
}

.hero__feature-icon svg {
    width: 20px;
    height: 20px;
}

.hero__feature-content {
    flex: 1;
}

.hero__feature-title {
    font-size: 16px;
    font-weight: 600;
    color: var(--color-garden-800);
    margin-bottom: 4px;
}

.hero__feature-text {
    font-size: 14px;
    color: var(--color-garden-600);
    line-height: 1.5;
    opacity: 0.9;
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
    transform: rotate(-4deg);
}

.hero__book-card--2 {
    top: 55%;
    left: 30%;
    animation-delay: -1.3s;
    z-index: 5;
    transform: rotate(2deg);
}

.hero__book-card--3 {
    top: 15%;
    right: 5%;
    animation-delay: -2.6s;
    z-index: 4;
    transform: rotate(6deg);
}

.hero__book-tag {
    position: absolute;
    top: 12px;
    right: 12px;
    background: rgba(255, 255, 255, 0.25);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.4);
    padding: 4px 10px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 700;
    color: white;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    z-index: 10;
    box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
    white-space: nowrap;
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
    transform: scale(1.05);
}

/* Book Hover Overlay */
.hero__book-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(47, 79, 58, 0.8);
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
}

/* Light Rays Effect */
.hero__light-rays {
    position: absolute;
    top: -20%;
    right: -10%;
    width: 120%;
    height: 140%;
    background: radial-gradient(circle at top right, rgba(255, 255, 255, 0.3) 0%, transparent 60%);
    pointer-events: none;
    z-index: 2;
    mask-image: linear-gradient(45deg, transparent 20%, #000 50%, transparent 80%);
    animation: raysMove 10s ease-in-out infinite alternate;
}

/* Particles System */
.hero__particles {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 3;
}

.hero__particle {
    position: absolute;
    width: 4px;
    height: 4px;
    background: white;
    border-radius: 50%;
    opacity: 0;
    filter: blur(1px);
    box-shadow: 0 0 10px #fff;
    animation: particleGlow 4s ease-in-out infinite;
}

.hero__particle--1 {
    top: 10%;
    left: 20%;
    animation-delay: 0s;
}

.hero__particle--2 {
    top: 30%;
    right: 10%;
    animation-delay: -1s;
}

.hero__particle--3 {
    bottom: 20%;
    left: 40%;
    animation-delay: -2s;
}

.hero__particle--4 {
    top: 70%;
    right: 30%;
    animation-delay: -1.5s;
}

.hero__particle--5 {
    top: 25%;
    left: 60%;
    animation-delay: -0.5s;
    width: 3px;
    height: 3px;
}

.hero__particle--6 {
    bottom: 10%;
    right: 50%;
    animation-delay: -3s;
    width: 5px;
    height: 5px;
}

.hero__particle--7 {
    top: 50%;
    left: 5%;
    animation-delay: -2.5s;
}

.hero__particle--8 {
    top: 80%;
    right: 15%;
    animation-delay: -1.2s;
}

.hero__particle--9 {
    top: 15%;
    left: 85%;
    animation-delay: -0.8s;
}

.hero__particle--10 {
    bottom: 35%;
    right: 75%;
    animation-delay: -2.2s;
}

.hero__particle--11 {
    top: 45%;
    right: 45%;
    animation-delay: -1.7s;
}

.hero__particle--12 {
    bottom: 5%;
    left: 15%;
    animation-delay: -2.9s;
}

/* SVG Ornaments */
.hero__floating-ornaments {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: 1;
}

.hero__ornament {
    position: absolute;
    color: var(--color-garden-200);
    opacity: 0.15;
    filter: blur(0.5px);
    animation: ornamentFloat 8s ease-in-out infinite;
}

.hero__ornament--1 {
    width: 120px;
    top: 5%;
    right: 15%;
    transform: rotate(45deg);
}

.hero__ornament--2 {
    width: 80px;
    bottom: 10%;
    left: 5%;
    transform: rotate(-20deg);
    animation-direction: reverse;
}

/* Animations */
@keyframes raysMove {
    0% {
        transform: rotate(-5deg) scale(1);
        opacity: 0.3;
    }

    100% {
        transform: rotate(5deg) scale(1.1);
        opacity: 0.5;
    }
}

@keyframes particleGlow {

    0%,
    100% {
        opacity: 0;
        transform: translateY(0) scale(0.5);
    }

    50% {
        opacity: 0.8;
        transform: translateY(-20px) scale(1.2);
    }
}

@keyframes ornamentFloat {

    0%,
    100% {
        transform: translate(0, 0) rotate(0deg);
    }

    33% {
        transform: translate(15px, -15px) rotate(5deg);
    }

    66% {
        transform: translate(-10px, 10px) rotate(-3deg);
    }
}

@keyframes cardFloat {

    0%,
    100% {
        transform: translateY(0px) rotate(var(--rotate, 0deg));
    }

    50% {
        transform: translateY(-15px) rotate(calc(var(--rotate, 0deg) + 1deg));
    }
}

.hero__book-card--1 {
    --rotate: -4deg;
}

.hero__book-card--2 {
    --rotate: 2deg;
}

.hero__book-card--3 {
    --rotate: 6deg;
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
        min-height: 400px;
    }

    .hero__books {
        width: 400px;
        height: 400px;
    }

    .hero__book-card {
        width: 120px;
        height: 180px;
    }
}

@media (max-width: 768px) {
    .hero {
        min-height: auto;
    }

    .hero__container {
        padding: 40px 24px;
        gap: 40px;
    }

    .hero__title {
        font-size: 2.5rem;
    }

    .hero__subtitle {
        font-size: 1.1rem;
    }
}
</style>