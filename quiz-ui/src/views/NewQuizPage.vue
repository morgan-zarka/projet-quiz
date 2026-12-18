<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import participationStorageService from '../services/ParticipationStorageService';

const username = ref('');
const router = useRouter();

function launchNewQuiz() {
  console.log('Launch new quiz with', username.value);
  participationStorageService.savePlayerName(username.value);
  router.push('/questions');
}
</script>

<template>
  <div>
    <h1>This is the new quiz page</h1>
    <form @submit.prevent="launchNewQuiz">
      <label for="playerName">Saisissez votre nom :</label>
      <input type="text" id="playerName" name="playerName" v-model="username" />
      <button type="submit">Go !</button>
    </form>
  </div>
</template>

<style></style>
