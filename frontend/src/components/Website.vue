<template>
  <v-container class="fill-height justify-center" max-width="700">
    <div>
      <div class="d-flex mb-2">
        <SiteMenu />
      </div>
      <v-img class="mb-4" height="150" src="@/assets/logo.png" />
      <div class="mb-8 text-center">
        <div class="text-body-2 font-weight-light mb-n1">Welcome to</div>
        <h1 class="text-h2 font-weight-bold">My Lego parts search</h1>
      </div>
      <v-divider class="mb-10" />
      <SearchBrick @part-loaded="newPartLoaded" />
      <v-divider class="mb-10" />
      <SearchResultView :part="currentPart" :searchResult="searchResult" />

      <Overview :searchResult="searchResult" />
    </div>
  </v-container>
</template>

<script setup lang="ts">
import Overview from "@/components/Overview.vue";
import SearchBrick from "@/components/SearchBrick.vue";
import SearchResultView from "@/components/SearchResultView.vue";
import SiteMenu from "@/components/SiteMenu.vue";
import type { Part } from "@/model/Part";
import { useSearchResults } from "@/service/SearchService";

const { currentPart, searchResult, loadPartResults } = useSearchResults();

const newPartLoaded = async (part: Part | undefined) => {
  if (part) {
    await loadPartResults(part);
  }
};
</script>
