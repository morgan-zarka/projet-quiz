<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import participationStorageService from '../services/ParticipationStorageService';

const username = ref('');
const router = useRouter();

function launchNewQuiz() {
  participationStorageService.savePlayerName(username.value);
  router.push('/questions');
}
</script>

<template>
  <main class="new-quiz-page">
    <section class="quiz-card">
      <h1>Nouveau quiz</h1>
      <p class="intro">Commence par saisir ton nom pour participer.</p>

      <form @submit.prevent="launchNewQuiz">
        <label for="playerName">Ton nom</label>
        <input id="playerName" v-model="username" name="playerName" type="text" />
        <button type="submit">Démarrer le quiz</button>
      </form>
    </section>
  </main>
</template>

<style scoped>
.new-quiz-page {
  display: grid;
  margin-top: auto;
  margin-bottom: auto;
  place-items: center;
  padding: 32px 20px;
}

.quiz-card {
  width: 440px;
  padding: 32px;
  border: 1px solid var(--red-border);
  border-radius: 16px;
  background: white;
}

h1 {
  color: var(--dark-blue);
  font-size: 2rem;
  font-weight: 700;
}

.intro {
  margin-top: 8px;
  color: var(--dark-blue);
  opacity: 0.75;
}

form {
  display: grid;
  gap: 10px;
  margin-top: 24px;
}

label {
  font-weight: 600;
}

input {
  width: 100%;
  padding: 11px 12px;
  border: 1px solid var(--red-border);
  border-radius: 8px;
  font: inherit;
}

input:focus {
  border-color: var(--red);
  outline: 2px solid var(--red-border);
}

button {
  margin-top: 8px;
  padding: 12px 16px;
  border: 0;
  border-radius: 8px;
  background: var(--red-dark);
  color: white;
  font: inherit;
  font-weight: 700;
  cursor: pointer;
}

button:hover {
  background: var(--red);
}

button:focus-visible {
  outline: 3px solid var(--red);
  outline-offset: 3px;
}
</style>
