<script setup>
import { ref, onMounted } from 'vue';
import QuestionDisplay from '../components/QuestionDisplay.vue';
import quizApiService from '../services/QuizApiService';

const currentQuestionPosition = ref(1);
const totalNumberOfQuestion = ref(null);
const currentQuestion = ref(null);

onMounted(async () => {
  try {
    const quizInfoResponse = await quizApiService.getQuizInfo();
    totalNumberOfQuestion.value = quizInfoResponse.data.size;
    const response = await quizApiService.getQuestion(currentQuestionPosition.value);
    currentQuestion.value = response.data;

    console.log('Current question:', currentQuestion.value);
  } catch (error) {
    console.error('Error fetching questions:', error);
  }
});

function answerClickedHandler(answerId) {
  console.log('Answer clicked:', answerId);
}
</script>

<template>
  <h1>Question {{ currentQuestionPosition }} / {{ totalNumberOfQuestion }}</h1>
  <QuestionDisplay
    v-if="currentQuestion"
    :currentQuestion="currentQuestion"
    @click-on-answer="answerClickedHandler"
  />
</template>
