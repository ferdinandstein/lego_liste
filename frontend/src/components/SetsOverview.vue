<template>
  <v-container max-width="1400" class="py-8">
    <div class="d-flex flex-wrap align-center ga-3 mb-6">
      <v-btn href="#/" :prepend-icon="mdiArrowLeft" variant="tonal">Parts search</v-btn>
      <div class="flex-grow-1">
        <h1 class="text-h4 font-weight-bold mb-1">All my LEGO sets</h1>
        <div v-if="!isLoading && !error" class="text-body-2 text-medium-emphasis">
          {{ filteredSets.length }} of {{ sets.length }} sets · {{ formatNumber(totalPieces) }} pieces ·
          {{ formatPrice(totalValue) }} total value
        </div>
      </div>
      <v-select
        v-if="!isLoading && !error"
        v-model="sortKey"
        :items="sortOptions"
        label="Sort by"
        density="compact"
        variant="outlined"
        hide-details
        style="max-width: 240px"
      />
    </div>

    <v-row v-if="isLoading">
      <v-col v-for="placeholder in 8" :key="placeholder" cols="12" sm="6" md="4" lg="3">
        <v-skeleton-loader type="image, article" />
      </v-col>
    </v-row>

    <v-alert v-else-if="error" type="error" variant="tonal">{{ error }}</v-alert>

    <template v-else>
      <v-card variant="outlined" class="mb-6">
        <v-card-title class="d-flex flex-wrap align-center ga-2">
          <v-icon :icon="mdiFilterVariant" />
          <span class="text-subtitle-1">Filters</span>
          <v-spacer />
          <v-btn size="small" variant="text" :prepend-icon="mdiFilterRemoveOutline" @click="resetFilters">
            Reset filters
          </v-btn>
        </v-card-title>
        <v-card-text>
          <v-row>
            <v-col cols="12" md="4">
              <div class="d-flex justify-space-between mb-2">
                <span class="text-subtitle-2">Pieces</span>
                <span class="text-body-2 text-medium-emphasis">
                  {{ formatNumber(filters.pieces[0]) }} – {{ formatNumber(filters.pieces[1]) }}
                </span>
              </div>
              <v-range-slider v-model="filters.pieces" :min="0" :max="piecesMax" :step="1" hide-details />
            </v-col>

            <v-col cols="12" md="4">
              <div class="d-flex justify-space-between mb-2">
                <span class="text-subtitle-2">Age</span>
                <span class="text-body-2 text-medium-emphasis">
                  {{ filters.age[0] }} – {{ filters.age[1] }} years
                </span>
              </div>
              <v-range-slider v-model="filters.age" :min="0" :max="ageMax" :step="1" hide-details />
            </v-col>

            <v-col cols="12" md="4">
              <div class="d-flex justify-space-between mb-2">
                <span class="text-subtitle-2">Price per set</span>
                <span class="text-body-2 text-medium-emphasis">
                  {{ formatPrice(filters.price[0]) }} – {{ formatPrice(filters.price[1]) }}
                </span>
              </div>
              <v-range-slider v-model="filters.price" :min="0" :max="priceMax" :step="1" hide-details />
            </v-col>
          </v-row>
        </v-card-text>
      </v-card>

      <v-row>
        <v-col v-for="set in filteredSets" :key="set.id" cols="12" sm="6" md="4" lg="3">
          <v-card variant="outlined" class="h-100 d-flex flex-column">
            <v-img :src="set.imageUrl" :alt="`${set.name} LEGO set`" height="180" cover>
              <template #error>
                <div class="d-flex flex-column align-center justify-center fill-height text-medium-emphasis">
                  <v-icon :icon="mdiImageOffOutline" size="48" />
                  <span class="text-caption mt-2">No image</span>
                </div>
              </template>
            </v-img>

            <v-card-item>
              <v-card-title class="text-body-1 font-weight-bold text-wrap">{{ set.name }}</v-card-title>
              <v-card-subtitle class="text-wrap">
                #{{ set.id }} · {{ set.year }} · {{ ageLabel(set) }}
              </v-card-subtitle>
            </v-card-item>

            <v-card-text class="flex-grow-1">
              <div class="d-flex flex-wrap ga-2">
                <v-chip size="small" :prepend-icon="mdiPuzzleOutline">
                  {{ formatNumber(set.pieces) }} pieces
                </v-chip>
                <v-chip size="small" :prepend-icon="mdiLayersTripleOutline">
                  {{ set.quantity }}×
                </v-chip>
              </div>

              <v-divider class="my-3" />

              <div class="text-h6">{{ set.price > 0 ? formatPrice(set.price) : "Price unknown" }}</div>
              <div v-if="set.quantity > 1 && set.price > 0" class="text-caption text-medium-emphasis">
                {{ formatPrice(set.price * set.quantity) }} total
              </div>
            </v-card-text>
          </v-card>
        </v-col>
      </v-row>

      <v-alert v-if="filteredSets.length === 0" type="info" variant="tonal" class="mt-4">
        No sets match the selected filters.
      </v-alert>
    </template>
  </v-container>
