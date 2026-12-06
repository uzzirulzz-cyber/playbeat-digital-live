'use client'

import Header from './layout/header/Header'
import Sidebar from './layout/sidebar/Sidebar'
import { useAdminTheme } from '@/admin/AdminThemeKit'

export default function Layout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
  // Admin theme ('default' | 'playbeat-premium' | 'custom'), persisted in
  // localStorage. The hook reads storage after mount, so the first render
  // (and the SSR/static HTML) is always 'default' — no hydration mismatch.
  const [adminTheme, setAdminTheme] = useAdminTheme()

  return (
    <div className='pbadmin flex w-full min-h-screen' data-pb-theme={adminTheme}>
      <div className='page-wrapper flex w-full'>
        {/* Header/sidebar */}
        <div className='xl:block hidden'>
          <Sidebar />
        </div>
        <div className='body-wrapper w-full bg-background'>
          {/* Top Header  */}
          <Header pbTheme={adminTheme} onPbThemeChange={setAdminTheme} />
          {/* Body Content  */}
          <div className={`container mx-auto px-6 py-30`}>{children}</div>
        </div>
      </div>
    </div>
  )
}
