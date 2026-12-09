# Contributing to the technical preview

We welcome reproducible false passes, false failures, information leaks, scoring shortcuts, cases that fail to generalize, new synthetic tasks, independent replications, and proposed scoring improvements.

## Report a counterexample

Open an issue with the benchmark version and archive SHA-256, affected suite and case or a minimal new synthetic case, reproduction commands, expected behavior, observed score, and the evidence that distinguishes them. Include the smallest useful trace. Remove credentials and real private material, and share only artifacts you have permission to redistribute.

For an exploratory model run, identify the model and adapter, action and token budgets, sampling settings, tool access, and any human intervention. Keep original traces and report endpoint errors, invalid responses and incomplete episodes. Label any changed scorer or protocol and attach its version. Report the relevant outcome rather than a pooled intelligence score.

## Propose a change

Add a minimal regression fixture, describe how the proposal affects previous results, and identify any new tradeoffs. Use versioned files for scorer changes. Task families should use redistributable synthetic material and state which behaviors an independent reader could verify. Keep known regression examples separate from any held-out evaluation.

Maintain an issue record for supported, rejected, and unresolved criticisms. Give a reason when closing a report and leave the original counterexample available for review.
