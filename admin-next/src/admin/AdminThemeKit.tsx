'use client'

/**
 * PlayBeat admin — Theme Kit
 *
 * This is the theme-registration module the PlayBeat Premium theme package
 * expects (`src/admin/AdminThemeKit.tsx`). The original package targeted a
 * 14-preset `pa-*` architecture; this build is seeded for the Tailwind-Admin
 * template instead, so it ships four presets:
 *
 *   - 'material-kit'     → Creative Tim Material Kit 2 React (owner link
 *                          2026-12-06) — light #f0f2f5 canvas · white cards
 *                          radius 16 · pink #e91e63 gradient primary ·
 *                          Roboto / Roboto Slab
 *   - 'default'          → the template's own next-themes light/dark system
 *   - 'playbeat-premium' → the uploaded Premium look (navy · silver · cyan)
 *   - 'pb-dashboard'     → the playbeat.live dashboard look (dark warm-black
 *                          canvas · red primary · amber accent · Geist)
 *
 * APPLIED DEFAULT (owner instruction 2026-12-06: "apply the admin dashboard
 * … material-kit-react", github.com/creativetimofficial/material-kit-react):
 * devices start on 'material-kit'. The legacy choice key 'pb-admin-theme-v2'
 * (the pb-dashboard era) is intentionally NOT migrated — the previous default
 * is retired by this change. A choice made AFTER this change persists under
 * 'pb-admin-theme-v3' and wins via localStorage; the picker remains one
 * click away.
 *
 * Selection is persisted in localStorage under 'pb-admin-theme' and applied
 * by the (DashboardLayout) wrapper via className="pbadmin" +
 * data-pb-theme={theme}. CSS lives in:
 *   src/admin/themes-playbeat-premium.css        (canonical token layer, verbatim)
 *   src/admin/themes-playbeat-premium-bridge.css (adaptation to this template's DOM)
 */

import { useCallback, useEffect, useState } from 'react'
import { Check } from 'lucide-react'
import { Icon } from '@iconify/react'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'

export type ThemeId =
  | 'default'
  | 'playbeat-premium'
  | 'pb-dashboard'
  | 'material-kit'
  | 'custom'

export type ThemeMeta = {
  id: ThemeId
  name: string
  desc: string
  canvas: string
  side: string
  card: string
  accent: string
  line: string
  dark: boolean
  pair: string
}

/**
 * Preset registry. Swatches for 'default' reflect the template's real
 * light-mode tokens from src/app/css/globals.css:
 *   --background/--card/--sidebar = #ffffff · --primary = #5d87ff · --border = #dfe5ef
 */
export const ADMIN_THEMES: ThemeMeta[] = [
  {
    id: 'material-kit',
    name: 'Material Kit',
    desc: 'Creative Tim Material Kit 2 React · pink gradient · Roboto',
    canvas: '#f0f2f5',
    side: 'linear-gradient(180deg,#ffffff,#f7f8fa)',
    card: '#ffffff',
    accent: '#e91e63',
    line: '#dee2e6',
    dark: false,
    pair: 'material-kit',
  },
  {
    id: 'pb-dashboard',
    name: 'PlayBeat Dashboard',
    desc: 'playbeat.live look · dark canvas · red primary · amber accent',
    canvas: '#1d1316',
    side: 'linear-gradient(180deg,#261a1d,#1c1114)',
    card: '#2a1d20',
    accent: '#e5484d',
    line: '#4a3538',
    dark: true,
    pair: 'pb-dashboard',
  },
  {
    id: 'default',
    name: 'Default',
    desc: 'Tailwind-Admin light/dark system',
    canvas: '#ffffff',
    side: 'linear-gradient(180deg,#ffffff,#f8fafc)',
    card: '#ffffff',
    accent: '#5d87ff',
    line: '#dfe5ef',
    dark: false,
    pair: 'default',
  },
  {
    id: 'playbeat-premium',
    name: 'PlayBeat Premium',
    desc: 'Navy sidebar · silver surfaces · cyan glow',
    canvas: '#edf1f8',
    side: 'linear-gradient(180deg,#10203f,#081226)',
    card: '#ffffff',
    accent: '#2563eb',
    line: '#dbe3f0',
    dark: false,
    pair: 'midnight-navy',
  },
]

const STORAGE_KEY = 'pb-admin-theme-v3'

