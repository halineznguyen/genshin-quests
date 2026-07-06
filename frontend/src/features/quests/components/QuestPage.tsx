import { useQuery } from "@tanstack/react-query";
import { GrandQuestCard } from "./GrandQuestCard";
import { getAllQuests } from "../api/questApi";

export function QuestPage() {
    const { data, isLoading, isError } = useQuery({
        queryKey: ['quests'],
        queryFn: getAllQuests,
    });

    if (isLoading) {
        return <div>Loading quests...</div>
    }

    if (isError) {
        return <div>Something went wrong while fetching your quests.</div>
    }

    if (!data) {
        return <div>No quests found</div>
    }

    return (
        <div>
            {data.map((quest) => (
                <GrandQuestCard key={quest.id} quest={quest}/>
            ))}
        </div>
    )
}