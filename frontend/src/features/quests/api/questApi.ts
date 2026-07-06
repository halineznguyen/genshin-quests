export const QuestTypeEnum = {
    Archon: "Archon",
    World: "World",
    Commission: "Commission"
} as const;

export type QuestType = typeof QuestTypeEnum[keyof typeof QuestTypeEnum]; // What does this mean?

interface NavigationResponse {
    id: string;
    description: string;
    status: boolean;
}

interface QuestBase {
    quest_name: string;
    quest_type: typeof QuestTypeEnum;
    completion_primogems: number;
    remaining_days: string | null;
}

export interface PrerequisiteResponse extends QuestBase {
    id: string;
    completed: boolean
}

export interface QuestResponse extends QuestBase {
    id: string;
    completed: boolean;
    grand_quest_id: string | null;
    navigations: Array<NavigationResponse>;
    chain_quests: Array<QuestResponse>;
    is_locked: boolean;
    prerequisites: Array<PrerequisiteResponse> | null;
}

const BASE_URL = "http://localhost:8000/quest";

export async function getAllQuests(): Promise<QuestResponse[]> {
    const response = await fetch(`${BASE_URL}`)
    if (!response.ok) {
        throw new Error(`Failed to fetch quests: ${response.status}`)
    }
    return response.json();
}