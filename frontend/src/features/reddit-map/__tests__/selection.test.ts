import { describe, expect, it } from 'vitest'

import {
  areSubredditSelectionsEqual,
  canSelectSubreddit,
  hasReachedSelectedSubredditLimit,
  MAX_SELECTED_SUBREDDITS,
  isSubredditSelected,
  normalizeSelectedSubreddits,
  toggleSubredditSelection,
} from '../selection'

describe('reddit map selection helpers', () => {
  it('normalizes subreddit names and removes duplicates', () => {
    expect(normalizeSelectedSubreddits(['r/VueJS', ' vuejs ', 'ReactJS'])).toEqual([
      'vuejs',
      'reactjs',
    ])
  })

  it('checks membership against normalized subreddit keys', () => {
    expect(isSubredditSelected(['r/entrepreneur', 'reactjs'], 'Entrepreneur')).toBe(true)
    expect(isSubredditSelected(['r/entrepreneur', 'reactjs'], 'r/typescript')).toBe(false)
  })

  it('toggles a subreddit in the selection list without duplicates', () => {
    expect(toggleSubredditSelection(['vuejs', 'reactjs'], 'r/reactjs')).toEqual(['vuejs'])
    expect(toggleSubredditSelection(['vuejs'], 'r/sveltejs')).toEqual(['vuejs', 'sveltejs'])
  })

  it('caps selections at the configured subreddit limit', () => {
    const selected = Array.from({ length: MAX_SELECTED_SUBREDDITS }, (_, index) => `sub${index + 1}`)

    expect(normalizeSelectedSubreddits([...selected, 'overflow'])).toEqual(selected)
    expect(toggleSubredditSelection(selected, 'overflow')).toEqual(selected)
    expect(hasReachedSelectedSubredditLimit(selected)).toBe(true)
    expect(canSelectSubreddit(selected, 'overflow')).toBe(false)
    expect(canSelectSubreddit(selected, selected[0])).toBe(true)
  })

  it('treats reordered selections as semantically equal', () => {
    expect(areSubredditSelectionsEqual(['r/reactjs', 'vuejs'], ['VueJS', 'reactjs'])).toBe(true)
    expect(areSubredditSelectionsEqual(['reactjs'], ['vuejs'])).toBe(false)
  })
})
