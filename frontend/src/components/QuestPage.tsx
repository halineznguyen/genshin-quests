import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { GrandQuestCard } from "@/components/GrandQuestCard";
import { QuestDetailPanel } from "@/components/QuestDetailPanel";
import { getAllQuests, QuestTypeEnum } from "@/api/questApi";
import type { QuestType } from "@/api/questApi";
import dividerLine from "@/assets/icons/divider-line.svg";
import dividerSlider from "@/assets/icons/divider-slider.svg";

const SECTIONS: { type: QuestType; title: string }[] = [
    { type: QuestTypeEnum.Archon, title: "Archons" },
    { type: QuestTypeEnum.World, title: "World" },
    { type: QuestTypeEnum.Commission, title: "Commissions" },
];

export function QuestPage() {
    const [selectedQuestId, setSelectedQuestId] = useState<string | null>(null);
    const { data, isLoading, isError } = useQuery({
        queryKey: ['quests'],
        queryFn: getAllQuests,
    });

    if (isLoading) return <p className="p-20 text-main">Loading quests...</p>
    if (isError) return <p className="p-20 text-main">Something went wrong while fetching your quests.</p>
    if (!data || data.length === 0) return <p className="p-20 text-main">No quests found.</p>

    return (
        <main className="flex h-[calc(100vh-100px)] gap-4 bg-app px-20 py-12">
            {/* Quest list */}
            <div className="flex w-5/12 shrink-0 flex-col gap-10 overflow-y-auto">
                {SECTIONS.map(({ type, title }) => {
                    const quests = data.filter((quest) => quest.quest_type === type);
                    if (quests.length === 0) return null;
                    return (
                        <section key={type}>
                            <h2 className="mb-3 text-xl leading-none text-main">{title}</h2>
                            <div className="flex flex-col gap-6">
                                {quests.map((quest) => (
                                    <GrandQuestCard
                                        key={quest.id}
                                        quest={quest}
                                        selectedQuestId={selectedQuestId}
                                        onSelect={setSelectedQuestId}
                                    />
                                ))}
                            </div>
                        </section>
                    );
                })}
            </div>

            {/* Divider: full line plus the slider segment */}
            <div aria-hidden className="relative w-1 shrink-0 self-stretch overflow-visible">
                <img src={dividerLine} alt="" width={883} height={4}
                    className="absolute left-0 top-0 max-w-none origin-top-left translate-y-[883px] -rotate-90" />
                <img src={dividerSlider} alt="" width={600} height={4}
                    className="absolute left-0 top-0 max-w-none origin-top-left translate-y-[600px] -rotate-90" />
            </div>

            {/* Quest info */}
            <div className="min-w-0 flex-1 overflow-y-auto pl-2">
                <QuestDetailPanel questId={selectedQuestId} onChainQuestAdvance={setSelectedQuestId} />
            </div>
        </main>
    )
}
