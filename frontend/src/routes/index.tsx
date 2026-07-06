import { createFileRoute } from '@tanstack/react-router'
import { QuestPage } from '../features/quests/components/QuestPage'

export const Route = createFileRoute('/')({
  component: QuestPage,
})