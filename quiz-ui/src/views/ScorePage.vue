<script setup>
import { ref, onMounted } from 'vue';
import ParticipationStorageService from '../services/ParticipationStorageService';
import Leaderboard from '../components/Leaderboard.vue';

const score = ref(null);
const playerName = ref('');

onMounted(() => {
  score.value = ParticipationStorageService.getParticipationScore();
  playerName.value = ParticipationStorageService.getPlayerName() || '';
});
</script>

<template>
  <main class="score-page">
    <div class="score-card" aria-labelledby="score-title">
      <p class="red-title">Quiz terminé</p>
      <h2 id="score-title">Bravo{{ playerName ? `, ${playerName}` : '' }} !</h2>
      <p class="score-label">Ton score</p>

      <p v-if="score !== null" class="score-value">{{ score }} <span>pts</span></p>
      <p v-else class="score-missing">Aucun score disponible pour cette partie.</p>

      <nav class="score-actions" aria-label="Actions">
        <RouterLink class="primary-button" to="/new-quiz">Rejouer</RouterLink>
        <RouterLink class="secondary-button" to="/">Accueil</RouterLink>
      </nav>
    </div>
    <Leaderboard />
  </main>
</template>

<style scoped>
.score-page {
  display: grid;
  grid-template-columns: 1fr 1fr;
  align-items: start;
  gap: clamp(24px, 5vw, 64px);
  width: min(1100px, 100%);
  margin: auto;
  padding: clamp(32px, 7vh, 72px) 24px;
}

.score-card {
  padding: clamp(24px, 4vw, 40px);
  border: 1px solid var(--red-border);
  border-radius: 24px;
  background: white;
}

.score-card {
  text-align: center;
}

.red-title {
  margin-bottom: 8px;
  color: var(--red-dark);
  font-size: 0.8rem;
  font-weight: 750;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

h2 {
  color: var(--dark-blue);
  font-size: clamp(1.7rem, 3vw, 2.4rem);
  font-weight: 750;
  line-height: 1.15;
}

.score-label {
  margin-top: 32px;
  color: var(--dark-blue);
  font-weight: 600;
}

.score-value {
  margin: 4px 0 28px;
  color: var(--red-dark);
  font-size: clamp(3.5rem, 8vw, 5.5rem);
  font-weight: 800;
  line-height: 1.1;
}

.score-value span {
  font-size: 1.25rem;
  font-weight: 700;
}

.score-missing {
  margin: 20px 0 28px;
  color: var(--dark-blue);
}

.score-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
}

.primary-button,
.secondary-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 46px;
  padding: 10px 20px;
  border: 2px solid var(--red-dark);
  border-radius: 12px;
  font-weight: 700;
  text-decoration: none;
  transition:
    transform 150ms ease,
    background-color 150ms ease;
}

.primary-button {
  background: var(--red-dark);
  color: white;
}

.secondary-button {
  background: white;
  color: var(--red-dark);
}

.primary-button:hover,
.secondary-button:hover {
  transform: translateY(-2px);
}

.primary-button:hover {
  background: var(--red);
}

.secondary-button:hover {
  background: var(--red-soft);
}

.primary-button:focus-visible,
.secondary-button:focus-visible {
  outline: 3px solid var(--red);
  outline-offset: 4px;
}
</style>
