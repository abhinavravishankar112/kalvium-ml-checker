"use client";

import { useState } from "react";

interface Props {
  message: string;
}

export function MentorMessage({ message }: Props) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch (err) {
      console.error("Copy failed", err);
    }
  };

  return (
    <div className="container-card space-y-3">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold">Mentor message</h3>
        <button
          onClick={handleCopy}
          className="px-3 py-1 rounded-md border border-slate-200 hover:border-accent text-sm"
        >
          {copied ? "Copied!" : "Copy"}
        </button>
      </div>
      <p className="text-slate-700 whitespace-pre-line">{message}</p>
    </div>
  );
}
