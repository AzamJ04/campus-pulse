import { useEffect, useState } from "react";
import { Calendar, ChevronRight, Loader2, Menu } from "lucide-react";
import DashboardPage from "./components/DashboardPage.jsx";
import Sidebar from "./components/Sidebar.jsx";
import StudentInsightsPage from "./components/StudentInsightsPage.jsx";
import UploadModal from "./components/UploadModal.jsx";

function formatDisplayDate() {
  return new Date().toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

export default function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [uploadOpen, setUploadOpen] = useState(false);

  const [analysis, setAnalysis] = useState(null);
  const [activeSource, setActiveSource] = useState(null);
  const [initialLoading, setInitialLoading] = useState(true);

  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [uploadError, setUploadError] = useState("");
  const [exportError, setExportError] = useState("");

  useEffect(() => {
    let active = true;
    fetch("/api/initial-analysis")
      .then(async (res) => {
        if (!res.ok) return null;
        return res.json();
      })
      .then((payload) => {
        if (active && payload) {
          setAnalysis(payload);
          setActiveSource({ type: "initial" });
        }
      })
      .catch(() => {})
      .finally(() => {
        if (active) setInitialLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const handleUploadFile = async (file) => {
    setLoading(true);
    setUploadError("");
    setExportError("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("/api/analyze", {
        method: "POST",
        body: formData,
      });
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail || "Failed to analyze Excel file.");
      }
      setAnalysis(payload);
      setActiveSource({ type: "file", file });
      setUploadOpen(false);
    } catch (err) {
      setUploadError(err.message || "Could not analyze the uploaded file.");
    } finally {
      setLoading(false);
    }
  };

  const handleExport = async () => {
    if (!activeSource) return;
    setExporting(true);
    setExportError("");

    const formData = new FormData();
    if (activeSource.type === "file" && activeSource.file) {
      formData.append("file", activeSource.file);
    } else if (activeSource.type === "initial") {
      formData.append("sample_id", "initial");
    } else {
      setExporting(false);
      return;
    }

    try {
      const response = await fetch("/api/export", {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const errPayload = await response.json().catch(() => ({}));
        throw new Error(errPayload.detail || "Export failed.");
      }
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "flagged_students_report.xlsx";
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setExportError(err.message || "Could not export Excel report.");
    } finally {
      setExporting(false);
    }
  };

  const pageLabel =
    activePage === "dashboard" ? "Dashboard" : "Student Insights";

  return (
    <div className="flex min-h-screen bg-[#F7F6F2] text-[#132635]">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        {/* Top Breadcrumb / Date Bar */}
        <header className="border-b border-[#E6E5E0] bg-[#FAF9F6] px-6 py-4 lg:px-9">
          <div className="flex w-full flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={() => setMobileOpen(true)}
                aria-label="Open navigation"
                className="rounded-lg border border-[#DCE2E6] bg-white p-2 text-[#132635] lg:hidden"
              >
                <Menu className="h-5 w-5" strokeWidth={1.75} />
              </button>

              <nav
                aria-label="Breadcrumb"
                className="flex items-center gap-2 text-[15.5px]"
              >
                <span className="text-[#5A6B7C]">Counsellor workspace</span>
                <ChevronRight
                  className="h-4 w-4 text-[#8B9AA8]"
                  strokeWidth={1.75}
                />
                <span className="font-semibold text-[#132635]">
                  {pageLabel}
                </span>
              </nav>
            </div>

            <div className="flex items-center gap-2 text-[15px] text-[#4A5B6D]">
              <Calendar
                className="h-[18px] w-[18px] text-[#6B7C8D]"
                strokeWidth={1.75}
              />
              <span>{formatDisplayDate()}</span>
            </div>
          </div>
        </header>

        <main className="w-full flex-1 px-6 py-7 lg:px-9 lg:py-8">
          {exportError && (
            <div
              role="alert"
              className="mb-6 rounded-xl border border-[#DF6C5E]/35 bg-[#FDF1F0] px-5 py-3.5 text-[16px] text-[#9E2D26]"
            >
              {exportError}
            </div>
          )}

          {initialLoading ? (
            <div className="flex min-h-[360px] items-center justify-center">
              <div className="flex items-center gap-3 text-[16.5px] font-medium text-[#4A5B6D]">
                <Loader2 className="h-5 w-5 animate-spin text-[#1B7366]" strokeWidth={2} />
                <span>Loading wellbeing overview...</span>
              </div>
            </div>
          ) : activePage === "dashboard" ? (
            <DashboardPage
              analysis={analysis}
              onOpenUpload={() => {
                setUploadError("");
                setUploadOpen(true);
              }}
              onViewAllStudents={() => setActivePage("insights")}
            />
          ) : (
            <StudentInsightsPage
              analysis={analysis}
              onOpenUpload={() => {
                setUploadError("");
                setUploadOpen(true);
              }}
              onExport={handleExport}
              exporting={exporting}
            />
          )}
        </main>
      </div>

      <UploadModal
        open={uploadOpen}
        loading={loading}
        error={uploadError}
        onClose={() => setUploadOpen(false)}
        onUploadFile={handleUploadFile}
      />
    </div>
  );
}
