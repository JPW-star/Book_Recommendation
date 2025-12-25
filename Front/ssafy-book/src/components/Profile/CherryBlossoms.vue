<template>
  <div class="cherry-blossom-container">
    <div v-for="i in count" :key="i" :class="['petal', i % 3 === 0 ? 'petal--vivid' : 'petal--light']"
      :style="getStyle(i)"></div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const count = ref(70); // 너무 많으면 산만하므로 70개로 최적화

const getStyle = (i) => {
  const left = Math.random() * 100;
  const duration = 10 + Math.random() * 15; // 낙하 속도를 늦춰서 여유로운 느낌
  const delay = Math.random() * -25;
  const size = 8 + Math.random() * 12; // 크기를 조금 줄여서 섬세하게

  // 멀리 있는 느낌일수록 더 흐릿하고 투명하게 (Depth of Field)
  const isFar = Math.random() > 0.6;
  const opacity = isFar ? 0.3 + Math.random() * 0.2 : 0.6 + Math.random() * 0.3;
  const blur = isFar ? '2px' : '0px';

  return {
    left: `${left}%`,
    animationDuration: `${duration}s`,
    animationDelay: `${delay}s`,
    width: `${size}px`,
    height: `${size}px`,
    opacity: opacity,
    filter: `blur(${blur})`,
  };
};
</script>

<style scoped>
.cherry-blossom-container {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  pointer-events: none;
  z-index: 1;
  perspective: 1000px;
  /* 3D 효과를 위한 원근감 설정 */
}

.petal {
  position: absolute;
  top: -20px;
  border-radius: 150% 0 150% 0;
  /* 낙하 애니메이션과 흔들림 애니메이션을 동시에 적용 */
  animation: fall linear infinite, sway ease-in-out infinite;
  transform-style: preserve-3d;
}

/* 진한 꽃잎 */
.petal--vivid {
  background: linear-gradient(135deg, #fecdd3 0%, #fb7185 100%);
}

/* 연한 꽃잎 */
.petal--light {
  background: linear-gradient(135deg, #fff1f2 0%, #fecdd3 100%);
}

/* 아래로 떨어지는 메인 애니메이션 */
@keyframes fall {
  0% {
    top: -10%;
    transform: translateX(0) rotateX(0deg) rotateY(0deg);
  }

  100% {
    top: 110%;
    /* 내려오면서 무작위로 계속 공중제비를 도는 느낌 */
    transform: translateX(100px) rotateX(720deg) rotateY(360deg);
  }
}

/* 바람에 흔들리는 부가 애니메이션 */
@keyframes sway {

  0%,
  100% {
    margin-left: -30px;
    transform: rotateZ(-10deg);
  }

  50% {
    margin-left: 30px;
    transform: rotateZ(10deg);
  }
}
</style>
