'use client'

import type { QuestResponse } from "../api/questApi";
import { ChainQuestCard } from "./ChainQuestCard";
import { CrosshairIcon } from "@phosphor-icons/react";

interface GrandQuestCardProps {
    quest: QuestResponse;
}

export function GrandQuestCard({ quest }: GrandQuestCardProps) {
    return (
        <div>
            <div className="w-full chain-quest flex flex-row">
                {/* Icon */}
                <CrosshairIcon size={40}></CrosshairIcon>
                <div className="text-main"></div>
                <div className="flex flex-column">
                    {/* Quest name */}
                    <h6 className="text-main">{quest.quest_name}</h6>
                    {/* Remaining days */}
                    <p className="text-main">{quest.remaining_days}</p>
                </div>
                
                {/* Reward */}
                <p className="text-main">{quest.completion_primogems}</p>
            </div>

            {quest.chain_quests.length > 0 && (
                <div className="w-full ml-5">
                    {quest.chain_quests.map((chain) => (
                        <ChainQuestCard key={chain.id} quest={chain} />
                    ))}
                </div>
            )}
        </div>
    )
}