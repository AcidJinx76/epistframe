# EF1 · EpistFrame 0.1.0-preview.2.1

An application issues a claim about a work item. Other applications may send checks referring to that exact claim. All assertions are attributed only to their input position. The caller owns source identity and the meaning of completion. This profile performs no external verification.

## One message per file or stdin

One UTF-8 JSON array, no BOM. Maximum 16384 bytes including optional single LF or CRLF at end. No other raw CR or LF. JSON whitespace otherwise allowed. Exactly ten ordered entries. Strings only, except the two nullable positions. No implicit conversions.

| Index | Field | Meaning |
|---|---|---|
| 0 | version | Literal EF1 |
| 1 | id | Unique message ID within one review |
| 2 | thread | Correlation ID |
| 3 | item | Identifier for the work and its revision |
| 4 | kind | claim or check |
| 5 | replyTo | null for claim, original claim ID for check, different from own ID |
| 6 | work | done, open or unknown |
| 7 | reference | ID supplied by sender, or null if absent |
| 8 | permission | allowed, denied or unknown as reported by sender |
| 9 | text | Opaque text of 1–2048 UTF-8 bytes after JSON decoding |

IDs match [A-Za-z0-9_-]{1,64} in full, case sensitive. Text is Unicode scalar values excluding U+0000–001F and U+007F–009F. Preserve text without normalization. Never execute text or resolve references automatically. The reference applies to the message as a whole. It is neither proof nor a claim that any authority was authenticated. A missing reference does not erase a reported denial. Neither denied nor allowed means verified. A demonstrated denial lies outside EF1. Do not downgrade a verified finding into this profile if its assurance must survive.

Open means explicitly unfinished. Missing information is unknown. A check may itself be inconclusive. No check is an empty checks array. A check containing unknown is retained. No permission is inferred from completion.

## CLI and output

    claim ID THREAD ITEM WORK REF PERMISSION TEXT
    check CLAIMFILE ID WORK REF PERMISSION TEXT
    read CLAIMFILE [FILE ...]

Use ~ as a quoted argument for absent REF. Check copies the thread, item and original claim ID from a valid claim. Use a single dash instead of one file for stdin. Emit compact JSON with LF. Exit 0 on successful processing including disagreements. Exit 2 with empty stdout and one error code on stderr on rejection. Reject malformed records, limits, file errors, a non-claim first record or unsupported versions as E_INPUT.

Read accepts 1–64 input records, counting duplicates. Process in order. After validating each record, compare its ID to the records already seen. For an identical decoded array under that ID, increment duplicates and skip it. Reject different contents under that ID as E_ID_CONFLICT. For each new ID after the first, require a check matching the claim's thread, item and replyTo, else E_LINK. Reject the entire review on any error. No persistent state or replay detection across reviews. Never reuse a claim ID for a new revision. Preserve history outside the CLI.

Output is a JSON object containing claim (original array), checks (ordered list), duplicates (integer), verifiedWork and verifiedAuthority (always unknown), canAct and execute (always false). Each checks entry has message (array), work and permission (independent comparisons to the claim). Either unknown yields unknown, equal known labels yield agree, unequal known labels yield disagree. Multiple checks remain distinct. No voting, authentication or truth judgment. Output is an inspection view, not a new EF1 message.
