# EpistFrame

EpistFrame is an experimental machine-readable language for exchanging work reports between applications and AI agents. The **0.1.0-preview.2.1** clients compare what a sender reports with what another application says it observed.

[Download the preview ZIP](dist/epistframe-0.1.0-preview.2.1.zip) · [Source and integration guide](epistframe/README.md) · [EF1 specification](epistframe/SPEC.md) · [Examples](epistframe/examples/) · [ZIP checksum](dist/SHA256SUMS)

## Try it locally

Use an existing Python 3 or Node.js runtime. No account, package download, model access or background service is needed after obtaining the files.

- **ZIP** — extract the archive and open a terminal inside `epistframe-0.1.0-preview.2.1`.
- **Clone** — open a terminal at the repository root and run `cd epistframe`.

Run either command on Linux.

    python3 frame.py read examples/policy.json examples/policy-check.json
    node frame.mjs read examples/policy.json examples/policy-check.json

On Windows PowerShell use either command below. If the Python launcher is unavailable, replace the sample path with your existing interpreter's full path.

    node .\frame.mjs read examples\policy.json examples\policy-check.json
    & 'C:\path\to\python.exe' .\frame.py read examples\policy.json examples\policy-check.json

The first report says permission was denied and cites a memo. The second system has no decision on file. Look for `"permission":"unknown"` in the comparison. The original denial remains visible. Neither message proves a denial or grants permission.

## Connect two programs

A worker can write a claim to stdout. A monitor can read it on stdin and send a linked check. For example, in a Unix shell with both runtimes available, run

    python3 frame.py claim M1 CI8 build42 done log7 allowed "Build complete" | node frame.mjs check - M2 open '~' unknown "Still queued"

For the full round trip, run `python3 exchange.py` or invoke `exchange.py` with your Windows Python executable. The test launches both clients, so Node must be on PATH. It exercises builds, packing, policy review and refund reports. All examples are fictional.

## Scope

Use a different item ID for each job revision. The clients flag conflicting IDs and count identical repeats within one review. They do not remember previous runs, authenticate sources, check the referenced documents or execute actions. A report of a refund is not proof of a transfer.

The clients run independently of any settlement rail. PK Collaborate is a separate project for coordinating agents. Phi Klōbos is a separate sovereign, neutral settlement rail project. Gold is its first planned application. This preview includes no settlement integration.

The preview clients were exercised locally on Linux with Python 3.12.16 and Node.js 24.24.0 and on Windows with Python 3.14.2 and Node.js 24.19.0. Other combinations and third-party agent platforms have not been validated here.

## License

The preview sources and documentation in [epistframe](epistframe/) are covered by the [MIT License](epistframe/LICENSE). Other repository materials are outside this grant.
