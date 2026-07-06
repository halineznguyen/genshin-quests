'use client'

import { useQuery } from "@tanstack/react-query";
import { getQuestById } from "../api/questApi";
import { MapPin } from "@phosphor-icons/react";
import { Button } from "@/shared/components/ui/button"

interface QuestDetailPanelProps {
    questId: string | null;
}

export function QuestDetailPanel({ questId }: QuestDetailPanelProps) {
    const { data, isLoading, isError } = useQuery({
        queryKey: ['quest', questId],
        queryFn: () => getQuestById(questId!),
        enabled: !!questId,
    });

    if (!questId) return <p className="w-2/3 p-6 text-main">Select a quest to see details.</p>
    if (isLoading) return <div>Loading quests...</div>
    if (isError) return <div>Something went wrong while fetching your quests.</div>
    if (!data) return <div>No quests found.</div>


    return (
        <div className="w-2/3 p-6">
            <h2 className="text-main text-5xl">{data.quest_name}</h2>
            <div className="w-full bg-surface rounded-lg flex flex-row">
                <MapPin size={24} className="text-main"/>
                {data.navigations.map((navigator) => (
                    <p key={navigator.id} className="text-main">{navigator.description}</p>
                ))}
            </div>
            <div>
                <p className="text-main">Remaining Days {data.remaining_days}</p>
                <p className="text-main">Rewards: {data.completion_primogems}</p>
            </div>
            <Button variant="outline">Done Navigation</Button>
        </div>
    )
}