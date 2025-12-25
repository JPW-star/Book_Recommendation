<template>
    <span class="rank">{{ props.user.rank }}</span>
</template>

<script setup>
import { defineProps } from 'vue';

const props = defineProps({
    user: Object,
})
</script>

<style scoped>
.rank {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 8px 20px;
    font-size: 0.9rem;
    font-weight: 700;
    background: linear-gradient(135deg, #ffd700 0%, #ffed4e 50%, #ffd700 100%);
    color: #8b4513;
    border-radius: 20px;
    box-shadow: 0 4px 15px rgba(255, 215, 0, 0.4),
        inset 0 1px 0 rgba(255, 255, 255, 0.5),
        inset 0 -1px 0 rgba(0, 0, 0, 0.1);
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
    border: 2px solid #ffed4e;
    position: relative;
    overflow: hidden;
    animation: rankShine 3s ease-in-out infinite;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

.rank::before {
    content: '👑';
    margin-right: 6px;
    font-size: 1.1rem;
    animation: crownBounce 2s ease-in-out infinite;
}

.rank::after {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: linear-gradient(45deg,
            transparent,
            rgba(255, 255, 255, 0.3),
            transparent);
    transform: rotate(45deg);
    animation: rankGlitter 3s linear infinite;
}

@keyframes rankShine {

    0%,
    100% {
        box-shadow: 0 4px 15px rgba(255, 215, 0, 0.4),
            inset 0 1px 0 rgba(255, 255, 255, 0.5),
            inset 0 -1px 0 rgba(0, 0, 0, 0.1);
    }

    50% {
        box-shadow: 0 6px 25px rgba(255, 215, 0, 0.6),
            inset 0 1px 0 rgba(255, 255, 255, 0.7),
            inset 0 -1px 0 rgba(0, 0, 0, 0.1);
    }
}

@keyframes rankGlitter {
    0% {
        left: -50%;
    }

    100% {
        left: 150%;
    }
}

@keyframes crownBounce {

    0%,
    100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-3px);
    }
}
</style>