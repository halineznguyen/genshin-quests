import type { QuestResponse } from "@/api/questApi"
import formatRemainingDay from "@/utils/formatDate"

interface ChainQuestCardProps {
    quest: QuestResponse;
    isSelected: boolean;
    isFirst: boolean;
    onSelect: (id: string) => void;
}

export function ChainQuestCard({ quest, isSelected, isFirst, onSelect }: ChainQuestCardProps) {
    // Connector: a vertical line (continuing from the previous chain's midpoint)
    // that curves into the left edge of this card.
    const connector = [
        "before:absolute before:-left-[17px] before:w-4 before:border-b-4 before:border-l-4",
        "before:border-border-quest before:rounded-bl-xl before:content-['']",
        isFirst ? "before:-top-4 before:h-14" : "before:-top-14 before:h-24",
    ].join(" ");

    return (
        <button
            type="button"
            aria-pressed={isSelected}
            onClick={() => onSelect(quest.id)}
            className={`relative flex h-20 w-full cursor-pointer items-center justify-between rounded-lg border-4 bg-chain-quest p-2.5 text-left text-main ${connector} ${isSelected ? "border-border-quest" : "border-transparent"}`}
        >
            <span className="flex flex-col gap-2">
                <span className="text-xl leading-none">{quest.quest_name}</span>
                <span className="text-base leading-5">{formatRemainingDay(quest.remaining_days)}</span>
            </span>
            <span className="text-base">{quest.completion_primogems}</span>
        </button>
    )
}
