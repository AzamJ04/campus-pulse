import {
  Activity,
  ChevronRight,
  Flag,
  MessageCircleHeart,
  Upload,
  Users,
} from "lucide-react";
import MainConcernsCard from "./MainConcernsCard.jsx";
import { StressBadge } from "./StressBadge.jsx";
import StressDoughnutCard from "./StressDoughnutCard.jsx";

function SummaryCard({
  icon: Icon,
  iconBg,
  iconColor,
  label,
  value,
  sublabel,
  valueColor,
}) {
  return (
    <div className="rounded-2xl border border-[#E6E5E0] bg-white p-6 shadow-[0_1px_2px_rgba(19,38,53,0.03)] xl:p-7">
      <div className="flex items-center gap-3.5">
        <div
          className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl"
          style={{ backgroundColor: iconBg, color: iconColor }}
        >
          <Icon className="h-6 w-6" strokeWidth={1.85} />
        </div>
        <span className="text-[16px] font-medium text-[#3C4E60]">{label}</span>
      </div>

      <div className="mt-5 flex items-baseline gap-3">
        <span
          className="tabular-nums text-[38px] leading-none font-bold xl:text-[42px]"
          style={{ color: valueColor || "#132635" }}
        >
          {value}
        </span>
        <span className="text-[15px] text-[#5A6B7C]">{sublabel}</span>
      </div>
    </div>
  );
}

