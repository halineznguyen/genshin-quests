import { useQuery } from "@tanstack/react-query";

export function QuestPage() {
    const { data, isLoading, isError } = useQuery({
        queryKey: ['quests'],
        queryFn: getAllQuests,
    });

    if (isLoading)

    if (isError)

    return (
        
    )
}