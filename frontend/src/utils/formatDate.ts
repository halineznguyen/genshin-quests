const MS_PER_DAY = 1000 * 60 * 60 * 24;

const formatDate = (date: Date) =>
  date.toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  });

// Midnight (local time) of the given date, so we compare whole calendar days
// instead of 24-hour blocks.
const startOfDay = (date: Date) =>
  new Date(date.getFullYear(), date.getMonth(), date.getDate());

/** Whole calendar days from today until the deadline. Negative when overdue. */
export function getRemainingDays(deadline: string, now: Date = new Date()): number {
  const diff = startOfDay(new Date(deadline)).getTime() - startOfDay(now).getTime();
  return Math.round(diff / MS_PER_DAY);
}

/** e.g. "Remaining Days: 3 (Until 20/06/2026)", "Due today", "Overdue by 2 days". */
export default function formatRemainingDay(deadline: string | null) {
  if (!deadline) return "No deadline";

  const days = getRemainingDays(deadline);
  const until = formatDate(new Date(deadline));

  if (days < 0) {
    const overdue = Math.abs(days);
    return `Overdue by ${overdue} ${overdue === 1 ? "day" : "days"} (Was ${until})`;
  }
  if (days === 0) return `Due today (${until})`;
  return `Remaining Days: ${days} (Until ${until})`;
}
