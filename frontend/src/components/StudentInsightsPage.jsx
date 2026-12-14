import { useMemo, useState } from "react";
import { Download, Loader2, Search, Upload } from "lucide-react";
import { StressBadge } from "./StressBadge.jsx";

export default function StudentInsightsPage({
  analysis,
  onOpenUpload,
  onExport,
  exporting,
}) {
  const [searchQuery, setSearchQuery] = useState("");
  const [stressFilter, setStressFilter] = useState("All");
  const [concernFilter, setConcernFilter] = useState("All");
  const [statusFilter, setStatusFilter] = useState("All");

  const students =
    analysis?.all_students ??
    (analysis?.flagged_students || []).map((s) => ({ ...s, flagged: true }));

  const filteredStudents = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    return students.filter((student) => {
      if (stressFilter !== "All" && student.stress_level !== stressFilter) {
        return false;
      }
      if (
        concernFilter !== "All" &&
        !student.concern_category
          .toLowerCase()
          .includes(concernFilter.toLowerCase())
      ) {
        return false;
      }
      if (statusFilter === "Flagged" && !student.flagged) {
        return false;
      }
      if (statusFilter === "Counselling" && student.support_requested !== "Yes") {
        return false;
      }
      if (statusFilter === "NotFlagged" && student.flagged) {
        return false;
      }
      if (!query) return true;
      return student.student_id.toLowerCase().includes(query);
    });
  }, [students, searchQuery, stressFilter, concernFilter, statusFilter]);

  const clearFilters = () => {
    setSearchQuery("");
    setStressFilter("All");
    setConcernFilter("All");
    setStatusFilter("All");
  };

  return (
    <div className="space-y-7">
      {/* Header */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-[34px] leading-tight font-bold tracking-tight text-[#132635] xl:text-[38px]">
            Student Insights
          </h1>
          <p className="mt-1.5 text-[16.5px] text-[#5A6B7C]">
            Review individual check-ins and outreach priorities.
          </p>
        </div>

        <button
          type="button"
          onClick={onExport}
          disabled={!analysis || exporting || analysis.summary.flagged_students === 0}
          className="inline-flex items-center justify-center gap-2.5 rounded-xl bg-[#1B7366] px-6 py-3 text-[16px] font-semibold text-white shadow-xs transition-colors hover:bg-[#155C52] disabled:cursor-not-allowed disabled:opacity-50"
        >
          {exporting ? (
            <Loader2 className="h-5 w-5 animate-spin" strokeWidth={2} />
          ) : (
            <Download className="h-5 w-5" strokeWidth={2} />
          )}
          <span>{exporting ? "Exporting..." : "Export Excel Report"}</span>
        </button>
      </div>

      {/* Empty State */}
      {!analysis ? (
        <section className="flex flex-col items-center justify-center rounded-2xl border border-[#E6E5E0] bg-white px-8 py-16 text-center shadow-[0_1px_2px_rgba(19,38,53,0.03)]">
          <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-[#E6F4F0] text-[#1B7366]">
            <Upload className="h-8 w-8" strokeWidth={1.75} />
          </div>
          <h2 className="mt-5 text-[24px] font-semibold text-[#132635]">
            No student check-ins loaded
          </h2>
          <p className="mt-2.5 max-w-lg text-[16.5px] text-[#5A6B7C]">
            Upload a Microsoft Forms Excel export to search, filter, and export
            flagged student insights.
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
        <section className="overflow-hidden rounded-2xl border border-[#E6E5E0] bg-white shadow-[0_1px_2px_rgba(19,38,53,0.03)]">
          {/* Search & Filters Bar */}
          <div className="flex flex-col gap-4 border-b border-[#EFEFEA] px-7 py-5 xl:flex-row xl:items-center xl:justify-between">
            <div className="flex flex-1 flex-wrap items-center gap-3.5">
              <div className="relative min-w-[240px] flex-1 sm:max-w-[340px]">
                <Search
                  className="pointer-events-none absolute top-1/2 left-4 h-[18px] w-[18px] -translate-y-1/2 text-[#6B7C8D]"
                  strokeWidth={1.8}
                />
                <input
                  type="search"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search student ID"
                  aria-label="Search student ID"
                  className="w-full rounded-xl border border-[#DCE2E6] bg-white py-2.5 pr-4 pl-11 text-[16px] text-[#132635] placeholder:text-[#6B7C8D] focus:border-[#1B7366] focus:outline-none"
                />
              </div>

              <select
                aria-label="Filter by stress level"
                value={stressFilter}
                onChange={(e) => setStressFilter(e.target.value)}
                className="rounded-xl border border-[#DCE2E6] bg-white px-4 py-2.5 text-[16px] text-[#132635] focus:border-[#1B7366] focus:outline-none"
              >
                <option value="All">All stress levels</option>
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>

              <select
                aria-label="Filter by concern category"
                value={concernFilter}
                onChange={(e) => setConcernFilter(e.target.value)}
                className="rounded-xl border border-[#DCE2E6] bg-white px-4 py-2.5 text-[16px] text-[#132635] focus:border-[#1B7366] focus:outline-none"
              >
                <option value="All">All concerns</option>
                <option value="Academic">Academic</option>
                <option value="Emotional">Emotional</option>
                <option value="Personal/Social">Personal/Social</option>
                <option value="None">None</option>
              </select>

              <select
                aria-label="Filter by counselling request or flagging status"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="rounded-xl border border-[#DCE2E6] bg-white px-4 py-2.5 text-[16px] text-[#132635] focus:border-[#1B7366] focus:outline-none"
              >
                <option value="All">All statuses</option>
                <option value="Flagged">Flagged</option>
                <option value="Counselling">Counselling requested</option>
                <option value="NotFlagged">Not flagged</option>
              </select>
            </div>

            <div className="flex items-center justify-between gap-5 xl:justify-end">
              <button
                type="button"
                onClick={clearFilters}
                className="text-[16px] font-semibold text-[#1B7366] transition-colors hover:text-[#14554C]"
              >
                Clear Filters
              </button>
              <span className="tabular-nums text-[15.5px] font-medium text-[#5A6B7C]">
                {filteredStudents.length} results
              </span>
            </div>
          </div>

          {/* Full Student Table */}
          {filteredStudents.length === 0 ? (
            <div className="px-7 py-16 text-center">
              <p className="text-[17px] font-medium text-[#132635]">
                No students match the selected filters
              </p>
              <button
                type="button"
                onClick={clearFilters}
                className="mt-3 text-[16px] font-semibold text-[#1B7366] hover:underline"
              >
                Clear Filters
              </button>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-left">
                <thead>
                  <tr className="border-b border-[#EFEFEA] bg-[#FAF9F6] text-[15px] font-semibold text-[#5A6B7C]">
                    <th className="w-[16%] px-7 py-4">Student ID</th>
                    <th className="w-[15%] px-5 py-4">Stress Level</th>
                    <th className="w-[21%] px-5 py-4">Main Concerns</th>
                    <th className="w-[18%] px-5 py-4">Counselling Request</th>
                    <th className="w-[30%] px-7 py-4">Flag Reason</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#EFEFEA] text-[16px]">
                  {filteredStudents.map((student, index) => (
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
                        {student.reason_flagged || "—"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
