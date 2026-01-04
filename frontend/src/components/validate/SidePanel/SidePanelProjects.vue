<script setup lang="ts">
import { ref, computed } from 'vue'
import { Plus, Search, FolderOpen, MoreHorizontal, Pencil, Trash2, Check } from 'lucide-vue-next'
import { useProjects } from '@/composables/useProjects'
import ProjectEditor from './ProjectEditor.vue'
import type { Project } from '@/types/validate'

const emit = defineEmits<{
  selectProject: [project: Project]
}>()

const {
  projects,
  activeProjectId,
  activeProject,
  setActiveProject,
  deleteProject,
} = useProjects()

const searchQuery = ref('')
const showEditor = ref(false)
const editingProject = ref<Project | null>(null)
const menuOpenId = ref<string | null>(null)

const filteredProjects = computed(() => {
  if (!searchQuery.value.trim()) {
    return projects.value
  }
  const query = searchQuery.value.toLowerCase()
  return projects.value.filter(
    p => p.name.toLowerCase().includes(query) || p.context.toLowerCase().includes(query)
  )
})

const formatDate = (timestamp: number) => {
  const date = new Date(timestamp)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffDays === 0) return 'Today'
  if (diffDays === 1) return 'Yesterday'
  if (diffDays < 7) return `${diffDays} days ago`
  if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`
  if (diffDays < 365) return `${Math.floor(diffDays / 30)} months ago`
  return date.toLocaleDateString()
}

const handleCreateNew = () => {
  editingProject.value = null
  showEditor.value = true
}

const handleEdit = (project: Project) => {
  editingProject.value = project
  showEditor.value = true
  menuOpenId.value = null
}

const handleDelete = (project: Project) => {
  if (confirm(`Delete "${project.name}"? This cannot be undone.`)) {
    deleteProject(project.id)
  }
  menuOpenId.value = null
}

const handleSelectProject = (project: Project) => {
  setActiveProject(project.id)
  emit('selectProject', project)
}

const handleEditorClose = () => {
  showEditor.value = false
  editingProject.value = null
}

const toggleMenu = (projectId: string, e: Event) => {
  e.stopPropagation()
  menuOpenId.value = menuOpenId.value === projectId ? null : projectId
}
</script>

<template>
  <div class="flex-1 flex flex-col overflow-hidden">
    <!-- Header -->
    <div class="px-3 py-2 flex items-center justify-between">
      <h3 class="text-xs font-medium text-slate-400 uppercase tracking-wider">Projects</h3>
      <button
        @click="handleCreateNew"
        class="flex items-center gap-1 px-2 py-1 text-xs text-mint hover:bg-mint/10 rounded-md transition-colors"
      >
        <Plus :size="12" />
        <span>New</span>
      </button>
    </div>

    <!-- Search -->
    <div class="px-2 pb-2">
      <div class="flex items-center gap-2 px-2 py-1.5 bg-strata-800/50 rounded-md border border-strata-700/30 focus-within:border-strata-600">
        <Search :size="12" class="text-slate-500" />
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search projects..."
          class="flex-1 bg-transparent text-xs text-white placeholder:text-slate-600 outline-none"
        />
      </div>
    </div>

    <!-- Projects List -->
    <div class="flex-1 overflow-y-auto px-1.5 pb-2">
      <div v-if="filteredProjects.length === 0" class="px-2 py-8 text-center">
        <FolderOpen :size="24" class="mx-auto mb-2 text-slate-600" />
        <p class="text-xs text-slate-500">
          {{ searchQuery ? 'No matching projects' : 'No projects yet' }}
        </p>
        <button
          v-if="!searchQuery"
          @click="handleCreateNew"
          class="mt-2 text-xs text-mint hover:underline"
        >
          Create your first project
        </button>
      </div>

      <div v-else class="space-y-1">
        <div
          v-for="project in filteredProjects"
          :key="project.id"
          @click="handleSelectProject(project)"
          class="relative px-2.5 py-2 rounded-md cursor-pointer transition-colors group"
          :class="[
            activeProjectId === project.id
              ? 'bg-mint/10 border border-mint/20'
              : 'hover:bg-strata-800 border border-transparent'
          ]"
        >
          <div class="flex items-start gap-2">
            <div class="flex-1 min-w-0">
              <div class="flex items-center gap-1.5">
                <h4 class="text-sm font-medium text-white truncate">{{ project.name }}</h4>
                <Check
                  v-if="activeProjectId === project.id"
                  :size="12"
                  class="text-mint flex-shrink-0"
                />
              </div>
              <p v-if="project.context" class="text-[10px] text-slate-500 line-clamp-1 mt-0.5">
                {{ project.context }}
              </p>
              <p class="text-[9px] text-slate-600 mt-1">
                Updated {{ formatDate(project.updatedAt) }}
              </p>
            </div>

            <!-- Menu Button -->
            <button
              @click="toggleMenu(project.id, $event)"
              class="p-1 rounded opacity-0 group-hover:opacity-100 hover:bg-strata-700 transition-all"
            >
              <MoreHorizontal :size="14" class="text-slate-400" />
            </button>
          </div>

          <!-- Dropdown Menu -->
          <div
            v-if="menuOpenId === project.id"
            class="absolute right-2 top-full mt-1 bg-strata-800 border border-strata-700 rounded-md shadow-xl z-50 py-1 min-w-[100px]"
          >
            <button
              @click.stop="handleEdit(project)"
              class="w-full flex items-center gap-2 px-3 py-1.5 text-xs text-slate-300 hover:bg-strata-700 hover:text-white"
            >
              <Pencil :size="12" />
              Edit
            </button>
            <button
              @click.stop="handleDelete(project)"
              class="w-full flex items-center gap-2 px-3 py-1.5 text-xs text-red-400 hover:bg-strata-700"
            >
              <Trash2 :size="12" />
              Delete
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Project Editor Modal -->
    <ProjectEditor
      v-if="showEditor"
      :project="editingProject"
      @close="handleEditorClose"
    />
  </div>
</template>
