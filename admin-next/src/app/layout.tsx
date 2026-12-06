import React from 'react'
import type { Metadata } from 'next'
import { DM_Sans } from 'next/font/google'
import './css/globals.css'
import '../admin/themes-playbeat-premium.css'
import '../admin/themes-playbeat-premium-bridge.css'
import '../admin/themes-pb-dashboard.css'
import '../admin/themes-material-kit.css'
import { ThemeProvider } from '@/components/theme-provider'

const dmSans = DM_Sans({
  subsets: ['latin'],
  display: 'swap',
  variable: '--font-dm-sans',
})

export const metadata: Metadata = {
  title: 'PlayBeat Admin Console',
  description: 'PlayBeat merchant administration — orders, catalog, CRM and integrations.',
  robots: { index: false, follow: false },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang='en' suppressHydrationWarning>
      <head>
        <link rel='icon' href='/favicon.svg' type='image/svg+xml' />
        <meta name='robots' content='noindex, nofollow' />
        <meta name='theme-color' content='#f0f2f5' />
      </head>
      <body className={`${dmSans.className}`}>
        <ThemeProvider
          attribute='class'
          defaultTheme='system'
          enableSystem
          disableTransitionOnChange>
          {children}
        </ThemeProvider>
      </body>
    </html>
  )
}
