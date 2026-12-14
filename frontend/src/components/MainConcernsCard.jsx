import { Brain, GraduationCap, Minus, Users } from "lucide-react";

const CONCERN_META = [
  { key: "Academic", icon: GraduationCap, color: "#239B87" },
  { key: "Emotional", icon: Brain, color: "#53A898" },
  { key: "Personal/Social", icon: Users, color: "#8ABFB5" },
  { key: "None", icon: Minus, color: "#BAC7C5" },
];

export default function MainConcernsCard({ concernBreakdown }) {
  const countMap = Object.fromEntries(
    concernBreakdown.map((item) => [item.category, item.count])
  );

  const rows = CONCERN_META.map((meta) => ({
    ...meta,
    count: countMap[meta.key] || 0,
  }));

  const maxCount = Math.max(1, ...rows.map((r) => r.count));

  return (
    <div className="flex flex-col justify-between rounded-2xl border border-[#E6E5E0] bg-white p-7 shadow-[0_1px_2px_rgba(19,38,53,0.03)]">
      <div>
        <h2 className="text-[22px] font-semibold tracking-tight text-[#132635] sm:text-[24px]">
          Main Concerns
        </h2>

        <div className="mt-7 space-y-6">
          {rows.map((row) => {
            const Icon = row.icon;
            const widthPct =
              row.count === 0
                ? 0
                : Math.max(8, Math.round((row.count / maxCount) * 100));

            return (
              <div
                key={row.key}
                className="grid grid-cols-[165px_1fr_44px] items-center gap-4 sm:grid-cols-[185px_1fr_48px]"
              >
                <div className="flex items-center gap-3 text-[16px] text-[#2B3E50]">
                  <Icon
                    className="h-5 w-5 shrink-0 text-[#5A6B7C]"
                    strokeWidth={1.8}
                  />
                  <span className="truncate font-medium">{row.key}</span>
                </div>

                <div className="h-4 w-full overflow-hidden rounded-full bg-[#F1F0EC]">
                  <div
                    className="h-full rounded-full transition-[width] duration-300 ease-out"
                    style={{
                      width: `${widthPct}%`,
                      backgroundColor: row.color,
                    }}
                  />
                </div>

                <div className="tabular-nums text-right text-[16.5px] font-semibold text-[#132635]">
                  {row.count}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <p className="mt-7 text-[15px] text-[#5A6B7C]">
        Students can select more than one concern.
      </p>
    </div>
  );
}
