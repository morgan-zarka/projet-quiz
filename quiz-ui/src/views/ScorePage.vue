<script setup>
import { ref, onMounted } from 'vue';
import ParticipationStorageService from '../services/ParticipationStorageService';

const score = ref(null);

onMounted(() => {
  score.value = ParticipationStorageService.getParticipationScore();
});
</script>

<template>{{ score }}</template>
