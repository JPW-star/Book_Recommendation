<template>
    <span v-if="rankConfig" :class="['rank', `rank--${rankKey}`]">
        {{ rankConfig.label }}
    </span>
</template>

<script setup>
import { computed, defineProps } from 'vue';

const props = defineProps({
    user: Object,
})

const rankKey = computed(() => (props.user?.rank || 'R1').toLowerCase());

const rankConfigs = {
    r1: { label: 'Bronze' },
    r2: { label: 'Silver' },
    r3: { label: 'Gold' },
    r4: { label: 'Platinum' },
    r5: { label: 'Diamond' }
};

const rankConfig = computed(() => rankConfigs[rankKey.value] || rankConfigs.r1);
</script>

<style scoped>
.rank {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 6px 18px;
    font-size: 0.85rem;
    font-weight: 800;
    border-radius: 20px;
    position: relative;
    overflow: hidden;
    letter-spacing: 1px;
    text-transform: uppercase;
    transition: all 0.3s ease;
}

.rank::before {
    content: '👑';
    margin-right: 6px;
    font-size: 1rem;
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
            rgba(255, 255, 255, 0.4),
            transparent);
    transform: rotate(45deg);
    animation: rankGlitter 3s linear infinite;
}

/* R1: Bronze */
.rank--r1 {
    background: linear-gradient(135deg, #8c52ff 0%, #a8794b 0%, #cd7f32 50%, #a8794b 100%);
    color: #4a2c11;
    border: 2px solid #cd7f32;
    box-shadow: 0 4px 12px rgba(168, 121, 75, 0.3);
}

/* R2: Silver */
.rank--r2 {
    background: linear-gradient(135deg, #bdc3c7 0%, #eeeeee 50%, #bdc3c7 100%);
    color: #2c3e50;
    border: 2px solid #bdc3c7;
    box-shadow: 0 4px 12px rgba(189, 195, 199, 0.3);
}

/* R3: Gold */
.rank--r3 {
    background: linear-gradient(135deg, #ffd700 0%, #ffed4e 50%, #ffd700 100%);
    color: #8b4513;
    border: 2px solid #ffed4e;
    box-shadow: 0 4px 15px rgba(255, 215, 0, 0.4),
        inset 0 1px 0 rgba(255, 255, 255, 0.5),
        inset 0 -1px 0 rgba(0, 0, 0, 0.1);
}

/* R4: Platinum */
.rank--r4 {
    background: linear-gradient(135deg, #dfe9f3 0%, #ffffff 50%, #dfe9f3 100%);
    color: #2c3e50;
    border: 2px solid #cbd5e0;
    box-shadow: 0 4px 15px rgba(203, 213, 225, 0.5);
}

/* R5: Diamond */
.rank--r5 {
    background: linear-gradient(135deg, #a5e6f5 0%, #f0faff 50%, #a5e6f5 100%);
    color: #004d5a;
    border: 2px solid #b9f2ff;
    box-shadow: 0 4px 20px rgba(165, 230, 245, 0.4);
    animation: rankShineDiamond 3s ease-in-out infinite;
}

@keyframes rankGlitter {
    0% {
        left: -150%;
    }

    100% {
        left: 150%;
    }
}

@keyframes rankShineDiamond {

    0%,
    100% {
        filter: brightness(1) contrast(1.1);
    }

    50% {
        filter: brightness(1.2) contrast(1.2);
    }
}

.rank:hover {
    transform: translateY(-2px) scale(1.05);
}
</style>