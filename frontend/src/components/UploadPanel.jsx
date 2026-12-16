import { useRef, useState } from "react";
import { friendlyMessage } from "../api/errors";
import { formatFileSize } from "../utils/format";
import { checkPdf } from "../utils/validation";
import { Alert, Button, Card, Spinner } from "./ui";

export default function UploadPanel({ onUpload }) {
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);

  function choose(selected) {
    setFile(selected || null);
    setError(selected ? checkPdf(selected) : "");
  }

  async function handleUpload() {
    const problem = checkPdf(file);
    if (problem) return setError(problem);
    setUploading(true);
    setError("");
    try {
      await onUpload(file);
      setFile(null);
      if (inputRef.current) inputRef.current.value = "";
    } catch (err) {
      setError(friendlyMessage(err));
    } finally {
      setUploading(false);
    }
  }

  return (
    <Card className="p-5">
      <h2 className="mb-3 font-semibold text-slate-900">Upload a lecture</h2>
      <label
        htmlFor="pdf-input"
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => { e.preventDefault(); setDragging(false); choose(e.dataTransfer.files[0]); }}
        className={`flex cursor-pointer flex-col items-center rounded-xl border-2 border-dashed px-4 py-8 text-center transition
          ${dragging ? "border-indigo-500 bg-indigo-50" : "border-slate-300 hover:border-indigo-400 hover:bg-slate-50"}`}
      >
        <span className="text-3xl" aria-hidden="true">📄</span>
        <span className="mt-2 text-sm font-medium text-slate-700">
          {file ? file.name : "Drop a PDF here or click to browse"}
        </span>
        <span className="mt-1 text-xs text-slate-500">
          {file ? formatFileSize(file.size) : "PDF with selectable text, up to 10 MB"}
        </span>
        <input id="pdf-input" ref={inputRef} type="file" accept="application/pdf,.pdf" className="sr-only"
          aria-label="Lecture PDF" onChange={(e) => choose(e.target.files[0])} disabled={uploading} />
      </label>

      <div className="mt-3"><Alert>{error}</Alert></div>

      <Button className="mt-3 w-full" onClick={handleUpload} disabled={!file || Boolean(error)} loading={uploading}>
        {uploading ? "Uploading and reading PDF..." : "Upload PDF"}
      </Button>
      {uploading && (
        <p className="mt-2 flex justify-center text-indigo-600"><Spinner small label="Extracting text, this can take a few seconds" /></p>
      )}
    </Card>
  );
}
