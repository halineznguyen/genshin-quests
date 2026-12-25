import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { getQuestById, toggleNavigationStatus } from "@/api/questApi";
import formatRemainingDay from "@/utils/formatDate";
import { Button } from "@/components/ui/button";
import mapPin from "@/assets/icons/map-pin.svg";
import rowsPlusBottomStep from "@/assets/icons/rows-plus-bottom-step.svg";
import pencilSimple from "@/assets/icons/pencil-simple.svg";
import check from "@/assets/icons/check.svg";
import sketchLogo from "@/assets/icons/sketch-logo.svg";

interface QuestDetailPanelProps {
  questId: string | null;
  onChainQuestAdvance?: (questId: string) => void;
}

export function QuestDetailPanel({ questId, onChainQuestAdvance }: QuestDetailPanelProps) {
  const [showSteps, setShowSteps] = useState(false);
  const queryClient = useQueryClient();

  const { data, isLoading, isError } = useQuery({
    queryKey: ["quest", questId],
    queryFn: () => getQuestById(questId as string),
    enabled: !!questId,
  });

  const mutation = useMutation({
    mutationFn: toggleNavigationStatus,
    onSuccess: (response) => {
      if (response.next_chain_quest) {
        onChainQuestAdvance?.(response.next_chain_quest.id);
      }
      queryClient.invalidateQueries({ queryKey: ["quest"] });
      queryClient.invalidateQueries({ queryKey: ["quests"] });
    },
  });

  if (!questId) return <p className="text-main">Select a quest to see details.</p>;
  if (isLoading) return <p className="text-main">Loading quest...</p>;
  if (isError) return <p className="text-main">Something went wrong while fetching your quest.</p>;
  if (!data) return <p className="text-main">No quest found.</p>;

  // Derived from server data: the first navigation that is not done yet.
  const currentNav = data.navigations.find((nav) => !nav.status);

  return (
    <div className="flex min-h-full flex-col text-main">
      <div className="flex items-center justify-between gap-4">
        <h2 className="min-w-0 text-[49px] leading-[1.6]">{data.quest_name}</h2>
        <Button className="h-[50px] gap-2.5 bg-surface p-2.5 text-base text-main hover:bg-surface/80">
          Edit Quest
          <img src={pencilSimple} alt="" width={24} height={24} />
        </Button>
      </div>

      <div className="mt-[54px] flex min-h-10 items-center gap-2.5 bg-surface p-2.5 text-base leading-5">
        <img src={mapPin} alt="" width={24} height={24} />
        <button
          type="button"
          aria-label="Show navigation as the steps"
          aria-pressed={showSteps}
          onClick={() => setShowSteps((prev) => !prev)}
          className="cursor-pointer"
        >
          <img src={rowsPlusBottomStep} alt="" width={32} height={32} />
        </button>
        <p>Navigation: {currentNav ? currentNav.description : "All navigations completed"}</p>
      </div>

      <div className="flex-1 py-4">
        {showSteps && (
          <ol className="flex flex-col gap-2 text-base leading-5">
            {data.navigations.map((nav, index) => (
              <li key={nav.id} className={nav.status ? "opacity-60 line-through" : ""}>
                {index + 1}. {nav.description}
              </li>
            ))}
          </ol>
        )}
      </div>

      <div className="flex flex-col gap-7 text-base leading-5">
        <p>{formatRemainingDay(data.remaining_days)}</p>
        <p>Quest Completion Reward</p>
        <div className="relative size-[100px] rounded-lg bg-border-quest">
          <img src={sketchLogo} alt="" width={88} height={88} className="absolute left-1.5 top-1.5 max-w-none" />
          <p className="absolute left-0 top-[76px] h-6 w-full rounded-b-lg bg-mid text-center">
            {data.completion_primogems}
          </p>
        </div>
      </div>

      <div className="mt-10 flex justify-end">
        <Button
          className="h-[50px] gap-2.5 bg-mid p-2.5 text-base text-main hover:bg-mid/80"
          disabled={!currentNav || data.is_locked || mutation.isPending}
          onClick={() => currentNav && mutation.mutate(currentNav.id)}
        >
          Done Navigation
          <img src={check} alt="" width={24} height={24} />
        </Button>
      </div>
    </div>
  );
}
