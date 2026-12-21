<script setup>
const props = defineProps({
  currentQuestion: Object,
});

const emit = defineEmits(['click-on-answer']);
</script>

<template>
  <div class="question-card">
    <h2>{{ props.currentQuestion.title }}</h2>
    <p class="question-text">{{ props.currentQuestion.text }}</p>

    <img
      v-if="props.currentQuestion.image"
      class="question-image"
      :src="props.currentQuestion.image"
      alt="Illustration de la question"
    />

    <div class="answers">
      <button
        v-for="(answer, index) in props.currentQuestion.possibleAnswers"
        :key="index"
        type="button"
        @click="emit('click-on-answer', index)"
      >
        {{ answer.text }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.question-card {
  display: grid;
  gap: 16px;
  width: min(100% - 32px, 640px);
  margin: 24px auto;
  padding: clamp(20px, 5vw, 32px);
  border: 1px solid var(--red-border);
  border-radius: 16px;
  background: white;
  box-shadow: 0 12px 32px rgb(43 45 66 / 8%);
}

h2 {
  color: var(--dark-blue);
  font-size: 1.5rem;
  font-weight: 700;
  line-height: 1.25;
}

.question-text {
  color: var(--dark-blue);
}

.question-image {
  display: block;
  width: 100%;
  max-height: 280px;
  border-radius: 10px;
  object-fit: cover;
}

.answers {
  display: grid;
  gap: 10px;
  margin-top: 8px;
}

button {
  padding: 12px 16px;
  border: 1px solid var(--red-border);
  border-radius: 10px;
  background: var(--red-soft);
  color: var(--dark-blue);
  font: inherit;
  text-align: left;
  cursor: pointer;
  transition:
    background-color 150ms ease,
    border-color 150ms ease,
    transform 150ms ease;
}

button:hover {
  transform: translateY(-1px);
  border-color: var(--red);
  background: var(--red-dark);
  color: white;
}

button:focus-visible {
  outline: 3px solid var(--red);
  outline-offset: 3px;
}
</style>
