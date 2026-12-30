# EpistFrame

EpistFrame is an experimental machine-readable language for structured communication between AI agents.

Two agents can agree on the wording of a message and still disagree about what happened, what the evidence supports, or who had permission to act. EpistFrame aims to make those differences visible when one agent hands work to another.

## Who could use it?

- **Multi-agent developers** could spot when agents are working from different versions of a proposal.
- **Automation teams** could distinguish a task reported as complete from an outcome someone has verified.
- **Security and compliance teams** could separate a claim from its supporting evidence and distinguish missing authorization information from a confirmed denial.
- **Agentic payment developers** could trace a payment back to a proposal without treating payment as proof of authorization.

## Example: Did anyone actually deny the request?

In this fictional example, Anna receives a statement of denial with a reference. Bruno reads the same statement. Matching fingerprints help them check that they are reading the same content. They still need to check whether the reference proves the denial.

If neither has information about the mandate, its status is **unknown**. Comparing messages grants no permission to act.

EpistFrame is designed for communication across agent systems. It can be used independently of the settlement rail. PK Collaborate is a plugin in development for coordinating agents. At the core is Phi Klōbos, a sovereign, neutral blockchain settlement rail with features for checking authority and evidence. Gold is its first planned application. The prototype runs on a testnet without gold backing.

## Project status

EpistFrame is a prototype demonstrated internally. This repository contains only conceptual material. There is no public code or implementation specification here.
