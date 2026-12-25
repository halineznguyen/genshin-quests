export const QuestTypeEnum = {
    Archon: "Archon",
    World: "World",
    Commission: "Commission"
} as const;

export type QuestType = typeof QuestTypeEnum[keyof typeof QuestTypeEnum]; // What does this mean?

export interface NavigationResponse {
    id: string;
    description: string;
    status: boolean;
}

export interface DoneNavigationResponse {
    completed_navigation: NavigationResponse;
    rewards: number | null;
    next_chain_quest: QuestResponse | null;
    next_navigation: NavigationResponse | null;
}

interface QuestBase {
    quest_name: string;
    quest_type: QuestType;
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

export interface QuestListResponse extends QuestBase {
    id: string;
    completed: boolean;
    has_chain_quests: boolean;
}

const BASE_URL = "http://localhost:8000/quest";

// Fetch API Functions

// API: Fetch all quests
export async function getAllQuests(): Promise<QuestListResponse[]> {
    const response = await fetch(`${BASE_URL}/`)
    if (!response.ok) {
        throw new Error(`Failed to fetch quests: ${response.status}`)
    }
    return response.json();
}

// API: Fetch quest by ID
export async function getQuestById(id: string): Promise<QuestResponse> {
    const response = await fetch(`${BASE_URL}/${id}`)
    if (!response.ok) {
        throw new Error(`Failed to fetch quest ${id}: ${response.status}`)
    }
    return response.json();
}

// API: Toggle navigation status
export async function toggleNavigationStatus(navigation_id: string): Promise<DoneNavigationResponse> {
    const response = await fetch(`${BASE_URL}/navigation/${navigation_id}/completed`, { method: "PUT" });
    if (!response.ok) {
        throw new Error(`Failed to fetch quest ${navigation_id}: ${response.status}`)
    }
    return response.json();
}

export interface NavigationCreate {
    description: string;
}

export interface ChainQuestCreate extends Omit<QuestBase, "remaining_days"> {
    remaining_days: string | null;
    navigations: NavigationCreate[];
}

export interface QuestCreate extends ChainQuestCreate {
    chain_quests: ChainQuestCreate[];
    prerequisite_ids: string[];
}

// API: Create a quest (grand quest with optional chain quests)
export async function createQuest(data: QuestCreate): Promise<QuestResponse> {
    const response = await fetch(`${BASE_URL}/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
    });
    if (!response.ok) {
        const body = await response.json().catch(() => null);
        const detail = typeof body?.detail === "string" ? body.detail : `status ${response.status}`;
        throw new Error(`Failed to create quest: ${detail}`);
    }
    return response.json();
}
