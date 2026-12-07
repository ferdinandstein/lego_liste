<template>
  <v-menu location="bottom start" :close-on-content-click="false" width="340">
    <template #activator="{ props }">
      <v-btn v-bind="props" variant="tonal" :prepend-icon="mdiMenu">Menu</v-btn>
    </template>

    <v-card
      rounded="lg"
      style="max-width: calc(100vw - 32px); max-height: calc(100vh - 96px); overflow-y: auto"
    >
      <v-list density="compact" nav>
        <v-list-group value="statistics">
          <template #activator="{ props: groupProps }">
            <v-list-item v-bind="groupProps" title="Statistics" :prepend-icon="mdiChartBoxOutline" />
          </template>
          <div class="px-4 pb-4">
            <Statistics />
          </div>
        </v-list-group>

        <v-divider class="my-1" />

        <v-list-item href="#/sets" title="All my sets" :prepend-icon="mdiViewGridOutline" />
      </v-list>
    </v-card>
  </v-menu>
</template>

<script setup lang="ts">
import Statistics from "@/components/Statistics.vue";
import { mdiChartBoxOutline, mdiMenu, mdiViewGridOutline } from "@mdi/js";
</script>
