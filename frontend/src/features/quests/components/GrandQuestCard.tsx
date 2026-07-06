'use client'


import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { QuestListResponse } from "../api/questApi";
import { getQuestById } from "../api/questApi";
import { ChainQuestCard } from "./ChainQuestCard";
import { CrosshairIcon } from "@phosphor-icons/react";

interface GrandQuestCardProps {
    quest: QuestListResponse;
}

export function GrandQuestCard({ quest }: GrandQuestCardProps) {
    const hasChainQuests = quest.chain_quests.length > 0;
    const [isExpanded, setIsExpanded] = useState(false);

    const { data, isLoading, isError } = useQuery({
        queryKey: ['quest', quest.id],
        queryFn: () => getQuestById(quest.id),
        enabled: isExpanded,
    });

    return (
        <div className="flex flex-col gap-6">
            <div 
            className="w-full chain-quest flex flex-row grand-quest p-2.5 rounded-lg justify-between items-center"
            onClick={() => setIsExpanded((prev) => !prev)}
            >
                <div className="flex flex-row items-center gap-2.5">
                    {/* Icon */}
                    <CrosshairIcon size={40}></CrosshairIcon>
                    <div className="flex flex-col">
                        {/* Quest name */}
                        <h6 className="text-main">{quest.quest_name}</h6>
                        {/* Remaining days */}
                        <p className="text-main">{quest.remaining_days}</p>
                    </div>
                </div>
                
                {/* Reward */}
                <p className="text-main">{quest.completion_primogems}</p>
            </div>

            {isExpanded && (
                <div className="w-full ml-5 flex flex-col gap-2">
                    {isLoading && <p>Loading chain quests...</p>}
                    {isError && <p>Something went wrong while fetching this quest.</p>}
                    {data && data.chain_quests.map((chain) => (
                        <ChainQuestCard key={chain.id} quest={chain} />
                    ))}
                </div>
            )}
        </div>
        
    )
}