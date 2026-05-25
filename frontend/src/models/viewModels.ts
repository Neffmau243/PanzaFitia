export type ViewId = 'dashboard' | 'history' | 'nutrition' | 'recommendations' | 'profile'

export type NavItem = {
  id: ViewId
  label: string
  icon: string
  topLevel?: boolean
}

export type MacroProgress = {
  label: string
  value: number
  goal: number
  unit: string
  color: 'teal' | 'orange' | 'midnight' | 'coral'
}

export type DashboardSuggestion = {
  id: number
  icon: string
  title: string
  body: string
  action: string
  tone: 'orange' | 'blue' | 'peach'
}

export type MealPreview = {
  id: number
  title: string
  subtitle: string
  calories: number
  protein: number
  carbs: number
  fat?: number
  imageUrl: string
}

export type HistoryDay = {
  id: string
  label: string
  dateLabel: string
  caloriesLabel: string
  caloriesTone: 'orange' | 'teal'
  meals: MealPreview[]
}
