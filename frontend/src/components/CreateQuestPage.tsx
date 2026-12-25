import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "@tanstack/react-router";
import { createQuest, getAllQuests, QuestTypeEnum } from "@/api/questApi";
import type { QuestType, QuestCreate } from "@/api/questApi";
import { Button } from "@/components/ui/button";

interface QuestDraft {
    quest_name: string;
    quest_type: QuestType;
    completion_primogems: string;
    has_due_date: boolean;
    due_date: string;
    navigations: string[];
}

const emptyDraft = (): QuestDraft => ({
    quest_name: "",
    quest_type: QuestTypeEnum.Archon,
    completion_primogems: "",
    has_due_date: false,
    due_date: "",
    navigations: [""],
});

const field = "h-10 w-full rounded-lg bg-mid px-2.5 text-base text-main placeholder:text-main/60 outline-none focus-visible:ring-2 focus-visible:ring-border-quest";
const label = "flex items-center gap-2.5 rounded-lg bg-mid px-2.5 text-base text-main";

function toPayload(d: QuestDraft) {
    return {
        quest_name: d.quest_name.trim(),
        quest_type: d.quest_type,
        completion_primogems: Number(d.completion_primogems || 0),
        remaining_days: d.has_due_date && d.due_date ? new Date(d.due_date).toISOString() : null,
        navigations: d.navigations.map((n) => n.trim()).filter(Boolean).map((description) => ({ description })),
    };
}

interface QuestFieldsProps {
    draft: QuestDraft;
    onChange: (draft: QuestDraft) => void;
    idPrefix: string;
}

// Name / type / primogems / due date: shared by the grand quest and every chain quest.
function QuestFields({ draft, onChange, idPrefix }: QuestFieldsProps) {
    const set = <K extends keyof QuestDraft>(key: K, value: QuestDraft[K]) => onChange({ ...draft, [key]: value });
    return (
        <div className="flex flex-col gap-3">
            <input
                aria-label="Quest name" placeholder="Quest Name" required maxLength={200}
                value={draft.quest_name} onChange={(e) => set("quest_name", e.target.value)}
                className={field}
            />
            <select
                aria-label="Quest type" value={draft.quest_type}
                onChange={(e) => set("quest_type", e.target.value as QuestType)}
                className={field}
            >
                {Object.values(QuestTypeEnum).map((t) => <option key={t} value={t} className="bg-app">{t}</option>)}
            </select>
            <label className={`${label} h-10 justify-between`}>
                Primogems Amount:
                <input
                    type="number" min={0} max={1000000} required placeholder="Number"
                    value={draft.completion_primogems} onChange={(e) => set("completion_primogems", e.target.value)}
                    className="w-28 bg-transparent text-right outline-none"
                />
            </label>
            <div className={`${label} h-10`}>
                <input
                    id={`${idPrefix}-due`} type="checkbox" checked={draft.has_due_date}
                    onChange={(e) => set("has_due_date", e.target.checked)}
                    className="size-4 accent-border-quest"
                />
                <label htmlFor={`${idPrefix}-due`}>Due Date</label>
                {draft.has_due_date && (
                    <input
                        type="datetime-local" aria-label="Due date" required value={draft.due_date}
                        onChange={(e) => set("due_date", e.target.value)}
                        className="ml-auto bg-transparent outline-none [color-scheme:dark]"
                    />
                )}
            </div>
        </div>
    );
}

// Vertical list of navigation steps with a "+" button, joined by a connector line.
function NavigationList({ navigations, onChange }: { navigations: string[]; onChange: (n: string[]) => void }) {
    return (
        <ol className="flex flex-col items-start gap-0">
            {navigations.map((text, i) => (
                <li key={i} className="flex flex-col items-start">
                    <span className="ml-8 h-6 w-1 bg-border-quest" aria-hidden />
                    <span className="flex items-center gap-2">
                        <input
                            aria-label={`Navigation ${i + 1}`} placeholder={`Navigation ${i + 1}: write something here`}
                            maxLength={500} value={text}
                            onChange={(e) => onChange(navigations.map((n, j) => (j === i ? e.target.value : n)))}
                            className={`${field} w-72`}
                        />
                        {navigations.length > 1 && (
                            <button
                                type="button" aria-label={`Remove navigation ${i + 1}`}
                                onClick={() => onChange(navigations.filter((_, j) => j !== i))}
                                className="cursor-pointer px-1 text-main"
                            >×</button>
                        )}
                    </span>
                </li>
            ))}
            <li className="flex flex-col items-start">
                <span className="ml-8 h-6 w-1 bg-border-quest" aria-hidden />
                <button
                    type="button" aria-label="Add navigation" onClick={() => onChange([...navigations, ""])}
                    className="size-9 cursor-pointer rounded-lg bg-mid text-xl leading-none text-main hover:bg-mid/80"
                >+</button>
            </li>
        </ol>
    );
}

