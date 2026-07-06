'use client'

import type { QuestResponse } from "../api/questApi"

interface ChainQuestCardProps {
    quest: QuestResponse;
}

export function ChainQuestCard({ quest }: ChainQuestCardProps) {
    return (
        <div className="w-full chain-quest flex flex-row p-2.5 rounded-lg">
            <div className="flex flex-col">
                {/* Quest name */}
                <h6 className="text-main">{quest.quest_name}</h6>
                {/* Remaining days */}
                <p className="text-main">{quest.remaining_days}</p>
            </div>
            
            {/* Reward */}
            <p className="text-main">{quest.completion_primogems}</p>
        </div>
    )
}