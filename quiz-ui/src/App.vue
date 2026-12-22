<script setup>
import { RouterLink, RouterView } from 'vue-router';
</script>

<template>
  <header>
    <h1>Projet Quiz</h1>
    <RouterLink to="/">Accueil</RouterLink>
    <RouterLink to="/new-quiz">Nouveau quiz</RouterLink>
    <RouterLink to="/admin">Administration</RouterLink>
  </header>

  <RouterView />
  <footer>
    <p>2026 - Erwann BEKHTI-RICHARD, Clement CARREIRA, Morgan ZARKA</p>
  </footer>
</template>

<style scoped>
header {
  display: flex;
  gap: 25px;
  align-items: center;
  padding: 5px 15px;

  background-color: var(--dark-blue);
  color: var(--white);
}

header a {
  display: block;
  color: var(--white);
  text-decoration: none;

  font-size: 1.25rem;
}

header a:hover {
  text-decoration: underline;
}

footer {
  background-color: black;
  color: var(--white);
  padding: 3px 10px;
}
</style>