function isThemeId(value: string | null): value is ThemeId {
  return (
    value === 'default' ||
    value === 'playbeat-premium' ||
    value === 'pb-dashboard' ||
    value === 'material-kit' ||
    value === 'custom'
  )
}

/**
 * Admin theme hook.
 *
 * Reads localStorage in a useEffect (never during initial render) to avoid a
 * hydration mismatch: the first client render always reports
 * 'material-kit' (the applied default), then the stored choice — if any —
 * is applied after mount. Writes back on every change.
 *
 * The active theme is also mirrored onto <html data-pb-theme="…"> after mount.
 * The (DashboardLayout) wrapper keeps className="pbadmin" +
 * data-pb-theme for the main shell; the html mirror additionally lets the
 * bridge CSS restyle Radix *portal* overlays (dialogs, dropdown menus, the
 * mobile drawer sheet) which render outside the wrapper at document.body.
 * /login never mounts this hook, so it is never themed.
 */
export function useAdminTheme(): [ThemeId, (next: ThemeId) => void] {
  const [theme, setTheme] = useState<ThemeId>('material-kit')

  // Reads persisted selection after mount (hydration-safe). The legacy
  // 'pb-admin-theme-v2' key is deliberately ignored — 2026-12-06 retires the
  // pb-dashboard default in favour of 'material-kit' (owner instruction:
  // apply the material-kit-react admin dashboard).
  useEffect(() => {
    try {
      const stored = window.localStorage.getItem(STORAGE_KEY)
      if (isThemeId(stored)) setTheme(stored)
    } catch {
      /* storage unavailable (private mode / disabled) — stay on the applied
         default ('material-kit') */
    }
  }, [])

  // Mirror the active theme onto <html> for portaled overlay styling.
  useEffect(() => {
    const root = document.documentElement
    root.setAttribute('data-pb-theme', theme)
    return () => {
      root.removeAttribute('data-pb-theme')
    }
  }, [theme])

  const setThemePersisted = useCallback((next: ThemeId) => {
    setTheme(next)
    try {
      window.localStorage.setItem(STORAGE_KEY, next)
    } catch {
      /* ignore write failures */
    }
  }, [])

  return [theme, setThemePersisted]
}

/**
 * Theme Studio — small polished picker rendered in the header, before the
 * profile/notification area. Lists ADMIN_THEMES with preview swatches
 * (sidebar-gradient chip + accent dot) and a checkmark on the active preset.
 */
export function ThemeStudio({
  theme,
  onChange,
}: {
  theme: ThemeId
  onChange: (next: ThemeId) => void
}) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <span
          title='Theme Studio'
          aria-label='Theme Studio'
          className='hover:text-primary px-15 group focus:ring-0 rounded-full flex justify-center items-center cursor-pointer text-gray relative'
        >
          <Icon
            icon='solar:pallete-2-bold-duotone'
            width={20}
            height={20}
            className='text-foreground dark:text-muted-foreground group-hover:text-primary dark:group-hover:text-primary'
          />
        </span>
      </DropdownMenuTrigger>

      <DropdownMenuContent align='end' sideOffset={10} className='w-[268px] p-2'>
        <DropdownMenuLabel className='px-2 py-1.5'>
          <p className='text-[11px] font-semibold uppercase tracking-wider text-muted-foreground'>
            Theme Studio
          </p>
        </DropdownMenuLabel>
        <DropdownMenuSeparator />

        {ADMIN_THEMES.map((preset) => {
          const isActive = theme === preset.id
          return (
            <DropdownMenuItem
              key={preset.id}
              onClick={() => onChange(preset.id)}
              className='items-center gap-3 rounded-lg px-2 py-2 cursor-pointer'
            >
              {/* preview: sidebar gradient chip with accent dot */}
              <span
                aria-hidden
                className='h-9 w-9 shrink-0 rounded-lg border border-border flex items-center justify-center'
                style={{ background: preset.side }}
              >
                <span
                  className='h-2.5 w-2.5 rounded-full ring-2 ring-white/40'
                  style={{ background: preset.accent }}
                />
              </span>

              <span className='flex flex-col min-w-0'>
                <span className='text-sm font-semibold text-foreground leading-tight'>
                  {preset.name}
                </span>
                <span className='text-xs text-muted-foreground truncate'>
                  {preset.desc}
                </span>
              </span>

              {isActive ? <Check className='ml-auto h-4 w-4 shrink-0 text-primary' /> : null}
            </DropdownMenuItem>
          )
        })}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