export default function DashboardPage({
  analysis,
  onOpenUpload,
  onViewAllStudents,
}) {
  const summary = analysis?.summary;
  const total = summary?.total_responses || 0;
  const pctOf = (count) => (total > 0 ? Math.round((count / total) * 100) : 0);

  return (
    <div className="space-y-7">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-[34px] leading-tight font-bold tracking-tight text-[#132635] xl:text-[38px]">
            Wellbeing overview
          </h1>
          <p className="mt-1.5 text-[16.5px] text-[#5A6B7C]">
            A snapshot of student wellbeing from weekly check-ins.
          </p>
        </div>

        <button
          type="button"
          onClick={onOpenUpload}
          className="inline-flex items-center justify-center gap-2.5 rounded-xl bg-[#1B7366] px-6 py-3 text-[16px] font-semibold text-white shadow-xs transition-colors hover:bg-[#155C52]"
        >
          <Upload className="h-5 w-5" strokeWidth={2} />
          <span>Upload Responses</span>
        </button>
      </div>

      {/* Empty State before Excel upload */}
      {!analysis ? (
        <section className="flex flex-col items-center justify-center rounded-2xl border border-[#E6E5E0] bg-white px-8 py-16 text-center shadow-[0_1px_2px_rgba(19,38,53,0.03)]">
          <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-[#E6F4F0] text-[#1B7366]">
            <Upload className="h-8 w-8" strokeWidth={1.75} />
          </div>
          <h2 className="mt-5 text-[24px] font-semibold text-[#132635]">
            No check-in responses uploaded yet
          </h2>
          <p className="mt-2.5 max-w-lg text-[16.5px] text-[#5A6B7C]">
            Upload a Microsoft Forms Excel file to view stress distribution,
            main concerns, and students needing attention.
          </p>
          <button
            type="button"
            onClick={onOpenUpload}
            className="mt-7 inline-flex items-center gap-2.5 rounded-xl bg-[#1B7366] px-6 py-3 text-[16px] font-semibold text-white transition-colors hover:bg-[#155C52]"
          >
            <Upload className="h-5 w-5" strokeWidth={2} />
            <span>Upload Responses</span>
          </button>
        </section>
      ) : (
        <>
          {/* 4 Summary Cards */}
          <section
            aria-label="Summary metrics"
            className="grid gap-6 sm:grid-cols-2 xl:grid-cols-4"
          >
            <SummaryCard
              icon={Users}
              iconBg="#E6F4F0"
              iconColor="#1B7366"
              label="Total Responses"
              value={summary.total_responses}
              sublabel="This check-in"
            />
            <SummaryCard
              icon={Flag}
              iconBg="#FDF4DF"
              iconColor="#C48918"
              label="Needs Attention"
              value={summary.flagged_students}
              valueColor="#1B7366"
              sublabel={`${pctOf(summary.flagged_students)}% of total`}
            />
            <SummaryCard
              icon={Activity}
              iconBg="#FCEAEA"
              iconColor="#C94B43"
              label="High Stress"
              value={summary.high_stress_students}
              sublabel={`${pctOf(summary.high_stress_students)}% of total`}
            />
            <SummaryCard
              icon={MessageCircleHeart}
              iconBg="#EDF1F8"
              iconColor="#4C6B94"
              label="Counselling Requests"
              value={summary.counselling_requests}
              sublabel={`${pctOf(summary.counselling_requests)}% of total`}
            />
          </section>

          {/* Stress Distribution & Main Concerns */}
          <section className="grid gap-6 lg:grid-cols-2">
            <StressDoughnutCard
              stressDistribution={analysis.stress_distribution}
              totalResponses={summary.total_responses}
            />
            <MainConcernsCard concernBreakdown={analysis.concern_breakdown} />
          </section>

          {/* Students Needing Attention */}
          <section className="overflow-hidden rounded-2xl border border-[#E6E5E0] bg-white shadow-[0_1px_2px_rgba(19,38,53,0.03)]">
            <div className="flex items-center justify-between border-b border-[#EFEFEA] px-7 py-5">
              <div className="flex items-center gap-3.5">
                <h2 className="text-[22px] font-semibold tracking-tight text-[#132635] sm:text-[24px]">
                  Students Needing Attention
                </h2>
                <span className="tabular-nums rounded-full bg-[#E6F4F0] px-3 py-0.5 text-[15px] font-semibold text-[#1B7366]">
                  {summary.flagged_students}
                </span>
              </div>

              <button
                type="button"
                onClick={onViewAllStudents}
                className="inline-flex items-center gap-1.5 text-[16px] font-semibold text-[#1B7366] transition-colors hover:text-[#14554C]"
              >
                <span>View All</span>
                <ChevronRight className="h-5 w-5" strokeWidth={2} />
              </button>
            </div>

            {analysis.flagged_students.length === 0 ? (
              <div className="px-7 py-12 text-center text-[16px] text-[#5A6B7C]">
                No students met the flagging criteria in this check-in.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full border-collapse text-left">
                  <thead>
                    <tr className="border-b border-[#EFEFEA] bg-[#FAF9F6] text-[15px] font-semibold text-[#5A6B7C]">
                      <th className="px-7 py-4">Student ID</th>
                      <th className="px-5 py-4">Stress Level</th>
                      <th className="px-5 py-4">Main Concerns</th>
                      <th className="px-5 py-4">Counselling Request</th>
                      <th className="px-7 py-4">Flag Reason</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#EFEFEA] text-[16px]">
                    {analysis.flagged_students.slice(0, 6).map((student, index) => (
                      <tr
                        key={`${student.student_id}-${index}`}
                        className="transition-colors hover:bg-[#FAF9F6]"
                      >
                        <td className="font-mono-tabular whitespace-nowrap px-7 py-[18px] font-semibold text-[#132635]">
                          {student.student_id}
                        </td>
                        <td className="whitespace-nowrap px-5 py-[18px]">
                          <StressBadge level={student.stress_level} />
                        </td>
                        <td className="px-5 py-[18px] text-[#2B3E50]">
                          {student.concern_category}
                        </td>
                        <td className="whitespace-nowrap px-5 py-[18px] font-medium text-[#2B3E50]">
                          {student.support_requested}
                        </td>
                        <td className="px-7 py-[18px] text-[#3C4E60]">
                          {student.reason_flagged}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
