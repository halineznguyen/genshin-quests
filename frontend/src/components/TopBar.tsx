import { Link } from "@tanstack/react-router";
import { Button } from "@/components/ui/button";
import arrowLeft from "@/assets/icons/arrow-left.svg";
import arrowRight from "@/assets/icons/arrow-right.svg";
import stack from "@/assets/icons/stack.svg";
import notebook from "@/assets/icons/notebook.svg";
import newspaperClipping from "@/assets/icons/newspaper-clipping.svg";
import article from "@/assets/icons/article.svg";
import rowsPlusBottom from "@/assets/icons/rows-plus-bottom.svg";

// Only the first tab (all quests) has a page so far; the others are placeholders.
const placeholderTabs = [
  { label: "Notebook", icon: notebook },
  { label: "News", icon: newspaperClipping },
  { label: "Articles", icon: article },
];

export function TopBar() {
  return (
    <header className="relative flex h-[100px] items-center justify-between bg-surface px-20">
      <h1 className="text-[25px] leading-none text-main">Quests</h1>

      <nav
        aria-label="Sections"
        className="absolute left-1/2 top-0 flex h-full -translate-x-1/2 items-center gap-10"
      >
        <button type="button" aria-label="Previous section" className="mr-8 cursor-pointer">
          <img src={arrowLeft} alt="" width={30} height={30} />
        </button>
        <Link to="/" aria-label="Quests" className="[&.active]:opacity-100">
          <img src={stack} alt="" width={60} height={60} />
        </Link>
        {placeholderTabs.map((tab) => (
          <button key={tab.label} type="button" aria-label={tab.label} className="cursor-pointer">
            <img src={tab.icon} alt="" width={60} height={60} />
          </button>
        ))}
        <button type="button" aria-label="Next section" className="ml-8 cursor-pointer">
          <img src={arrowRight} alt="" width={30} height={30} />
        </button>
      </nav>

      <Button asChild className="h-[50px] gap-2.5 bg-mid p-2.5 text-base text-main hover:bg-mid/80">
        <Link to="/createQuest">
          Create a Quest
          <img src={rowsPlusBottom} alt="" width={24} height={24} />
        </Link>
      </Button>
    </header>
  );
}
