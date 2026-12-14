export function StressBadge({ level }) {
  const styles = {
    High: {
      bg: "bg-[#FCEAEA]",
      text: "text-[#B13630]",
      dot: "bg-[#DC4E46]",
    },
    Medium: {
      bg: "bg-[#FDF4DF]",
      text: "text-[#9D6B14]",
      dot: "bg-[#E2A538]",
    },
    Low: {
      bg: "bg-[#E6F4EF]",
      text: "text-[#196D58]",
      dot: "bg-[#229B87]",
    },
  };

  const theme = styles[level] || styles.Low;

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full px-3.5 py-1 text-[15px] font-medium ${theme.bg} ${theme.text}`}
    >
      <span className={`h-2.5 w-2.5 rounded-full ${theme.dot}`} aria-hidden="true" />
      <span>{level}</span>
    </span>
  );
}
