import { useQuery } from "@tanstack/react-query";
import { GrandQuestCard } from "./GrandQuestCard";
import { QuestDetailPanel } from "./QuestDetailPanel";
import { getAllQuests } from "../api/questApi";
import { useState } from "react";

export function QuestPage() {
    const [selectedQuestId, setSelectedQuestId] = useState<string | null>(null);
    const { data, isLoading, isError } = useQuery({
        queryKey: ['quests'],
        queryFn: getAllQuests,
    });

    if (isLoading) return <div>Loading quests...</div>

    if (isError) return <div>Something went wrong while fetching your quests.</div>

    if (!data) return <div>No quests found</div>

    return (
        <div className="w-full p-6 flex flex-row bg-app">
            {/* Nav bar for quest types */}
            {/* Quest sidebar */}
            <div className="w-1/3">
                <h2 className="text-main">Quests</h2>
                <div className="flex flex-col gap-6">
                    {data.map((quest) => (
                        <GrandQuestCard 
                        key={quest.id} 
                        quest={quest}
                        selectedQuestId={selectedQuestId}
                        onSelect={setSelectedQuestId}
                        />
                    ))}
                </div>
            </div>

            {/* Quest info */}
            <div className="w-2/3">
                <QuestDetailPanel questId={selectedQuestId} />
            </div>
        </div>
    )
}