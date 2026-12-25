import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import type { QuestListResponse } from "@/api/questApi";
import { getQuestById } from "@/api/questApi";
import { ChainQuestCard } from "@/components/ChainQuestCard";
import crosshair from "@/assets/icons/crosshair.svg";
import formatRemainingDay from "@/utils/formatDate";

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
        <div className="flex flex-col gap-4">
            <button
                type="button"
                aria-expanded={quest.has_chain_quests ? isExpanded : undefined}
                aria-pressed={quest.has_chain_quests ? undefined : isSelected}
                onClick={handleClick}
                className={`flex h-20 w-full cursor-pointer items-center justify-between gap-2.5 rounded-lg border-4 bg-grand-quest p-2.5 text-left text-main ${isSelected ? "border-border-quest" : "border-transparent"}`}
            >
                <span className="flex items-center gap-2.5">
                    <img src={crosshair} alt="" width={40} height={40} />
                    <span className="flex flex-col gap-2">
                        <span className="text-xl leading-none">{quest.quest_name}</span>
                        <span className="text-base leading-5">{formatRemainingDay(quest.remaining_days)}</span>
                    </span>
                </span>
                <span className="text-base">{quest.completion_primogems}</span>
            </button>

            {quest.has_chain_quests && isExpanded && (
                <div className="ml-[35px] flex flex-col gap-4">
                    {isLoading && <p className="text-main">Loading chain quests...</p>}
                    {isError && <p className="text-main">Something went wrong while fetching this quest.</p>}
                    {data && data.chain_quests.map((chain, index) => (
                        <ChainQuestCard
                            key={chain.id}
                            quest={chain}
                            isFirst={index === 0}
                            isSelected={selectedQuestId === chain.id}
                            onSelect={onSelect}
                        />
                    ))}
                </div>
            )}
        </div>
    )
}
