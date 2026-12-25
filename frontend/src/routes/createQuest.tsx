import { createFileRoute } from '@tanstack/react-router'
import { CreateQuestPage } from '@/components/CreateQuestPage'

export const Route = createFileRoute('/createQuest')({
  component: CreateQuestPage,
})
