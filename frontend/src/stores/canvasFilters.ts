/**
 * Canvas Filter Store
 * Central state management for all canvas filtering operations
 */
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

export type Sentiment = 'positive' | 'neutral' | 'negative'

export interface DateRange {
    start: Date
    end: Date
}

export const useCanvasFilters = defineStore('canvasFilters', () => {
    // Trend filters
    const dateRange = ref<DateRange | null>(null)
    const sentiments = ref<Sentiment[]>([])

    // Source filters
    const sources = ref<string[]>([])
    const subreddits = ref<string[]>([])
    const commentRange = ref<[number, number] | null>(null)
    const appStoreRatings = ref<number[]>([])
    const googlePlayRatings = ref<number[]>([])
    const competitors = ref<string[]>([])

    // Audience filters
    const personas = ref<string[]>([])
    const experienceLevels = ref<string[]>([])
    const roleIndustry = ref<{ role: string; industry: string } | null>(null)

    // Keyword filters
    const keywords = ref<string[]>([])  // Keyword IDs
    const keywordWords = ref<string[]>([])  // Actual keyword text for filtering/highlighting
    const featureClusters = ref<string[]>([])
    const painThemes = ref<string[]>([])

    // Computed: active filter count
    const activeFilterCount = computed(() => {
        let count = 0
        if (dateRange.value) count++
        count += sentiments.value.length
        count += sources.value.length
        count += subreddits.value.length
        if (commentRange.value) count++
        count += appStoreRatings.value.length
        count += googlePlayRatings.value.length
        count += competitors.value.length
        count += personas.value.length
        count += experienceLevels.value.length
        if (roleIndustry.value) count++
        count += keywords.value.length
        count += featureClusters.value.length
        count += painThemes.value.length
        return count
    })

    const hasActiveFilters = computed(() => activeFilterCount.value > 0)

    // Actions: Trends
    function setDateRange(range: DateRange | null) {
        dateRange.value = range
    }

    function toggleSentiment(sentiment: Sentiment) {
        const idx = sentiments.value.indexOf(sentiment)
        if (idx > -1) {
            sentiments.value.splice(idx, 1)
        } else {
            sentiments.value.push(sentiment)
        }
    }

    function clearSentiments() {
        sentiments.value = []
    }

    // Actions: Sources
    function toggleSource(source: string) {
        const idx = sources.value.indexOf(source)
        if (idx > -1) {
            sources.value.splice(idx, 1)
        } else {
            sources.value.push(source)
        }
    }

    function toggleSubreddit(subreddit: string) {
        const idx = subreddits.value.indexOf(subreddit)
        if (idx > -1) {
            subreddits.value.splice(idx, 1)
        } else {
            subreddits.value.push(subreddit)
        }
    }

    function setCommentRange(range: [number, number] | null) {
        commentRange.value = range
    }

    function toggleAppStoreRating(rating: number) {
        const idx = appStoreRatings.value.indexOf(rating)
        if (idx > -1) {
            appStoreRatings.value.splice(idx, 1)
        } else {
            appStoreRatings.value.push(rating)
        }
    }

    function toggleGooglePlayRating(rating: number) {
        const idx = googlePlayRatings.value.indexOf(rating)
        if (idx > -1) {
            googlePlayRatings.value.splice(idx, 1)
        } else {
            googlePlayRatings.value.push(rating)
        }
    }

    function toggleCompetitor(competitor: string) {
        const idx = competitors.value.indexOf(competitor)
        if (idx > -1) {
            competitors.value.splice(idx, 1)
        } else {
            competitors.value.push(competitor)
        }
    }

    // Actions: Audience
    function togglePersona(persona: string) {
        const idx = personas.value.indexOf(persona)
        if (idx > -1) {
            personas.value.splice(idx, 1)
        } else {
            personas.value.push(persona)
        }
    }

    function toggleExperienceLevel(level: string) {
        const idx = experienceLevels.value.indexOf(level)
        if (idx > -1) {
            experienceLevels.value.splice(idx, 1)
        } else {
            experienceLevels.value.push(level)
        }
    }

    function setRoleIndustry(value: { role: string; industry: string } | null) {
        roleIndustry.value = value
    }

    // Actions: Keywords
    function toggleKeyword(keywordId: string, keywordWord?: string) {
        const idx = keywords.value.indexOf(keywordId)
        if (idx > -1) {
            keywords.value.splice(idx, 1)
            // Also remove the word if provided
            if (keywordWord) {
                const wordIdx = keywordWords.value.indexOf(keywordWord)
                if (wordIdx > -1) keywordWords.value.splice(wordIdx, 1)
            }
        } else {
            keywords.value.push(keywordId)
            // Also add the word if provided
            if (keywordWord && !keywordWords.value.includes(keywordWord)) {
                keywordWords.value.push(keywordWord)
            }
        }
    }

    function clearKeywords() {
        keywords.value = []
        keywordWords.value = []
    }

    function toggleFeatureCluster(cluster: string) {
        const idx = featureClusters.value.indexOf(cluster)
        if (idx > -1) {
            featureClusters.value.splice(idx, 1)
        } else {
            featureClusters.value.push(cluster)
        }
    }

    function togglePainTheme(theme: string) {
        const idx = painThemes.value.indexOf(theme)
        if (idx > -1) {
            painThemes.value.splice(idx, 1)
        } else {
            painThemes.value.push(theme)
        }
    }

    // Reset all filters
    function resetAll() {
        dateRange.value = null
        sentiments.value = []
        sources.value = []
        subreddits.value = []
        commentRange.value = null
        appStoreRatings.value = []
        googlePlayRatings.value = []
        competitors.value = []
        personas.value = []
        experienceLevels.value = []
        roleIndustry.value = null
        keywords.value = []
        keywordWords.value = []
        featureClusters.value = []
        painThemes.value = []
    }

    // Reset only trends filters
    function resetTrends() {
        dateRange.value = null
        sentiments.value = []
    }

    return {
        // State
        dateRange,
        sentiments,
        sources,
        subreddits,
        commentRange,
        appStoreRatings,
        googlePlayRatings,
        competitors,
        personas,
        experienceLevels,
        roleIndustry,
        keywords,
        keywordWords,
        featureClusters,
        painThemes,

        // Getters
        activeFilterCount,
        hasActiveFilters,

        // Actions
        setDateRange,
        toggleSentiment,
        clearSentiments,
        toggleSource,
        toggleSubreddit,
        setCommentRange,
        toggleAppStoreRating,
        toggleGooglePlayRating,
        toggleCompetitor,
        togglePersona,
        toggleExperienceLevel,
        setRoleIndustry,
        toggleKeyword,
        clearKeywords,
        toggleFeatureCluster,
        togglePainTheme,
        resetAll,
        resetTrends,
    }
})
