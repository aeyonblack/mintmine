<script setup lang="ts">
import { ref, nextTick, computed } from 'vue'
import { Search, ArrowRight, Sparkles, FileText, FolderOpen, X, Send } from 'lucide-vue-next'
import BrandIcons from './BrandIcons.vue'
import { ALL_DATA_SOURCES } from '@/composables/useValidation'
import type { ResearchSession, Project } from '@/types/validate'

const props = defineProps<{
  session?: ResearchSession | null
  activeEntryId?: string | null
  centered?: boolean
  activeProject?: Project | null
}>()

const emit = defineEmits<{
  submit: [query: string]
  selectEntry: [entryId: string]
  clearProject: []
}>()

const query = ref('')
const inputRef = ref<HTMLInputElement | null>(null)

const handleSubmit = () => {
  if (query.value.trim()) {
    emit('submit', query.value.trim())
    query.value = ''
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
  nextTick(() => inputRef.value?.focus())
}

// Show welcome view when there's no session
const showWelcome = computed(() => !props.session)

// Entries in reverse order (oldest first for chat display)
const orderedEntries = computed(() => {
  if (!props.session) return []
  return [...props.session.entries].reverse()
})
</script>

<template>
  <div class="h-full flex flex-col bg-strata-950">
    <!-- Welcome View (no session) -->
    <div
      v-if="showWelcome"
      class="h-full flex flex-col items-center justify-center px-6"
      :class="centered ? 'max-w-2xl mx-auto w-full' : ''"
    >
      <!-- Hero -->
      <div class="text-center mb-8">
        <h1 class="text-2xl sm:text-3xl font-bold text-white mb-2">What are you building?</h1>
        <p class="text-slate-500 text-sm">Describe your idea and we'll find real user feedback.</p>
      </div>

      <!-- Search Input -->
      <div class="w-full max-w-xl">
        <!-- Project Badge -->
        <div
          v-if="activeProject"
          class="flex items-center justify-center mb-3"
        >
          <div class="flex items-center gap-2 px-3 py-1.5 bg-strata-800/50 border border-strata-700/30 rounded-full">
            <FolderOpen :size="12" class="text-slate-400" />
            <span class="text-xs text-slate-300 font-medium">{{ activeProject.name }}</span>
            <button
              @click="emit('clearProject')"
              class="p-0.5 rounded-full hover:bg-strata-700 transition-colors"
            >
              <X :size="10" class="text-slate-500 hover:text-white" />
            </button>
          </div>
        </div>

        <div
          class="bg-strata-900 rounded-2xl border border-strata-700 p-2 flex flex-col sm:flex-row gap-2 transition-all hover:border-strata-600 focus-within:border-strata-500"
        >
          <div class="flex-1 flex items-center px-3">
            <Search class="text-slate-500 mr-3 flex-shrink-0" :size="20" />
            <input
              ref="inputRef"
              v-model="query"
              type="text"
              placeholder="e.g., 'invoicing tool for freelancers'"
              class="w-full bg-transparent text-lg text-white placeholder:text-slate-500 outline-none focus:outline-none focus-visible:outline-none"
              @keydown.enter="handleSubmit"
            />
          </div>
          <button
            @click="handleSubmit"
            :disabled="!query.trim()"
            class="bg-mint hover:bg-mint-dark text-strata-950 font-bold px-6 py-3 rounded-xl transition-all shadow-lg shadow-mint/25 hover:shadow-mint/40 flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none"
          >
            Validate <ArrowRight :size="18" />
          </button>
        </div>

        <!-- Example queries -->
        <div class="mt-5 flex flex-wrap justify-center gap-2">
          <span class="text-sm text-slate-600 mr-1">Try:</span>
          <button
            v-for="example in examples"
            :key="example"
            @click="selectExample(example)"
            class="px-3 py-1 text-sm text-slate-400 hover:text-white bg-strata-800/50 hover:bg-strata-800 rounded-full border border-strata-700 hover:border-strata-600 transition-all"
          >
            {{ example }}
          </button>
        </div>

        <!-- Data Sources -->
        <div class="mt-8 flex flex-col items-center gap-3">
          <span class="text-xs text-slate-600 uppercase tracking-wider">Sources we scan</span>
          <div class="flex items-center gap-2 flex-wrap justify-center">
            <div
              v-for="source in ALL_DATA_SOURCES"
              :key="source.id"
              class="flex items-center gap-1.5 px-2.5 py-1.5 bg-strata-800/30 rounded-lg border border-strata-700/50 opacity-60 hover:opacity-100 transition-opacity"
            >
              <BrandIcons :name="source.icon as any" :size="14" />
              <span class="text-xs text-slate-400">{{ source.name }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Session View (has session with entries) -->
    <template v-else-if="session">
      <!-- Chat History -->
      <div class="flex-1 overflow-y-auto p-4 space-y-4">
        <div
          v-for="entry in orderedEntries"
          :key="entry.id"
          class="space-y-3"
        >
          <!-- User Query Bubble -->
          <div class="flex justify-end">
            <div
              class="max-w-[85%] px-4 py-2.5 rounded-2xl rounded-br-md transition-all cursor-pointer"
              :class="[
                entry.id === activeEntryId
                  ? 'bg-mint text-strata-950'
                  : 'bg-strata-800 text-white hover:bg-strata-700'
              ]"
              @click="emit('selectEntry', entry.id)"
            >
              <p class="text-sm font-medium">{{ entry.query }}</p>
            </div>
          </div>

          <!-- Response Card -->
          <div class="pl-2 max-w-[95%]">
            <!-- Results Card -->
            <div
              v-if="entry.state === 'results'"
              class="border rounded-lg p-3 cursor-pointer transition-all"
              :class="[
                entry.id === activeEntryId
                  ? 'border-mint/30 bg-strata-900/50'
                  : 'border-strata-700/40 hover:border-strata-600/60 bg-strata-900/30'
              ]"
              @click="emit('selectEntry', entry.id)"
            >
              <div class="flex items-start gap-2.5">
                <div class="p-1.5 rounded-md bg-strata-800/50 text-mint shrink-0">
                  <FileText :size="16" />
                </div>
                <div class="flex-1 min-w-0">
                  <div class="flex items-center justify-between gap-2 mb-1">
                    <h3 class="text-white font-medium text-sm">Research Complete</h3>
                    <span class="text-[10px] text-mint px-1.5 py-0.5 rounded bg-mint/10">
                      {{ entry.result?.demandLabel || 'Ready' }}
                    </span>
                  </div>
                  <p class="text-slate-400 text-xs line-clamp-2">
                    {{ entry.result?.summary || 'Click to view results' }}
                  </p>
                </div>
              </div>
            </div>

            <!-- Planning/Scanning Status -->
            <div
              v-else
              class="flex items-center gap-2 cursor-pointer group"
              @click="emit('selectEntry', entry.id)"
            >
              <div
                class="w-7 h-7 rounded-full flex items-center justify-center transition-colors"
                :class="entry.id === activeEntryId ? 'bg-mint/20' : 'bg-strata-800 group-hover:bg-strata-700'"
              >
                <Sparkles :size="14" :class="entry.id === activeEntryId ? 'text-mint' : 'text-slate-500'" />
              </div>
              <span
                class="text-sm"
                :class="[
                  entry.state === 'scanning' ? 'text-blue-400' :
                  entry.state === 'planning' ? 'text-amber-400' : 'text-slate-400'
                ]"
              >
                {{
                  entry.state === 'scanning' ? 'Analyzing sources...' :
                  entry.state === 'planning' ? 'Click to configure research' : 'Processing...'
                }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <div class="flex-shrink-0 px-3 py-3 border-t border-strata-800/30">
        <!-- Project Badge -->
        <div
          v-if="activeProject"
          class="flex items-center mb-2"
        >
          <div class="flex items-center gap-1.5 px-2 py-1 bg-strata-800/50 border border-strata-700/30 rounded-full">
            <FolderOpen :size="10" class="text-slate-400" />
            <span class="text-[10px] text-slate-300 font-medium">{{ activeProject.name }}</span>
            <button
              @click="emit('clearProject')"
              class="p-0.5 rounded-full hover:bg-strata-700 transition-colors ml-0.5"
            >
              <X :size="8" class="text-slate-500 hover:text-white" />
            </button>
          </div>
        </div>

        <div class="flex flex-col gap-2 bg-strata-900/60 rounded-xl border border-strata-700/40 focus-within:border-strata-600 transition-colors p-2">
          <textarea
            v-model="query"
            placeholder="Continue researching..."
            class="w-full bg-transparent text-sm text-white placeholder:text-slate-600 outline-none resize-none min-h-[28px] font-mono leading-relaxed"
            @keydown.enter="e => {
              if (e.metaKey || e.ctrlKey) {
                handleSubmit()
              }
            }"
          />
          <div class="flex justify-between items-center">
             <span class="text-[10px] text-slate-600 font-mono pl-1">CMD + ENTER</span>
             <button
               @click="handleSubmit"
               :disabled="!query.trim()"
               class="p-1.5 rounded-lg bg-mint hover:bg-mint-dark text-strata-950 transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
             >
               <Send :size="14" />
             </button>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>
