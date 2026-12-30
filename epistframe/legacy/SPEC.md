# EF0 · standalone preview language 0.1.0-preview.1

Each message is one ASCII record. Concatenate EF0, role, item and state using exactly one ASCII space between adjacent parts. No quotes or outer whitespace. A receiver accepts no terminator, LF or CRLF exactly once. A sender emits LF. Limit 128 bytes inclusive. Reject invalid bytes and unknown versions.

* role is claim (reported work) or check (a separately supplied observation).
* item matches [A-Za-z0-9_-]{1,48} in full, case sensitive. Agree on what completion means before exchanging messages.
* state is done (complete), open (observed incomplete) or unknown (insufficient information). Absence of an observation does not establish incomplete work.

Command --emit ROLE ITEM STATE emits the requested record. Command CLAIM [CHECK] takes paths in that order. A single dash denotes stdin at either position. Reject swapped roles, different items, empty files and trailing records. With no second argument use unknown as check. Output one JSON object with item, claim, check and relation followed by LF. Either unknown yields unknown. Otherwise equal states yield agree and unequal states yield disagree. All three relations are valid outputs. A successful parse never attests to truth. Exit 0 on valid data, 2 on invalid data or file failure with no JSON. Exit 1 on usage error. --test runs local examples. No other versions or extensions are negotiated.
