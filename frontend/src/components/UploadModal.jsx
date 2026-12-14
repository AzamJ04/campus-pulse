import { useEffect, useRef, useState } from "react";
import { AlertCircle, Loader2, Upload, X } from "lucide-react";

export default function UploadModal({
  open,
  loading,
  error,
  onClose,
  onUploadFile,
}) {
  const inputRef = useRef(null);
  const [dragActive, setDragActive] = useState(false);

  useEffect(() => {
    if (!open) return;
    const handleKey = (e) => {
      if (e.key === "Escape" && !loading) {
        onClose();
      }
    };
    window.addEventListener("keydown", handleKey);
    return () => window.removeEventListener("keydown", handleKey);
  }, [open, loading, onClose]);

  if (!open) return null;

  const handleFiles = (files) => {
    const file = files?.[0];
    if (file) {
      onUploadFile(file);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#132934]/45 px-4"
      role="dialog"
      aria-modal="true"
      aria-labelledby="upload-modal-title"
    >
      <div className="w-full max-w-xl rounded-2xl border border-[#132635]/10 bg-white p-7 shadow-xl">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2
              id="upload-modal-title"
              className="text-[24px] font-semibold tracking-tight text-[#132635]"
            >
              Upload responses
            </h2>
            <p className="mt-1 text-[16px] text-[#5A6B7C]">
              Select a Microsoft Forms Excel (.xlsx) export to analyze.
            </p>
          </div>
          <button
            type="button"
            disabled={loading}
            onClick={onClose}
            aria-label="Close upload dialog"
            className="rounded-lg p-2 text-[#5A6B7C] transition-colors hover:bg-[#F3F4F6] hover:text-[#132635] disabled:opacity-50"
          >
            <X className="h-5 w-5" strokeWidth={1.8} />
          </button>
        </div>

        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragActive(true);
          }}
          onDragLeave={() => setDragActive(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragActive(false);
            handleFiles(e.dataTransfer?.files);
          }}
          onClick={() => !loading && inputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if ((e.key === "Enter" || e.key === " ") && !loading) {
              e.preventDefault();
              inputRef.current?.click();
            }
          }}
          className={`mt-6 flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-11 text-center transition-colors ${
            dragActive
              ? "border-[#1B7366] bg-[#EEF8F5]"
              : "border-[#D5DCE0] bg-[#FAF9F6] hover:border-[#1B7366]/70"
          }`}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".xlsx"
            className="hidden"
            onChange={(e) => {
              handleFiles(e.target.files);
              e.target.value = "";
            }}
          />

          <div className="flex h-14 w-14 items-center justify-center rounded-xl bg-[#E6F4F0] text-[#1B7366]">
            {loading ? (
              <Loader2 className="h-7 w-7 animate-spin" strokeWidth={1.8} />
            ) : (
              <Upload className="h-7 w-7" strokeWidth={1.8} />
            )}
          </div>

          <p className="mt-4 text-[17px] font-medium text-[#132635]">
            {loading
              ? "Processing responses..."
              : "Drag and drop your .xlsx file here, or click to browse"}
          </p>
          <p className="mt-1 text-[15px] text-[#5A6B7C]">
            Microsoft Forms Excel exports (.xlsx)
          </p>
        </div>

        {error && (
          <div
            role="alert"
            className="mt-4 flex items-start gap-2.5 rounded-xl border border-[#DF6C5E]/35 bg-[#FDF1F0] px-4 py-3.5 text-[15.5px] text-[#9E2D26]"
          >
            <AlertCircle className="mt-0.5 h-5 w-5 shrink-0" strokeWidth={1.8} />
            <span>{error}</span>
          </div>
        )}

        <div className="mt-6 flex justify-end">
          <button
            type="button"
            disabled={loading}
            onClick={onClose}
            className="rounded-xl border border-[#D5DCE0] bg-white px-5 py-2.5 text-[15.5px] font-medium text-[#3A4B5C] hover:bg-[#F7F6F2] disabled:opacity-50"
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}
