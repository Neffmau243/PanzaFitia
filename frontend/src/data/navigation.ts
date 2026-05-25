import type { NavItem } from '@/models/viewModels'

export const navItems: NavItem[] = [
  { id: 'dashboard', label: 'Panel', icon: 'dashboard', topLevel: true },
  { id: 'nutrition', label: 'Buscar nutrición', icon: 'search', topLevel: true },
  { id: 'recommendations', label: 'Recomendaciones', icon: 'auto_awesome', topLevel: true },
  { id: 'history', label: 'Historial', icon: 'history', topLevel: true },
  { id: 'profile', label: 'Perfil', icon: 'person', topLevel: true },
]

export const profileTrustItems = [
  { icon: 'shield', label: 'Cifrado de extremo a extremo' },
  { icon: 'science', label: 'Método basado en ciencia' },
  { icon: 'cloud_done', label: 'Sincronización en la nube' },
] as const
