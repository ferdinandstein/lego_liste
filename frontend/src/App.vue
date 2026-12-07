<template>
  <v-app>
    <div class="pa-4">
      <SiteMenu :current-page="page" />
    </div>
    <v-main>
      <Website v-if="page === 'home'" />
      <SetsOverview v-else />
    </v-main>
  </v-app>
</template>

<script setup lang="ts">
import SetsOverview from "@/components/SetsOverview.vue";
import SiteMenu from "@/components/SiteMenu.vue";
import Website from "@/components/Website.vue";
import { onMounted, onUnmounted, ref, watch } from "vue";

type Page = "home" | "sets";

const getPage = (): Page => (window.location.hash.startsWith("#/sets") ? "sets" : "home");
const page = ref<Page>(getPage());

const syncPage = () => {
  page.value = getPage();
};

watch(page, () => window.scrollTo(0, 0));

onMounted(() => window.addEventListener("hashchange", syncPage));
onUnmounted(() => window.removeEventListener("hashchange", syncPage));
</script>