</template>

<script setup lang="ts">
import { useSets } from "@/client/DatabaseApi";
import type { SetOverview } from "@/model/SetOverview";
import {
  mdiArrowLeft,
  mdiFilterRemoveOutline,
  mdiFilterVariant,
  mdiImageOffOutline,
  mdiLayersTripleOutline,
  mdiPuzzleOutline,
} from "@mdi/js";
import { computed, onMounted, reactive, ref } from "vue";

type SortKey = "name-asc" | "year-desc" | "year-asc" | "pieces-desc" | "pieces-asc" | "price-desc" | "price-asc";

const { fetchSets } = useSets();

const sets = ref<SetOverview[]>([]);
const isLoading = ref(true);
const error = ref<string>();
const sortKey = ref<SortKey>("name-asc");

const currentYear = new Date().getFullYear();
const ageOf = (set: SetOverview) => Math.max(0, currentYear - set.year);

const piecesMax = computed(() =>
  Math.max(
    1,
    sets.value.reduce((max, set) => Math.max(max, set.pieces), 0),
  ),
);
const ageMax = computed(() =>
  Math.max(
    1,
    sets.value.reduce((max, set) => Math.max(max, ageOf(set)), 0),
  ),
);
const priceMax = computed(() => Math.max(1, Math.ceil(sets.value.reduce((max, set) => Math.max(max, set.price), 0))));

const filters = reactive({
  pieces: [0, 1],
  age: [0, 1],
  price: [0, 1],
});

const sortOptions: { title: string; value: SortKey }[] = [
  { title: "Name (A–Z)", value: "name-asc" },
  { title: "Newest first", value: "year-desc" },
  { title: "Oldest first", value: "year-asc" },
  { title: "Most pieces", value: "pieces-desc" },
  { title: "Fewest pieces", value: "pieces-asc" },
  { title: "Highest price", value: "price-desc" },
  { title: "Lowest price", value: "price-asc" },
];

const numberFormatter = new Intl.NumberFormat("de-DE");
const priceFormatter = new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR" });

const formatNumber = (value: number) => numberFormatter.format(value);
const formatPrice = (value: number) => priceFormatter.format(value);

const ageLabel = (set: SetOverview) => {
  const age = ageOf(set);
  if (age === 0) return "released this year";
  if (age === 1) return "1 year old";
  return `${age} years old`;
};

const resetFilters = () => {
  filters.pieces = [0, piecesMax.value];
  filters.age = [0, ageMax.value];
  filters.price = [0, priceMax.value];
  sortKey.value = "name-asc";
};

const sortSets = (a: SetOverview, b: SetOverview): number => {
  switch (sortKey.value) {
    case "year-desc":
      return b.year - a.year || a.name.localeCompare(b.name);
    case "year-asc":
      return a.year - b.year || a.name.localeCompare(b.name);
    case "pieces-desc":
      return b.pieces - a.pieces || a.name.localeCompare(b.name);
    case "pieces-asc":
      return a.pieces - b.pieces || a.name.localeCompare(b.name);
    case "price-desc":
      return b.price - a.price || a.name.localeCompare(b.name);
    case "price-asc":
      return a.price - b.price || a.name.localeCompare(b.name);
    default:
      return a.name.localeCompare(b.name);
  }
};

const filteredSets = computed(() => {
  const [minPieces, maxPieces] = filters.pieces;
  const [minAge, maxAge] = filters.age;
  const [minPrice, maxPrice] = filters.price;

  return sets.value
    .filter((set) => {
      const age = ageOf(set);
      return (
        set.pieces >= minPieces &&
        set.pieces <= maxPieces &&
        age >= minAge &&
        age <= maxAge &&
        set.price >= minPrice &&
        set.price <= maxPrice
      );
    })
    .sort(sortSets);
});

const totalPieces = computed(() => filteredSets.value.reduce((total, set) => total + set.pieces * set.quantity, 0));
const totalValue = computed(() => filteredSets.value.reduce((total, set) => total + set.price * set.quantity, 0));

const loadSets = async () => {
  isLoading.value = true;
  error.value = undefined;

  try {
    sets.value = await fetchSets();
    resetFilters();
  } catch (loadError) {
    error.value = loadError instanceof Error ? loadError.message : "Could not load sets.";
  } finally {
    isLoading.value = false;
  }
};

onMounted(loadSets);
</script>
