"use client";
import { useId, useState } from "react";
import { Camera, Mic, ImagePlus } from "lucide-react";
import { Button } from "@/components/ui/controls";
import { Progress } from "@/components/ui/feedback";
export type Attachment = {
  id: string;
  kind: "photo" | "voice";
  file: File;
  state: "preparing" | "ready" | "failed";
};
export async function prepare(file: File) {
  const image = await createImageBitmap(file);
  try {
    const canvas = document.createElement("canvas");
    const ratio = Math.min(1, 1600 / Math.max(image.width, image.height));
    canvas.width = Math.max(1, Math.round(image.width * ratio));
    canvas.height = Math.max(1, Math.round(image.height * ratio));
    const context = canvas.getContext("2d");
    if (!context) throw Error();
    context.drawImage(image, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise<Blob | null>((resolve) =>
      canvas.toBlob(resolve, "image/webp", 0.82),
    );
    if (!blob) throw Error();
    return blob.size < file.size ? new File([blob], "prepared.webp", { type: blob.type }) : file;
  } finally {
    image.close();
  }
}
export function EvidencePicker({
  items,
  setItems,
}: {
  items: Attachment[];
  setItems: React.Dispatch<React.SetStateAction<Attachment[]>>;
}) {
  const [error, setError] = useState("");
  const id = useId();
  async function processItem(item: Attachment) {
    const update = (changes: Partial<Attachment>) =>
      setItems((prev) => prev.map((x) => (x.id === item.id ? { ...x, ...changes } : x)));
    update({ state: "preparing" });
    try {
      const file = item.kind === "photo" ? await prepare(item.file) : item.file;
      update({ file, state: "ready" });
    } catch {
      update({ state: "failed" });
    }
  }
  function add(files: FileList | null, voice: boolean) {
    setError("");
    for (const file of Array.from(files ?? [])) {
      if (
        !file.size ||
        !(voice
          ? file.type.startsWith("audio/")
          : ["image/jpeg", "image/png", "image/webp"].includes(file.type))
      ) {
        setError("Choose a non-empty JPEG, PNG, WebP or voice recording.");
        continue;
      }
      const item: Attachment = {
        id: crypto.randomUUID(),
        file,
        kind: voice ? "voice" : "photo",
        state: "preparing",
      };
      setItems((prev) => [...prev, item]);
      void processItem(item);
    }
  }
  return (
    <fieldset className="rw-stack">
      <legend>Evidence · optional</legend>
      <div className="rw-actions">
        {(
          [
            ["Add photos", ImagePlus],
            ["Camera", Camera],
            ["Voice recording", Mic],
          ] as const
        ).map(([label, Icon], i) => (
          <label className="rw-upload grow" key={label}>
            <Icon size={20} aria-hidden />
            {label}
            <input
              type="file"
              className="sr-only"
              aria-describedby={id}
              multiple={i === 0}
              accept={i === 2 ? "audio/*" : "image/jpeg,image/png,image/webp"}
              capture={i === 1 ? "environment" : undefined}
              onChange={(e) => {
                add(e.target.files, i === 2);
                e.target.value = "";
              }}
            />
          </label>
        ))}
      </div>
      <small id={id}>
        Use test media only. Avoid faces and number plates. No automatic redaction. Files stay in
        this tab and must be reattached after closing a draft.
      </small>
      {error && <p role="alert">{error}</p>}
      {items.map((a, i) => (
        <div className="rw-between" key={a.id}>
          {a.state === "preparing" ? (
            <Progress label="Preparing file" />
          ) : a.state === "failed" ? (
            <>
              <p role="alert">File preparation failed.</p>
              <Button onClick={() => processItem(a)}>Retry preparation</Button>
            </>
          ) : a.kind === "photo" ? (
            <div
              role="img"
              aria-label={"Photo " + (i + 1)}
              className="rw-preview"
              ref={(el) => {
                if (!el) return;
                const url = URL.createObjectURL(a.file);
                el.style.backgroundImage = "url(" + url + ")";
                return () => URL.revokeObjectURL(url);
              }}
            />
          ) : (
            <audio
              controls
              aria-label="Voice preview"
              ref={(el) => {
                if (!el) return;
                const url = URL.createObjectURL(a.file);
                el.src = url;
                return () => URL.revokeObjectURL(url);
              }}
            />
          )}
          <small>
            {a.kind} · {Math.ceil(a.file.size / 1024)} KB
          </small>
          <Button
            variant="outline"
            onClick={() => setItems((prev) => prev.filter((x) => x.id !== a.id))}
          >
            {a.state === "preparing" ? "Cancel" : "Remove"} {a.kind} {i + 1}
          </Button>
        </div>
      ))}
    </fieldset>
  );
}
