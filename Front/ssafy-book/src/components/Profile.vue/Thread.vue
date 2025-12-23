<template>
    <div class="static-container">
        <h1>통계</h1>

        <div class="calendar-section">
            <div class="calendar-header">
                <button @click="prevMonth" class="nav-btn">◀</button>
                <h2>{{ currentYear }}년 {{ currentMonth + 1 }}월</h2>
                <button @click="nextMonth" class="nav-btn">▶</button>
            </div>

            <div class="calendar">
                <div class="weekday" v-for="day in weekdays" :key="day">{{ day }}</div>
                <div v-for="date in calendarDates" :key="date.key" :class="['date-cell', {
                    'empty': date.isEmpty,
                    'today': date.isToday,
                    'has-thread': date.threadCount > 0,
                    'selected': date.isSelected
                }]" @click="selectDate(date)">
                    <span class="date-number">{{ date.day }}</span>
                    <span v-if="date.threadCount > 0" class="thread-badge">{{ date.threadCount }}</span>
                </div>
            </div>
        </div>

        <div v-if="selectedDate" class="thread-list-section">
            <h3>{{ selectedDate }} 작성한 스레드</h3>
            <div v-if="filteredThreads.length > 0" class="thread-list">
                <div v-for="thread in filteredThreads" :key="thread.id" class="thread-item">
                    <h4>{{ thread.title }}</h4>
                    <p class="thread-content">{{ thread.content }}</p>
                    <div class="thread-meta">
                        <span class="thread-book" v-if="thread.book">📚 {{ thread.book.title }}</span>
                    </div>
                </div>
            </div>
            <div v-else class="no-threads">
                해당 날짜에 작성한 스레드가 없습니다.
            </div>
        </div>
        <div v-else class="thread-list-section">여기에 스레드 목록이 보여집니다.</div>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useThreadStore } from '@/stores/thread';

const threadStore = useThreadStore();

const currentYear = ref(new Date().getFullYear());
const currentMonth = ref(new Date().getMonth());
const selectedDate = ref(null);
const weekdays = ['일', '월', '화', '수', '목', '금', '토'];

onMounted(() => {
    threadStore.getMyThreads();
});

const prevMonth = () => {
    if (currentMonth.value === 0) {
        currentMonth.value = 11;
        currentYear.value--;
    } else {
        currentMonth.value--;
    }
};

const nextMonth = () => {
    if (currentMonth.value === 11) {
        currentMonth.value = 0;
        currentYear.value++;
    } else {
        currentMonth.value++;
    }
};

const calendarDates = computed(() => {
    const firstDay = new Date(currentYear.value, currentMonth.value, 1);
    // day에 0주면 지난달 마지막 날
    const lastDay = new Date(currentYear.value, currentMonth.value + 1, 0);
    const today = new Date();

    const dates = [];

    // 첫 주 빈 칸 추가
    for (let i = 0; i < firstDay.getDay(); i++) {
        dates.push({ isEmpty: true, key: `empty-${i}` });
    }

    // 날짜 추가
    for (let day = 1; day <= lastDay.getDate(); day++) {
        const dateStr = `${currentYear.value}-${String(currentMonth.value + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        const threadCount = threadStore.myThreads.filter(thread =>
            thread.created_at && thread.created_at.startsWith(dateStr)
        ).length;

        const isToday = today.getFullYear() === currentYear.value &&
            today.getMonth() === currentMonth.value &&
            today.getDate() === day;

        const isSelected = selectedDate.value === dateStr;

        dates.push({
            day,
            dateStr,
            threadCount,
            isToday,
            isSelected,
            isEmpty: false,
            key: `date-${day}`
        });
    }

    return dates;
});

const selectDate = (date) => {
    if (date.isEmpty) return;
    selectedDate.value = date.dateStr;
};

const filteredThreads = computed(() => {
    if (!selectedDate.value) return [];
    return threadStore.myThreads.filter(thread =>
        thread.created_at && thread.created_at.startsWith(selectedDate.value)
    );
});
</script>

<style scoped>
.static-container {
    padding: 20px;
    max-width: 1200px;
    margin: 0 auto;
}

h1 {
    margin-bottom: 30px;
    color: #333;
}

.calendar-section {
    background: white;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    margin-bottom: 30px;
}

.calendar-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}

.calendar-header h2 {
    margin: 0;
    color: #2c3e50;
    font-size: 1.5rem;
}

.nav-btn {
    background: #3498db;
    color: white;
    border: none;
    padding: 8px 16px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 1rem;
    transition: background 0.3s;
}

.nav-btn:hover {
    background: #2980b9;
}

.calendar {
    display: grid;
    grid-template-columns: repeat(7, 1fr);
    gap: 8px;
}

.weekday {
    text-align: center;
    padding: 12px;
    font-weight: bold;
    color: #7f8c8d;
    background: #ecf0f1;
    border-radius: 6px;
}

.date-cell {
    position: relative;
    aspect-ratio: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    border: 2px solid #ecf0f1;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.3s;
    background: white;
}

.date-cell.empty {
    border: none;
    cursor: default;
}

.date-cell:not(.empty):hover {
    border-color: #3498db;
    transform: scale(1.05);
}

.date-cell.today {
    background: #e8f4fd;
    border-color: #3498db;
}

.date-cell.has-thread {
    background: #fff9e6;
    border-color: #f39c12;
}

.date-cell.selected {
    background: #3498db;
    border-color: #2980b9;
    color: white;
}

.date-number {
    font-size: 1.1rem;
    font-weight: 600;
}

.thread-badge {
    position: absolute;
    top: 4px;
    right: 4px;
    background: #e74c3c;
    color: white;
    font-size: 0.7rem;
    padding: 2px 6px;
    border-radius: 10px;
    font-weight: bold;
}

.date-cell.selected .thread-badge {
    background: white;
    color: #3498db;
}

.thread-list-section {
    background: white;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.thread-list-section h3 {
    margin-top: 0;
    margin-bottom: 20px;
    color: #2c3e50;
    border-bottom: 2px solid #3498db;
    padding-bottom: 10px;
}

.thread-list {
    display: flex;
    flex-direction: column;
    gap: 15px;
}

.thread-item {
    padding: 15px;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    transition: all 0.3s;
}

.thread-item:hover {
    border-color: #3498db;
    box-shadow: 0 2px 8px rgba(52, 152, 219, 0.2);
}

.thread-item h4 {
    margin: 0 0 10px 0;
    color: #2c3e50;
    font-size: 1.1rem;
}

.thread-content {
    color: #555;
    margin: 10px 0;
    line-height: 1.6;
}

.thread-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid #f0f0f0;
    font-size: 0.9rem;
}

.thread-book {
    color: #3498db;
    font-weight: 500;
}

.thread-time {
    color: #95a5a6;
}

.no-threads {
    text-align: center;
    padding: 40px;
    color: #95a5a6;
    font-size: 1.1rem;
}

@media (max-width: 768px) {
    .calendar {
        gap: 4px;
    }

    .date-number {
        font-size: 0.9rem;
    }

    .thread-badge {
        font-size: 0.6rem;
        padding: 1px 4px;
    }
}
</style>