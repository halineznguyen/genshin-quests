'use client'

import { ChainQuestCard } from "./ChainQuestCard";
import { CrosshairIcon } from "@phosphor-icons/react";

export function GrandQuestCard() {
    return (
        <div>
            <div className="w-full chain-quest flex flex-row">
                {/* Icon */}
                <CrosshairIcon size={40}></CrosshairIcon>
                <div className="text-main"></div>
                <div className="flex flex-column">
                    {/* Quest name */}
                    <h6 className="text-main">Quest Title</h6>
                    {/* Remaining days */}
                    <p className="text-main">Remaining Days: 3 days</p>
                </div>
                
                {/* Reward */}
                <p className="text-main">60</p>
            </div>

            {chain_quest.length > 0 && (
                <div className="w-full ml-5">
                    {chain_quest.map((chain, index) => (
                        <ChainQuestCard key={index} />
                    ))}
                </div>
            )}
        </div>
    )
}