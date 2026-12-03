const formatDate = (iso: string) =>
  new Date(iso).toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric"
  });


export default function formatRemainingDay(deadline: string | null) {
    if (deadline === null) return;

    const diffs = new Date(deadline).getTime() - Date.now();
    const days = Math.ceil(diffs / (1000 * 60 * 60 *24));
    return `Remaining Days: ${days} (Until ${formatDate(deadline)})`
}