import { createRootRoute, Outlet } from '@tanstack/react-router'
import { TopBar } from '@/components/TopBar'

const RootLayout = () => (
  <>
    <TopBar />
    <Outlet />
  </>
)

export const Route = createRootRoute({ component: RootLayout })
