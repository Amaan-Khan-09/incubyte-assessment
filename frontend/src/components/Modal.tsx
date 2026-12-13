/** A window over the page, closed by its own buttons or the Escape key. */

import { useId, useLayoutEffect, useRef, type ReactNode } from "react";

interface ModalProps {
  title: string;
  onClose: () => void;
  children: ReactNode;
}

export function Modal({ title, onClose, children }: ModalProps) {
  const ref = useRef<HTMLDialogElement>(null);
  const titleId = useId();

  useLayoutEffect(() => {
    const dialog = ref.current!;
    // showModal keeps focus inside and dims the page; without it, just show.
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
    dialog.querySelector("button")?.focus();
    // Closing while still on the page hands focus back to where it was.
    return () => dialog.close?.();
  }, []);

  return (
    <dialog
      ref={ref}
      aria-labelledby={titleId}
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      onKeyDown={(event) => {
        if (event.key !== "Escape") return;
        event.preventDefault();
        onClose();
      }}
      className="m-auto w-[min(92vw,28rem)] rounded-[1.75rem] border border-accent/40 bg-panel p-6 text-paper shadow-2xl backdrop:bg-black/70 backdrop:backdrop-blur-sm sm:p-7"
    >
      <h3 id={titleId} className="font-display text-2xl tracking-tight">
        {title}
      </h3>
      {children}
    </dialog>
  );
}
