import { createFileRoute } from '@tanstack/react-router'
import { QuestPage } from '@/components/QuestPage'

export const Route = createFileRoute('/')({
  component: QuestPage,
})