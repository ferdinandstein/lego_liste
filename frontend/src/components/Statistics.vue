<template>
  <div>
    <div class="text-body-2 text-medium-emphasis mb-3">
      Here are some statistics about my Lego sets and parts:
    </div>

    <div class="d-flex justify-space-between mb-1">
      <span>Unique LEGO Sets</span>
      <span>{{ formatNumber(statistics.uniqueLegoSets) }}</span>
    </div>
    <div class="d-flex justify-space-between mb-1">
      <span>Total LEGO Sets</span>
      <span>{{ formatNumber(statistics.totalLegoSets) }}</span>
    </div>
    <div class="d-flex justify-space-between">
      <span>Other Models</span>
      <span>{{ formatNumber(statistics.otherModels) }}</span>
    </div>
    <div class="text-caption text-medium-emphasis mt-2">
      All models: {{ formatNumber(statistics.uniqueSets) }} unique /
      {{ formatNumber(statistics.totalSets) }} total
    </div>

    <v-divider class="my-3" />

    <div class="d-flex justify-space-between mb-1">
      <span>Non-Model Parts</span>
      <span>{{ formatNumber(statistics.nonModelParts) }}</span>
    </div>
    <div class="d-flex justify-space-between mb-1">
      <span>Non-Lego Parts</span>
      <span>{{ formatNumber(statistics.nonLegoParts) }}</span>
    </div>

    <v-divider class="my-3" />

    <div class="d-flex justify-space-between mb-1">
      <span>Total Database Parts</span>
      <span>{{ formatNumber(statistics.totalDatabaseParts) }}</span>
    </div>
    <div class="d-flex justify-space-between mb-1">
      <span>Total Parts</span>
      <span>{{ formatNumber(statistics.totalParts) }}</span>
    </div>
    <div class="d-flex justify-space-between">
      <span>Total Price</span>
      <span>{{ formatPrice(statistics.totalPrice) }}</span>
    </div>

    <v-btn
      href="https://rebrickable.com/parts/"
      target="_blank"
      rel="noopener"
      class="mt-4"
      size="small"
      variant="tonal"
      block
    >
      Search Parts on Rebrickable
    </v-btn>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";

const statistics = ref({
  uniqueLegoSets: 0,
  totalLegoSets: 0,
  otherModels: 0,
  uniqueSets: 0,
  totalSets: 0,
  nonModelParts: 0,
  nonLegoParts: 0,
  totalDatabaseParts: 0,
  totalLegoParts: 0,
  totalParts: 0,
  totalPrice: 0,
});

const numberFormatter = new Intl.NumberFormat("de-DE");
const priceFormatter = new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR" });

const formatNumber = (value: number) => numberFormatter.format(value);
const formatPrice = (value: number) => priceFormatter.format(value);

onMounted(async () => {
  const response = await fetch("database/statistics.json");
  statistics.value = await response.json();
});
</script>
