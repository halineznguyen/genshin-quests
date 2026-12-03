import { useQuery } from "@tanstack/react-query";
import { GrandQuestCard } from "./GrandQuestCard";
import { QuestDetailPanel } from "./QuestDetailPanel";
import { getAllQuests, QuestTypeEnum } from "../api/questApi";
import type { QuestType } from "../api/questApi";
import { useState } from "react";
import { ToggleGroup, ToggleGroupItem } from "@/shared/components/ui/toggle-group"

export function QuestPage() {
    const [selectedType, setSelectedType] = useState<QuestType | "All">("All")
    const [selectedQuestId, setSelectedQuestId] = useState<string | null>(null);
    const { data, isLoading, isError } = useQuery({
        queryKey: ['quests'],
        queryFn: getAllQuests,
    });

    if (isLoading) return <div>Loading quests...</div>

    if (isError) return <div>Something went wrong while fetching your quests.</div>

    if (!data) return <div>No quests found</div>
    const filteredQuests = data.filter(
        (quest) => selectedType == "All" || quest.quest_type === selectedType
    )

    return (
        <div className="w-full flex flex-col items-center">
            <ToggleGroup value={[selectedType]} onValueChange={(values: string[]) => setSelectedType((values[0] as QuestType | "All") ?? "All")}>
                <ToggleGroupItem className="text-xl" value="All">All</ToggleGroupItem>
                <ToggleGroupItem className="text-xl" value={QuestTypeEnum.Archon}>Archon</ToggleGroupItem>
                <ToggleGroupItem className="text-xl" value={QuestTypeEnum.World}>World</ToggleGroupItem>
                <ToggleGroupItem className="text-xl" value={QuestTypeEnum.Commission}>Commission</ToggleGroupItem>
            </ToggleGroup>
            <div className="w-full p-6 flex flex-row bg-app">
                {/* Quest sidebar */}
                <div className="w-1/3">
                    {/* For "All" type, add all the types header */}
                    <h2 className="text-main text-xl">{selectedType}</h2>
                    <div className="flex flex-col gap-6">
                        {filteredQuests.map((quest) => (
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
                <div className="w-2/3 p-6">
                    <QuestDetailPanel questId={selectedQuestId} onChainQuestAdvance={setSelectedQuestId} />
                </div>
            </div>
        </div>
    )
}