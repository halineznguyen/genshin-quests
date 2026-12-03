"use client";

import {
  useMutation,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import { getQuestById, toggleNavigationStatus } from "../api/questApi";
import {
  MapPinIcon,
  PencilSimpleIcon,
  CheckIcon,
  SketchLogoIcon,
} from "@phosphor-icons/react";
import { Button } from "@/shared/components/ui/button";
import { useState, useEffect } from "react";
import { Toast } from "radix-ui";

interface QuestDetailPanelProps {
  questId: string | null;
  onChainQuestAdvance?: (questId: string) => void;
}

export function QuestDetailPanel({
  questId,
  onChainQuestAdvance,
}: QuestDetailPanelProps) {
  const { data, isLoading, isError } = useQuery({ 
    queryKey: ["quest", questId],
    queryFn: () => getQuestById(questId!),
    enabled: !!questId,
  });

  const [currentNavId, setCurrentNavId] = useState<string | null>(null);
  useEffect(() => {
    setCurrentNavId(data?.navigations.find((nav) => !nav.status)?.id ?? null);
  }, [questId, data]);

  const currentNav = data?.navigations.find((nav) => nav.id === currentNavId);
  
  const queryClient = useQueryClient();
  const mutation = useMutation({
    mutationFn: toggleNavigationStatus,
    onSuccess: (response) => {
      if (response.next_navigation) {
        setCurrentNavId(response.next_navigation.id);
      } else {
        setCurrentNavId(null);
      }

      // if (response.rewards) {
      //     <Toast>`${response.rewards}`</Toast>
      // }

      if (response.next_chain_quest) {
        onChainQuestAdvance?.(response.next_chain_quest.id);
      }
      queryClient.invalidateQueries({ queryKey: ["quest", questId] });
    },
  });

  if (!questId)
    return (
      <p className="w-2/3 p-6 text-main">Select a quest to see details.</p>
    );
  if (isLoading) return <div>Loading quests...</div>;
  if (isError)
    return <div>Something went wrong while fetching your quests.</div>;
  if (!data) return <div>No quests found.</div>;

  return (
    <div className="relative h-full">
      <div className="flex flex-col">
        <div className="flex flex-row justify-between items-center">
          <h2 className="text-main text-5xl">{data.quest_name}</h2>
          <Button className="bg-button-dark">
            Edit Quest
            <PencilSimpleIcon size={24} />
          </Button>
        </div>
        <div className="w-full bg-surface rounded-lg flex flex-row items-center p-2.5">
          <MapPinIcon size={24} className="text-main" />
          {currentNav && (<p className="text-main">{currentNav.description}</p>
          )}
        </div>
        <div className="h-64"></div>
        <div>
          <p className="text-main">Remaining Days {data.remaining_days}</p>
          <p className="text-main">Rewards:</p>
          <div className="relative rounded-b-lg w-16">
            <SketchLogoIcon size={64} />
            <p className="w-full absolute bottom-0 text-main bg-mid justify-center items-center text-center">
              {data.completion_primogems}
            </p>
          </div>
        </div>
      </div>
      <Button
        className="absolute bottom-6 right-6 bg-button-light"
        onClick={() => {
          if (currentNavId) {
            mutation.mutate(currentNavId!);
          }
        }}
      >
        Done Navigation
        <CheckIcon size={24} />
      </Button>
    </div>
  );
}
