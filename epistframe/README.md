# EpistFrame · developer preview 0.1.0-preview.2.1

[MIT License](LICENSE). Exchange work reports between two programs and inspect discrepancies without treating a report as proof. No service, credentials, build step or external packages.

## Install and run

Extract the ZIP and open a terminal in the extracted version folder or the epistframe source folder. Keep that folder as the installation. Delete it to uninstall. Use either Python 3 or Node.js for daily use. Reference environment Linux with Python 3.12 and Node 24. Both runtimes are needed only for the cross-client test. Use an existing interpreter. No package manager is required.

    python3 frame.py read examples/policy.json examples/policy-check.json
    node frame.mjs read examples/refund.json examples/refund-check.json

On Windows use these file-based commands from PowerShell. If py is unavailable, use a working python command or set $Python to the absolute path of an existing python.exe.

    node .\frame.mjs read examples/dev.json examples/dev-check.json
    $Python = 'C:\path\to\python.exe'  # replace with the installed interpreter
    & $Python .\frame.py read examples/ops.json examples/ops-check.json
    & $Python .\exchange.py

The policy claim reports a denial with a memo. The second system has no decision and no reference. The original denial remains visible. The comparison is unknown. Both parties lack verified authority in this view.

## Connect two programs

On Unix run these commands from a writable scratch copy. Use fresh filenames. In your own integration pass stdout to stdin as bytes, check the exit status first and keep stderr separate. On Windows the same exchange runs with exchange.py, avoiding shell encoding conversions.

    python3 frame.py claim M1 CI8 build42 done log7 allowed "Build complete" > work.json
    node frame.mjs check work.json M2 open '~' denied "Review pending" > reply.json
    python3 frame.py read work.json reply.json reply.json

Expect one check, two disagreements and duplicates equal to 1. Try the other direction with stdin.

    node frame.mjs claim Q8 Desk job9 done '~' unknown "Filed" | python3 frame.py check - Q9 done scan8 unknown "Seen"

Use the same commands with either client. One message is one record. See SPEC.md for limits, replay scope, error codes and the exact field order. Keep source records separately. Do not put sensitive text on command lines. Use files or stdin for existing messages.

## Four fictional integrations

| Files in examples | Question | Expected comparison |
|---|---|---|
| dev | Did a build finish despite a queue report? | Work disagrees |
| ops | Do two packing reports match? | Work agrees, permission unknown |
| policy | Is a reported denial known to the second app? | Permission unknown |
| refund | Do two statements about a refund agree? | Permission disagrees, posting unknown |

Each stem has a .json and a -check.json file. Run python3 exchange.py for both client directions and rejection checks. No actual jobs, payments or decisions occur. Anyone can write either message. Agreement does not verify a fact, permission, identity or source.

Legacy EF0 programs and their original SPEC.md and cases.json are isolated in legacy/. Run node legacy/ef.mjs --test or python3 legacy/ef.py --test. EF1 rejects EF0. Automatic conversion would invent or discard information.
