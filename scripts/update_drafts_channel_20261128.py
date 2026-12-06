#!/usr/bin/env python3
"""Update all 9 outreach drafts with the owner-approved sender channel.

Owner approval 2026-11-28 (IM): outbound sender channel = EMAIL DOMAIN,
sender identity sales@playbeat.digital.

Idempotent. Keeps every draft honestly NOT SENT (no dispatch transport yet).
"""
import glob, os

D = "/home/z/my-project/download/outreach-drafts"

SIG_OLD = "[Owner name], PlayBeat Digital · playbeat.digital"
SIG_NEW = "[Owner name], PlayBeat Digital · sales@playbeat.digital · playbeat.digital"

STATUS_TABLE_OLD = (
    "| Status | **DRAFT — NOT SENT.** Approved outbound sender channel is still "
    "BLOCKED (owner input). Sender name/email must be supplied by the owner before "
    "this can be sent. |"
)
STATUS_TABLE_NEW = (
    "| Status | **READY TO SEND — still NOT SENT.** Channel APPROVED by the owner "
    "2026-11-28: email domain, sender `sales@playbeat.digital` (applied to the "
    "storefront footer + privacy contact). Dispatch pending: SpaceMail SMTP access "
    "for sales@playbeat.digital (owner to connect) or owner manual send. |"
)

STATUS_LINE_OLD = (
    "**Status: NOT SENT — the approved outbound sender channel is still an "
    "owner-input BLOCKED item (Mission & Overview sheet).**"
)
STATUS_LINE_NEW = (
    "**Status: READY TO SEND — still NOT SENT. Channel APPROVED by the owner "
    "2026-11-28: email domain, sender `sales@playbeat.digital` (applied to the "
    "storefront footer + privacy contact). Dispatch pending: SpaceMail SMTP access "
    "for sales@playbeat.digital, or owner manual send.**"
)

NOTE_A = ("Nothing has been sent — sending requires the owner-approved channel "
          "(Mission & Overview sheet, BLOCKED item 2). ")
NOTE_B = "Nothing has been sent — sending requires the owner-approved channel. "
NOTE_NEW = ("Nothing has been sent — channel APPROVED by the owner 2026-11-28: "
            "email domain, sender sales@playbeat.digital; dispatch pending SpaceMail "
            "SMTP access for sales@playbeat.digital or owner manual send. ")

changed_files = 0
for path in sorted(glob.glob(os.path.join(D, "*.md"))):
    name = os.path.basename(path)
    if name == "README.md":
        continue
    src = open(path, encoding="utf-8").read()
    out, n = src, 0
    if SIG_OLD in out:
        out = out.replace(SIG_OLD, SIG_NEW); n += 1
    if STATUS_TABLE_OLD in out:
        out = out.replace(STATUS_TABLE_OLD, STATUS_TABLE_NEW); n += 1
    if STATUS_LINE_OLD in out:
        out = out.replace(STATUS_LINE_OLD, STATUS_LINE_NEW); n += 1
    if NOTE_A in out:
        out = out.replace(NOTE_A, NOTE_NEW); n += 1
    elif NOTE_B in out:
        out = out.replace(NOTE_B, NOTE_NEW); n += 1
    if n and out != src:
        open(path, "w", encoding="utf-8").write(out)
        changed_files += 1
        print(f"{name}: {n} edit(s)")
    else:
        already = "sales@playbeat.digital" in src
        print(f"{name}: {'already updated' if already else 'NO MATCH — CHECK MANUALLY'}")

print(f"\n{changed_files} draft file(s) updated")