export function CreateQuestPage() {
    const navigate = useNavigate();
    const queryClient = useQueryClient();
    const { data: existing = [] } = useQuery({ queryKey: ["quests"], queryFn: getAllQuests });

    const [grand, setGrand] = useState<QuestDraft>(emptyDraft());
    const [standalone, setStandalone] = useState(true);
    const [chains, setChains] = useState<QuestDraft[]>([emptyDraft()]);
    const [prereqs, setPrereqs] = useState<string[]>([]);

    const mutation = useMutation({
        mutationFn: createQuest,
        onSuccess: async () => {
            await queryClient.invalidateQueries({ queryKey: ["quests"] });
            navigate({ to: "/" });
        },
    });

    const updateChain = (i: number, draft: QuestDraft) => setChains(chains.map((c, j) => (j === i ? draft : c)));

    const hasEmptyNavigations = (d: QuestDraft) => !d.navigations.some((n) => n.trim());
    const incomplete = standalone ? hasEmptyNavigations(grand) : chains.length === 0 || chains.some(hasEmptyNavigations);

    function handleSubmit(e: React.FormEvent) {
        e.preventDefault();
        const base = toPayload(grand);
        const payload: QuestCreate = {
            ...base,
            navigations: standalone ? base.navigations : [],
            chain_quests: standalone ? [] : chains.map(toPayload),
            prerequisite_ids: prereqs,
        };
        mutation.mutate(payload);
    }

    return (
        <main className="min-h-[calc(100vh-100px)] bg-app px-20 py-12 text-main">
            <form onSubmit={handleSubmit} className="flex flex-col gap-10">
                <section aria-labelledby="grand-heading">
                    <h2 id="grand-heading" className="mb-3 text-xl leading-none">Grand Quest</h2>
                    <div className="flex flex-wrap items-start gap-6 rounded-lg border-4 border-border-quest bg-grand-quest p-4">
                        <div className="w-96"><QuestFields draft={grand} onChange={setGrand} idPrefix="grand" /></div>
                        <fieldset className="flex h-52 min-w-64 flex-1 flex-col gap-1 overflow-y-auto rounded-lg bg-mid p-2.5">
                            <legend className="sr-only">Prerequisite quests</legend>
                            <span className="text-base">Prerequisite Quests</span>
                            {existing.length === 0 && <span className="text-base opacity-60">No quests yet.</span>}
                            {existing.map((q) => (
                                <label key={q.id} className="flex items-center gap-2 text-base">
                                    <input
                                        type="checkbox" className="size-4 accent-border-quest"
                                        checked={prereqs.includes(q.id)}
                                        onChange={(e) => setPrereqs(e.target.checked ? [...prereqs, q.id] : prereqs.filter((p) => p !== q.id))}
                                    />
                                    {q.quest_name}
                                </label>
                            ))}
                        </fieldset>
                        <label className="flex w-full items-center gap-2.5 text-base">
                            <input
                                type="checkbox" checked={standalone} onChange={(e) => setStandalone(e.target.checked)}
                                className="size-6 accent-border-quest"
                            />
                            Standalone Quest
                        </label>
                    </div>
                </section>

                <section aria-labelledby="chain-heading">
                    <h2 id="chain-heading" className="mb-3 text-xl leading-none">Chain Quests/Navigations</h2>
                    {standalone ? (
                        <NavigationList navigations={grand.navigations} onChange={(navigations) => setGrand({ ...grand, navigations })} />
                    ) : (
                        <div className="flex items-start gap-0 overflow-x-auto pb-4">
                            {chains.map((chain, i) => (
                                <div key={i} className="flex items-start">
                                    {i > 0 && <span className="mt-[170px] h-1 w-12 shrink-0 bg-border-quest" aria-hidden />}
                                    <div className="flex w-96 shrink-0 flex-col">
                                        <div className="rounded-lg border-4 border-border-quest bg-chain-quest p-4">
                                            <div className="mb-2 flex items-center justify-between text-base">
                                                Chain Quest {i + 1}
                                                {chains.length > 1 && (
                                                    <button
                                                        type="button" aria-label={`Remove chain quest ${i + 1}`}
                                                        onClick={() => setChains(chains.filter((_, j) => j !== i))}
                                                        className="cursor-pointer px-1"
                                                    >×</button>
                                                )}
                                            </div>
                                            <QuestFields draft={chain} onChange={(d) => updateChain(i, d)} idPrefix={`chain-${i}`} />
                                        </div>
                                        <NavigationList navigations={chain.navigations} onChange={(navigations) => updateChain(i, { ...chain, navigations })} />
                                    </div>
                                </div>
                            ))}
                            <span className="mt-[170px] h-1 w-12 shrink-0 bg-border-quest" aria-hidden />
                            <button
                                type="button" aria-label="Add chain quest" onClick={() => setChains([...chains, emptyDraft()])}
                                className="mt-24 size-24 shrink-0 cursor-pointer rounded-lg bg-chain-quest text-4xl leading-none text-main hover:bg-chain-quest/80"
                            >+</button>
                        </div>
                    )}
                </section>

                <div className="flex items-center gap-4">
                    <Button type="submit" disabled={mutation.isPending || incomplete} className="h-[50px] bg-mid p-2.5 text-base text-main hover:bg-mid/80">
                        {mutation.isPending ? "Creating..." : "Create Quest"}
                    </Button>
                    {incomplete && <span className="text-base opacity-70">Add at least one navigation to each quest.</span>}
                    {mutation.isError && <span role="alert" className="text-base text-destructive">{mutation.error.message}</span>}
                </div>
            </form>
        </main>
    );
}
