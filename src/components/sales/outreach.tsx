"use client";

// Outreach Log: daily counter + parsed sent-log sections (dispatches, quotation, ops).

import { useState } from "react";
import { ChevronDown } from "lucide-react";
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion";
import { Banner } from "./argon";
import type { OutreachData } from "@/lib/sales-types";

export function OutreachSection({ log }: { log: OutreachData | null }) {
  const [open, setOpen] = useState<string[]>(["reply"]);

  if (!log) {
    return <p className="text-sm text-[var(--argon-muted)]">Loading outreach log…</p>;
  }

  const today = log.outboundToday;

  return (
    <div className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="argon-card p-5">
          <p className="argon-card-title">Outbound today (2026-11-30)</p>
          <p className="mt-2 text-2xl font-bold text-[var(--argon-default)]">
            {today.count}
            <span className="ml-1 text-sm font-normal text-[var(--argon-muted)]">
              / cap {log.dailyCap}
            </span>
          </p>
          <ul className="mt-2 list-inside list-disc text-xs text-[var(--argon-muted)]">
            {today.items.map((i, idx) => (
              <li key={idx}>{i}</li>
            ))}
          </ul>
        </div>
        <div className="argon-card p-5">
          <p className="argon-card-title">Total dispatched 2026-11-29</p>
          <p className="mt-2 text-2xl font-bold text-[var(--argon-default)]">16</p>
          <p className="mt-1 text-xs text-[var(--argon-muted)]">
            15 first-touch + 1 quotation reply · dispatch-1 bounced (DMARC), fixed and
            re-sent same day
          </p>
        </div>
        <div className="argon-card p-5">
          <p className="argon-card-title">Human replies</p>
          <p className="mt-2 text-2xl font-bold text-[var(--argon-default)]">1</p>
          <p className="mt-1 text-xs text-[var(--argon-muted)]">
            Muhammad Ehsan, CEO MFD Solution Services → quotation sent same hour
          </p>
        </div>
      </div>

      <Banner tone="info">
        Every SENT row below is an actual SMTP-accepted send with Message-ID recorded.
        Draft-only items (WhatsApp handoff, day-end first-touch drafts) are explicitly
        marked as prepared, not sent.
      </Banner>

      <div className="argon-card p-5">
        <Accordion
          type="multiple"
          value={open}
          onValueChange={(v) => setOpen(v)}
          className="w-full"
        >
          {log.logs.flatMap((file, fi) =>
            file.sections.map((sec, si) => {
              const key = `${fi}-${si}`;
              const tableRows = sec.rows.filter((r) => !r.every((c) => /^[-: ]*$/.test(c)));
              const [header, ...body] = tableRows;
              return (
                <AccordionItem key={key} value={key}>
                  <AccordionTrigger className="text-left text-sm font-semibold text-[var(--argon-default)] hover:no-underline">
                    {sec.title}
                    <span className="ml-2 text-[11px] font-normal text-[var(--argon-muted)]">
                      ({file.file})
                    </span>
                  </AccordionTrigger>
                  <AccordionContent>
                    {sec.paragraphs.length > 0 && (
                      <div className="space-y-1.5 pb-3">
                        {sec.paragraphs.slice(0, 8).map((p, i) => (
                          <p
                            key={i}
                            className="text-xs leading-relaxed text-[var(--argon-muted)]"
                          >
                            {p}
                          </p>
                        ))}
                        {sec.paragraphs.length > 8 && (
                          <p className="text-[11px] italic text-[var(--argon-muted)]">
                            … {sec.paragraphs.length - 8} more lines in
                            outreach-drafts/{file.file}
                          </p>
                        )}
                      </div>
                    )}
                    {body && body.length > 0 && (
                      <div className="overflow-x-auto">
                        <table className="argon-table w-full min-w-[560px]">
                          <thead>
                            <tr>
                              {header.map((h, i) => (
                                <th key={i} className="text-left">
                                  {h}
                                </th>
                              ))}
                            </tr>
                          </thead>
                          <tbody>
                            {body.map((row, ri) => (
                              <tr key={ri}>
                                {row.map((cell, ci) => (
                                  <td key={ci} className="break-words font-mono text-[11px]">
                                    {cell}
                                  </td>
                                ))}
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </AccordionContent>
                </AccordionItem>
              );
            })
          )}
        </Accordion>
      </div>
    </div>
  );
}
