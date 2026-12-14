import { useState } from "react";

const SLICE_CONFIG = [
  { level: "Low", color: "#239B87" },
  { level: "Medium", color: "#E5B047" },
  { level: "High", color: "#E06B5E" },
];

function polarToCartesian(cx, cy, r, angleDeg) {
  const rad = ((angleDeg - 90) * Math.PI) / 180;
  return {
    x: cx + r * Math.cos(rad),
    y: cy + r * Math.sin(rad),
  };
}

function describeArc(cx, cy, outerR, innerR, startAngle, endAngle) {
  const startOuter = polarToCartesian(cx, cy, outerR, endAngle);
  const endOuter = polarToCartesian(cx, cy, outerR, startAngle);
  const startInner = polarToCartesian(cx, cy, innerR, endAngle);
  const endInner = polarToCartesian(cx, cy, innerR, startAngle);
  const largeArc = endAngle - startAngle <= 180 ? "0" : "1";

  return [
    "M",
    startOuter.x,
    startOuter.y,
    "A",
    outerR,
    outerR,
    0,
    largeArc,
    0,
    endOuter.x,
    endOuter.y,
    "L",
    endInner.x,
    endInner.y,
    "A",
    innerR,
    innerR,
    0,
    largeArc,
    1,
    startInner.x,
    startInner.y,
    "Z",
  ].join(" ");
}

export default function StressDoughnutCard({
  stressDistribution,
  totalResponses,
}) {
  const [hovered, setHovered] = useState(null);

  const countMap = Object.fromEntries(
    stressDistribution.map((item) => [item.level, item.count])
  );

  const slices = SLICE_CONFIG.map((cfg) => ({
    ...cfg,
    count: countMap[cfg.level] || 0,
  }));

  const activeSlices = slices.filter((s) => s.count > 0);
  const gapDeg = activeSlices.length > 1 ? 3.5 : 0;

  let currentAngle = 0;
  const arcData = activeSlices.map((slice) => {
    const sweep = (slice.count / Math.max(1, totalResponses)) * 360;
    const start = currentAngle + gapDeg / 2;
    const end = currentAngle + sweep - gapDeg / 2;
    currentAngle += sweep;
    return {
      ...slice,
      start,
      end: Math.max(start + 1, end),
      fullCircle: activeSlices.length === 1,
    };
  });

  return (
    <div className="rounded-2xl border border-[#E6E5E0] bg-white p-7 shadow-[0_1px_2px_rgba(19,38,53,0.03)]">
      <h2 className="text-[22px] font-semibold tracking-tight text-[#132635] sm:text-[24px]">
        Stress Distribution
      </h2>

      <div className="mt-6 flex flex-col items-center gap-8 sm:flex-row sm:justify-between xl:gap-12">
        {/* Enlarged Doughnut SVG */}
        <div className="relative h-[236px] w-[236px] shrink-0">
          <svg
            viewBox="0 0 240 240"
            className="h-full w-full"
            role="img"
            aria-label="Stress distribution doughnut chart"
          >
            {totalResponses === 0 ? (
              <circle
                cx="120"
                cy="120"
                r="84"
                fill="none"
                stroke="#EFEFEA"
                strokeWidth="34"
              />
            ) : (
              arcData.map((slice) => {
                const isDimmed = hovered && hovered !== slice.level;
                if (slice.fullCircle) {
                  return (
                    <circle
                      key={slice.level}
                      cx="120"
                      cy="120"
                      r="84"
                      fill="none"
                      stroke={slice.color}
                      strokeWidth="34"
                      onMouseEnter={() => setHovered(slice.level)}
                      onMouseLeave={() => setHovered(null)}
                      className="transition-opacity duration-200"
                      style={{ opacity: isDimmed ? 0.45 : 1 }}
                    />
                  );
                }
                return (
                  <path
                    key={slice.level}
                    d={describeArc(120, 120, 102, 66, slice.start, slice.end)}
                    fill={slice.color}
                    onMouseEnter={() => setHovered(slice.level)}
                    onMouseLeave={() => setHovered(null)}
                    className="cursor-pointer transition-opacity duration-200"
                    style={{ opacity: isDimmed ? 0.45 : 1 }}
                  />
                );
              })
            )}
          </svg>

          <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
            <span className="tabular-nums text-[38px] leading-none font-bold text-[#132635]">
              {totalResponses}
            </span>
            <span className="mt-1.5 text-[15.5px] text-[#5A6B7C]">
              Responses
            </span>
          </div>
        </div>

        {/* Enlarged Legend */}
        <div className="w-full flex-1 space-y-5">
          {slices.map((slice) => {
            const pct =
              totalResponses > 0
                ? Math.round((slice.count / totalResponses) * 100)
                : 0;
            const isActive = hovered === slice.level;

            return (
              <div
                key={slice.level}
                onMouseEnter={() => setHovered(slice.level)}
                onMouseLeave={() => setHovered(null)}
                className={`flex items-center justify-between rounded-xl px-3 py-1.5 text-[16.5px] transition-colors ${
                  isActive ? "bg-[#F7F6F2]" : ""
                }`}
              >
                <div className="flex items-center gap-3">
                  <span
                    className="h-3 w-3 rounded-full"
                    style={{ backgroundColor: slice.color }}
                    aria-hidden="true"
                  />
                  <span className="font-medium text-[#132635]">
                    {slice.level}
                  </span>
                </div>
                <div className="tabular-nums flex items-baseline gap-4">
                  <span className="font-semibold text-[#132635]">
                    {slice.count}
                  </span>
                  <span className="w-12 text-right text-[15.5px] text-[#5A6B7C]">
                    {pct}%
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
