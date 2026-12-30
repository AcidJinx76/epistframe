# Two AI agents agree the refund is complete. Where’s the money?

Imagine a customer asks about a refund. The first agent says, “Refund complete.” A second agent reads the case history and sends the customer the same answer.

Now look at the payment record. It shows that the refund request was submitted. The provider has yet to confirm the outcome.

How many independent confirmations did the customer get? Zero. The second agent repeated the first agent’s conclusion.

## Why I’m building EpistFrame

What worries me about that exchange is how easily it could pass a review. The messages agree. The handoff succeeded. The customer got a clear answer. And the case may be closed while the money is still missing.

When one agent’s summary becomes another agent’s instruction, a small change in wording can change what happens next. In this example, “We submitted your refund request and are waiting for confirmation” gives the customer a more accurate answer and the next agent a reason to keep the case open.

EpistFrame is an experimental machine-readable language for structured communication between AI agents. The aim is to preserve the difference between what someone reported, what the evidence supports and what an agent had permission to do.

## Where that distinction matters

A developer debugging a retry needs to know whether two agents used the same proposal. An automation team needs to know whether it can close a task. A security reviewer needs to distinguish a missing authorization record from a confirmed denial. A payments team may have evidence that money moved and still need to establish who authorized it.

I’d start with one question in a workflow you already run. If you removed the first agent’s summary, what evidence would the second agent have left?

## How the pieces fit

EpistFrame is the communication layer. PK Collaborate is a plugin in development for coordinating agents. At the core of the wider project is Phi Klōbos, a sovereign, neutral blockchain settlement rail. Its prototype runs on a testnet. Gold is the first planned application, and the test assets have no gold backing. Adopting EpistFrame does not require using the rail.

EpistFrame is now available as an experimental open-source preview. You can run the Python or JavaScript examples locally and examine a simple but consequential distinction: does the absence of an authorization record prove that permission was denied?

https://github.com/AcidJinx76/epistframe
