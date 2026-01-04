<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { X } from 'lucide-vue-next'
import { useProjects } from '@/composables/useProjects'
import type { Project } from '@/types/validate'

const props = defineProps<{
  project?: Project | null
}>()

const emit = defineEmits<{
  close: []
}>()

const { createProject, updateProject } = useProjects()

const name = ref(props.project?.name || '')
const context = ref(props.project?.context || '')
const nameInput = ref<HTMLInputElement | null>(null)

const isEditing = computed(() => !!props.project)
const canSave = computed(() => name.value.trim().length > 0)

onMounted(() => {
  nextTick(() => nameInput.value?.focus())
})

const handleSave = () => {
  if (!canSave.value) return

  if (isEditing.value && props.project) {
    updateProject(props.project.id, {
      name: name.value.trim(),
      context: context.value.trim(),
    })
  } else {
    createProject(name.value.trim(), context.value.trim())
  }

  emit('close')
}

const handleKeydown = (e: KeyboardEvent) => {
  if (e.key === 'Escape') {
    emit('close')
  } else if (e.key === 'Enter' && e.metaKey) {
    handleSave()
  }
}
</script>

<template>
  <Teleport to="body">
    <div
      class="fixed inset-0 z-50 flex items-center justify-center"
      @keydown="handleKeydown"
    >
      <!-- Backdrop -->
      <div
        class="absolute inset-0 bg-black/60 backdrop-blur-sm"
        @click="emit('close')"
      />

      <!-- Modal -->
      <div class="relative w-full max-w-md mx-4 bg-strata-900 border border-strata-700 rounded-xl shadow-2xl">
        <!-- Header -->
        <div class="flex items-center justify-between px-4 py-3 border-b border-strata-800">
          <h2 class="text-sm font-semibold text-white">
            {{ isEditing ? 'Edit Project' : 'New Project' }}
          </h2>
          <button
            @click="emit('close')"
            class="p-1 rounded-md text-slate-400 hover:text-white hover:bg-strata-800 transition-colors"
          >
            <X :size="16" />
          </button>
        </div>

        <!-- Body -->
        <div class="p-4 space-y-4">
          <!-- Name -->
          <div>
            <label class="block text-xs text-slate-400 mb-1.5">Project Name</label>
            <input
              ref="nameInput"
              v-model="name"
              type="text"
              placeholder="e.g., SaaS Validation"
              class="w-full px-3 py-2 bg-strata-800/50 border border-strata-700/50 rounded-lg text-sm text-white placeholder:text-slate-500 focus:border-strata-600 focus:outline-none"
            />
          </div>

          <!-- Context -->
          <div>
            <label class="block text-xs text-slate-400 mb-1.5">
              Project Context
              <span class="text-slate-600">(used to enhance research)</span>
            </label>
            <textarea
              v-model="context"
              rows="5"
              placeholder="Describe what you're building, your target audience, key features, or any specific focus areas for research..."
              class="w-full px-3 py-2 bg-strata-800/50 border border-strata-700/50 rounded-lg text-sm text-white placeholder:text-slate-500 focus:border-strata-600 focus:outline-none resize-none"
            />
            <p class="text-[10px] text-slate-600 mt-1">
              This context will be included in all research queries within this project.
            </p>
          </div>
        </div>

        <!-- Footer -->
        <div class="flex items-center justify-end gap-2 px-4 py-3 border-t border-strata-800">
          <button
            @click="emit('close')"
            class="px-3 py-1.5 text-sm text-slate-400 hover:text-white transition-colors"
          >
            Cancel
          </button>
          <button
            @click="handleSave"
            :disabled="!canSave"
            class="px-4 py-1.5 bg-mint hover:bg-mint-dark text-strata-950 text-sm font-medium rounded-lg transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {{ isEditing ? 'Save Changes' : 'Create Project' }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>
