import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/createQuest')({
  component: RouteComponent,
})

function RouteComponent() {
  return <div>Hello "/about"!</div>
}
