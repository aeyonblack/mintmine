<script setup lang="ts">
import { ref } from 'vue'
import { Search, ArrowRight } from 'lucide-vue-next'
import BrandIcons from './BrandIcons.vue'
import { ALL_DATA_SOURCES } from '@/composables/useValidation'

const emit = defineEmits<{
  submit: [query: string]
}>()

const query = ref('')

const handleSubmit = () => {
  if (query.value.trim()) {
    emit('submit', query.value.trim())
  }
}

const examples = [
  'invoicing tool for freelancers',
  'Notion alternative',
  'CRM for small teams',
  'project management app',
]

const selectExample = (example: string) => {
  query.value = example
}
</script>

<template>
  <div class="flex-1 flex flex-col items-center justify-center px-4 pb-20">
    <!-- Simple Greeting -->
    <div class="text-center mb-8">
      <h1 class="text-2xl sm:text-3xl font-bold text-white mb-2">What are you building?</h1>
      <p class="text-slate-500">Describe your idea and we'll find real user feedback.</p>
    </div>

    <!-- Search Input -->
    <div
      class="w-full max-w-2xl bg-strata-900 rounded-2xl border border-strata-700 p-2 flex flex-col sm:flex-row gap-2 transition-all hover:border-mint/30 focus-within:border-mint/50 focus-within:ring-2 focus-within:ring-mint/10"
    >
      <div class="flex-1 flex items-center px-3">
        <Search class="text-slate-500 mr-3 flex-shrink-0" :size="20" />
        <input
          v-model="query"
          type="text"
          placeholder="e.g., 'invoicing tool for freelancers'"
          class="w-full outline-none bg-transparent text-lg text-white placeholder:text-slate-500"
          @keydown.enter="handleSubmit"
        />
      </div>
      <button
        @click="handleSubmit"
        :disabled="!query.trim()"
        class="bg-mint hover:bg-mint-dark text-strata-950 font-bold px-6 py-3 rounded-xl transition-all shadow-lg shadow-mint/20 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none"
      >
        Validate <ArrowRight :size="18" />
      </button>
    </div>

    <!-- Example queries -->
    <div class="mt-6 flex flex-wrap justify-center gap-2">
      <span class="text-sm text-slate-500 mr-2">Try:</span>
      <button
        v-for="example in examples"
        :key="example"
        @click="selectExample(example)"
        class="px-3 py-1 text-sm text-slate-400 hover:text-mint bg-strata-800/50 hover:bg-strata-800 rounded-full border border-strata-700 hover:border-mint/30 transition-all"
      >
        {{ example }}
      </button>
    </div>

    <!-- All data sources -->
    <div class="mt-10 flex flex-col items-center gap-4">
      <span class="text-xs text-slate-500 uppercase tracking-wider">Sources we scan</span>
      <div class="flex items-center gap-3 flex-wrap justify-center max-w-md">
        <div
          v-for="source in ALL_DATA_SOURCES"
          :key="source.id"
          class="flex items-center gap-1.5 px-2 py-1 bg-strata-800/30 rounded-lg border border-strata-700/50 opacity-60 hover:opacity-100 transition-opacity"
        >
          <BrandIcons :name="source.icon as any" :size="14" />
          <span class="text-xs text-slate-400">{{ source.name }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

