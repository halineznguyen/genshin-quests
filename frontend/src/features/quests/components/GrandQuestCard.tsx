'use client'


import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { QuestListResponse } from "../api/questApi";
import { getQuestById } from "../api/questApi";
import { ChainQuestCard } from "./ChainQuestCard";
import { CrosshairIcon } from "@phosphor-icons/react";
import formatRemainingDay from "../services/formatDate";

interface GrandQuestCardProps {
    quest: QuestListResponse;
    selectedQuestId: string | null;
    onSelect: (id: string) => void;
}

export function GrandQuestCard({ quest, selectedQuestId, onSelect }: GrandQuestCardProps) {
    const [isExpanded, setIsExpanded] = useState(false);

    const { data, isLoading, isError } = useQuery({
        queryKey: ['quest', quest.id],
        queryFn: () => getQuestById(quest.id),
        enabled: isExpanded && quest.has_chain_quests,
    });

    const handleClick = () => {
        if (quest.has_chain_quests) {
            setIsExpanded((prev) => !prev)
        } else {
            onSelect(quest.id)
        }
    }

    const isSelected = selectedQuestId === quest.id;

    return (
        <div className="flex flex-col gap-6">
            <div 
            className={`w-full bg-grand-quest flex flex-row grand-quest p-2.5 rounded-lg justify-between items-center ${isSelected ? 'ring-2 ring-border-quest' : '' }`}
            onClick={handleClick}
            >
                <div className="flex flex-row items-center gap-2.5">
                    {/* Icon */}
                    <CrosshairIcon size={40} className="text-main"></CrosshairIcon>
                    <div className="flex flex-col">
                        {/* Quest name */}
                        <h6 className="text-main text-xl">{quest.quest_name}</h6>
                        {/* Remaining days */}
                        <p className="text-main">{formatRemainingDay(quest.remaining_days)}</p>
                    </div>
                </div>
                
                {/* Reward */}
                <p className="text-main">{quest.completion_primogems}</p>
            </div>

            {quest.has_chain_quests && isExpanded && (
                <div className="w-full flex flex-col gap-2">
                    {isLoading && <p>Loading chain quests...</p>}
                    {isError && <p>Something went wrong while fetching this quest.</p>}
                    {data && data.chain_quests.map((chain) => (
                        <ChainQuestCard 
                        key={chain.id} 
                        quest={chain}
                        isSelected={selectedQuestId===chain.id}
                        onSelect={onSelect}
                        />
                    ))}
                </div>
            )}
        </div>
        
    )
}