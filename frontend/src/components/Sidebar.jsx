import { HeartPulse, LayoutGrid, Users, X } from "lucide-react";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", icon: LayoutGrid },
  { id: "insights", label: "Student Insights", icon: Users },
];

function SidebarLandscape() {
  return (
    <svg
      viewBox="0 0 280 185"
      className="block w-full select-none"
      preserveAspectRatio="xMidYMax slice"
      aria-hidden="true"
    >
      {/* Night sky stars */}
      <circle cx="38" cy="34" r="1.2" fill="#9AC2BA" opacity="0.55" />
      <circle cx="102" cy="20" r="1" fill="#9AC2BA" opacity="0.45" />
      <circle cx="226" cy="30" r="1.3" fill="#9AC2BA" opacity="0.6" />
      <circle cx="246" cy="60" r="1" fill="#9AC2BA" opacity="0.4" />
      <circle cx="64" cy="70" r="0.9" fill="#9AC2BA" opacity="0.4" />

      {/* Soft moon glow & disc */}
      <circle cx="168" cy="74" r="28" fill="#CFE3D2" opacity="0.1" />
      <circle cx="168" cy="74" r="17" fill="#DCEBD9" opacity="0.92" />

      {/* Distant mountain ridge */}
      <path
        d="M0 124 Q48 92 102 114 T206 102 Q245 90 280 108 L280 185 L0 185 Z"
        fill="#1B3942"
      />

      {/* Midground hills */}
      <path
        d="M0 138 Q65 112 130 132 T280 126 L280 185 L0 185 Z"
        fill="#22484D"
      />

      {/* Pine silhouettes */}
      <g fill="#19363B" opacity="0.92">
        <path d="M22 150 l6 -18 l6 18 z" />
        <path d="M35 152 l5 -14 l5 14 z" />
        <path d="M198 148 l6 -18 l6 18 z" />
        <path d="M212 150 l7 -22 l7 22 z" />
        <path d="M228 151 l5 -15 l5 15 z" />
        <path d="M246 149 l6 -18 l6 18 z" />
      </g>

      {/* Foreground slope */}
      <path
        d="M0 158 Q82 142 170 160 T280 152 L280 185 L0 185 Z"
        fill="#2A5859"
      />
      <path
        d="M0 170 Q112 158 215 173 T280 167 L280 185 L0 185 Z"
        fill="#18343C"
      />
    </svg>
  );
}

export default function Sidebar({
  activePage,
  onNavigate,
  mobileOpen,
  onCloseMobile,
}) {
  const sidebarBody = (
    <div className="flex h-full flex-col justify-between bg-[#132934] text-white">
      <div>
        {/* Brand Header */}
        <div className="flex items-center justify-between px-6 pt-7 pb-8">
          <div className="flex items-center gap-3.5">
            <div className="flex h-11 w-11 items-center justify-center rounded-full border border-[#5FD3B3]/35 bg-[#1B3A45] text-[#5FD3B3]">
              <HeartPulse className="h-6 w-6" strokeWidth={2} />
            </div>
            <span className="text-[21px] font-semibold tracking-tight text-white">
              Campus Pulse
            </span>
          </div>

          {mobileOpen && (
            <button
              type="button"
              onClick={onCloseMobile}
              aria-label="Close navigation"
              className="rounded-lg p-2 text-[#A9BCC6] hover:bg-white/10 hover:text-white lg:hidden"
            >
              <X className="h-5 w-5" strokeWidth={1.75} />
            </button>
          )}
        </div>

        {/* Navigation: Strictly Dashboard and Student Insights */}
        <nav className="space-y-2 px-4" aria-label="Primary navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activePage === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  onNavigate(item.id);
                  onCloseMobile?.();
                }}
                className={`flex w-full items-center gap-3.5 rounded-xl px-5 py-3.5 text-left text-[17.5px] transition-colors ${
                  isActive
                    ? "bg-[#25675F] font-semibold text-white"
                    : "font-medium text-[#B7C9D2] hover:bg-white/6 hover:text-white"
                }`}
              >
                <Icon
                  className={`h-5 w-5 shrink-0 ${
                    isActive ? "text-white" : "text-[#92AAB6]"
                  }`}
                  strokeWidth={1.85}
                />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Decorative Night Landscape + Workspace Footer */}
      <div>
        <SidebarLandscape />
        <div className="flex items-center gap-3.5 border-t border-white/10 bg-[#11242E] px-5 py-4">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-[#D7ECE2] text-[14px] font-semibold text-[#132934]">
            CW
          </div>
          <div className="min-w-0">
            <div className="truncate text-[15px] font-semibold text-white">
              Counsellor
            </div>
            <div className="truncate text-[13px] text-[#94ABB6]">
              Private workspace
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <>
      <aside className="hidden w-[280px] shrink-0 lg:block">
        <div className="sticky top-0 h-screen">{sidebarBody}</div>
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div
            className="fixed inset-0 bg-[#132934]/45"
            onClick={onCloseMobile}
            aria-hidden="true"
          />
          <aside className="relative z-50 w-[280px] max-w-[85vw]">
            {sidebarBody}
          </aside>
        </div>
      )}
    </>
  );
}
