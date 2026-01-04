import { ref, computed, watch } from 'vue'
import type { Project } from '@/types/validate'

const STORAGE_KEY = 'mintmine_projects'
const ACTIVE_PROJECT_KEY = 'mintmine_active_project'

function loadFromStorage(): Project[] {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    return stored ? JSON.parse(stored) : []
  } catch {
    return []
  }
}

function loadActiveProjectId(): string | null {
  try {
    return localStorage.getItem(ACTIVE_PROJECT_KEY)
  } catch {
    return null
  }
}

// Shared state across all component instances
const projects = ref<Project[]>(loadFromStorage())
const activeProjectId = ref<string | null>(loadActiveProjectId())

// Persist to localStorage on change
watch(projects, (newProjects) => {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(newProjects))
  } catch (e) {
    console.warn('Failed to persist projects:', e)
  }
}, { deep: true })

watch(activeProjectId, (newId) => {
  try {
    if (newId) {
      localStorage.setItem(ACTIVE_PROJECT_KEY, newId)
    } else {
      localStorage.removeItem(ACTIVE_PROJECT_KEY)
    }
  } catch (e) {
    console.warn('Failed to persist active project:', e)
  }
})

export function useProjects() {
  const activeProject = computed(() =>
    projects.value.find(p => p.id === activeProjectId.value) || null
  )

  function createProject(name: string, context: string = ''): Project {
    const now = Date.now()
    const project: Project = {
      id: `project-${now}`,
      name: name.trim(),
      context: context.trim(),
      createdAt: now,
      updatedAt: now,
    }
    projects.value.unshift(project)
    return project
  }

  function updateProject(id: string, updates: Partial<Omit<Project, 'id' | 'createdAt'>>): void {
    const index = projects.value.findIndex(p => p.id === id)
    if (index !== -1) {
      projects.value[index] = {
        ...projects.value[index]!,
        ...updates,
        updatedAt: Date.now(),
      }
    }
  }

  function deleteProject(id: string): void {
    const index = projects.value.findIndex(p => p.id === id)
    if (index !== -1) {
      projects.value.splice(index, 1)
      if (activeProjectId.value === id) {
        activeProjectId.value = null
      }
    }
  }

  function setActiveProject(id: string | null): void {
    activeProjectId.value = id
  }

  function getProjectById(id: string): Project | null {
    return projects.value.find(p => p.id === id) || null
  }

  function clearActiveProject(): void {
    activeProjectId.value = null
  }

  return {
    projects,
    activeProjectId,
    activeProject,
    createProject,
    updateProject,
    deleteProject,
    setActiveProject,
    getProjectById,
    clearActiveProject,
  }
}
