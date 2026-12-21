<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';
const registeredScores = ref([]);

onMounted(async () => {
  try {
    const response = await quizApiService.getQuizInfo();
    registeredScores.value = response.data.scores;
  } catch (error) {
    console.error('Error fetching registered scores:', error);
  }
});
</script>

<template>
  <div class="leaderboard-section" aria-labelledby="leaderboard-title">
    <p class="eyebrow">Les meilleurs scores</p>
    <h2 id="leaderboard-title">Classement</h2>
    <section class="leaderboard" aria-label="Classement">
      <div v-if="registeredScores.length === 0" class="empty">Aucun score enregistré</div>

      <ol v-else class="scores">
        <li
          v-for="(scoreEntry, index) in registeredScores"
          :key="scoreEntry.date"
          class="score"
          :class="{ podium: index < 3 }"
        >
          <span class="rank">{{ index + 1 }}</span>

          <span class="player">
            {{ scoreEntry.playerName }}
          </span>

          <strong class="points"> {{ scoreEntry.score }} pts </strong>
        </li>
      </ol>
    </section>
  </div>
</template>

<style scoped>
.leaderboard {
  width: 100%;
  max-width: 520px;
  margin: 0 auto;
  padding: 10px 15px;
  max-height: 60vh;
  overflow: scroll;
}

.scores {
  list-style: none;
  padding: 0;
  display: grid;
  gap: 10px;
}

.score {
  display: grid;
  grid-template-columns: 48px 1fr auto;
  align-items: center;
  min-height: 64px;
  padding: 10px 16px;
  border: 1px solid var(--red-border);
  border-radius: 14px;
  background: white;
  box-shadow: 0 8px 24px rgb(43 45 66 / 8%);
  transition:
    transform 150ms ease,
    box-shadow 150ms ease;
}

.score:hover {
  transform: translateY(-2px);
}

.podium:first-child {
  border-color: var(--red-dark);
  background: linear-gradient(135deg, white, var(--red-soft));
}

.podium:nth-child(2) {
  border-color: var(--red);
}

.podium:nth-child(3) {
  border-color: var(--red-border);
}

.rank {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--red-dark);
  color: var(--white);
  font-weight: 700;
}

.player {
  text-align: left;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding: 0 12px;
  font-weight: 600;
}

.points {
  color: var(--red);
  font-size: 1.1rem;
}

.empty {
  padding: 28px;
  border-radius: 14px;
  border-color: var(--red-border);
  color: var(--red-dark);
}

.leaderboard-section h2 {
  margin-bottom: 16px;
}

h2 {
  color: var(--dark-blue);
  font-size: 2.4rem;
  font-weight: 750;
  line-height: 1.15;
}

.leaderboard-section {
  padding: 40px;
  border: 1px solid var(--red-border);
  border-radius: 24px;
  background: white;
}
</style>
