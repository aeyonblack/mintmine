export function formatNextAlert(date: string): string {
  const d = new Date(date)
  const today = new Date()
  const tomorrow = new Date(today)
  tomorrow.setDate(tomorrow.getDate() + 1)

  const timeStr = d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })

  if (d.toDateString() === today.toDateString()) {
    return `Today • ${timeStr}`
  }
  if (d.toDateString() === tomorrow.toDateString()) {
    return `Tomorrow • ${timeStr}`
  }
  const dayStr = d.toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
  })
  return `${dayStr} • ${timeStr}`
}
