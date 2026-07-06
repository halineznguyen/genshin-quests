'use client'

import type { QuestResponse } from "../api/questApi"

interface ChainQuestCardProps {
    quest: QuestResponse;
    isSelected: boolean;
    onSelect: (id: string) => void; // what is this doing?
}

export function ChainQuestCard({ quest, isSelected, onSelect }: ChainQuestCardProps) {
    return (
        <div className={`w-full bg-chain-quest flex flex-row p-2.5 rounded-lg justify-between items-center ${isSelected ? 'ring-2 ring-border-quest' : '' }`}
        onClick={() => onSelect(quest.id)}
        >
            <div className="flex flex-col" >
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