<script setup>
const props = defineProps({
  currentQuestion: Object,
});

const emit = defineEmits(['click-on-answer']);
</script>

<template>
  <h2>{{ props.currentQuestion.title }}</h2>
  <p>{{ props.currentQuestion.text }}</p>
  <img v-if="props.currentQuestion.image" :src="props.currentQuestion.image" />
  <button
    v-for="(answer, index) in props.currentQuestion.possibleAnswers"
    :key="index"
    @click="emit('click-on-answer', index)"
  >
    {{ answer.text }}
  </button>
</template>
