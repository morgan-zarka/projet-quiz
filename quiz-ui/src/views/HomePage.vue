<script setup>
import { ref, onMounted } from 'vue';
import quizApiService from '@/services/QuizApiService';
// import quizApiService from "@/services/QuizApiService";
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
  <h1>Home page</h1>
  <div v-for="scoreEntry in registeredScores" v-bind:key="scoreEntry.date">
    {{ scoreEntry.playerName }} - {{ scoreEntry.score }}
  </div>

  <router-link to="/new-quiz">Démarrer le quiz !</router-link>
</template>

<style scoped></style>
