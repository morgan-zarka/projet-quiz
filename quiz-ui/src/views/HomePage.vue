<script setup>
import Leaderboard from '../components/Leaderboard.vue';
</script>

<template>
  <div class="grid">
    <div>
      <h2 class="scores-title">Scores enregistrés</h2>
      <leaderboard />
    </div>
    <div>
      <div>
        <h2 class="welcome-title">Viens tester tes connaissances !</h2>
        <router-link class="start-button" to="/new-quiz">Démarrer le quiz !</router-link>
      </div>
    </div>
  </div>
</template>

<style scoped>
.grid {
  display: grid;
  grid-template-columns: 1fr 2fr;
  text-align: center;
  margin-top: auto;
  margin-bottom: auto;
}

.grid div {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-around;
}

.scores-title {
  color: var(--dark-blue);
  font-size: clamp(1.75rem, 3vw, 2.5rem);
  font-weight: 750;
  line-height: 1.1;
  margin-bottom: 10px;
}

.welcome-title {
  max-width: 16ch;
  color: var(--dark-blue);
  font-size: 3.25rem;
  font-weight: 750;
  line-height: 1.1;
  margin-bottom: 35px;
}

.scores-title::after,
.welcome-title::after {
  display: block;
  width: 56px;
  height: 5px;
  margin: 15px auto 0;
  border-radius: 999px;
  background: var(--red);
  content: '';
}

.start-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 13px 24px;
  border-radius: 12px;
  background: var(--red-dark);
  color: white;
  font-weight: 700;
  text-decoration: none;
  transition: ease 150ms;
}

.start-button:hover {
  transform: translateY(-2px);
  background: var(--red);
}

.start-button:focus-visible {
  outline: 3px solid var(--red);
  outline-offset: 4px;
}
</style>
