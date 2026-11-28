# GitWrapper Constitution

<!--
Sync Impact Report:
- Version change: 0.0.0 -> 1.0.0
- Modified principles: None (initial constitution replacement)
- Added sections: Core Principles; Architectural and Technological Constraints;
  Development Workflow and Quality Gates; Governance
- Removed sections: Placeholder principles and sections
- Follow-up TODOs:
  - TODO(RATIFICATION_DATE): Original adoption date is unknown.
-->

## Core Principles

### I. Separation of Responsibilities and Core Independence

The GitWrapper core MUST be independent of the web presentation layer. It MUST contain
HTTP communication, data models, domain rules, and typed exception handling. The core
MUST be importable and usable directly by Python scripts, tests, and other applications
without starting a web server or loading presentation dependencies.

The web interface MUST consume only the public functionality of the core. It MUST NOT
duplicate business rules or communicate directly with the GitHub REST API. Dependency
direction MUST preserve this separation.

### II. Mandatory Technology Stack

GitWrapper MUST use Python 3.11 or newer and MUST provide type annotations in every public
signature. External HTTP communication MUST use `httpx` exclusively. Pydantic v2 MUST be
used for input contracts, query parameters, and structured responses.

The web interface MUST use a lightweight Python web server and minimal HTML, CSS, and
standard JavaScript. Complex frontend frameworks and Node.js-dependent build pipelines
MUST NOT be used. Auxiliary libraries are permitted only when necessary and explicitly
justified in the technical plan.

### III. Resilience, Security, and Error Handling

Communication failures, timeouts, invalid responses, invalid parameters, authentication
errors, rate limits, and missing resources MUST be handled explicitly. HTTP-library
exceptions MUST NOT escape the core; they MUST be translated into a GitWrapper-specific
typed exception hierarchy.

The web layer MUST present understandable error messages without exposing sensitive
internals. Credentials and access tokens MUST be obtained exclusively from environment
variables and MUST NOT be hard-coded. Sensitive information MUST NOT appear in logs,
error messages, or web responses.

### IV. Quality and Verifiability

Every implemented feature MUST have automated unit tests using `pytest`. Unit tests MUST
run without external network access and MUST mock HTTP responses, failures, and exceptional
API conditions. Success and principal error scenarios MUST be covered. Public contracts
and interfaces MUST be testable independently of the web layer.

Functional validation MUST NOT rely exclusively on tests produced by the implementation
agent.

### V. SDD Governance and Traceability

The specification MUST guide implementation and MUST NOT be written retrospectively to
rationalize implementation decisions. Every implemented feature MUST be traceable to a
documented requirement, technical plan, and corresponding task.

No architectural or technological decision MAY contradict this constitution. Relevant
ambiguities and conflicts MUST be resolved during specification, clarification, and
planning before implementation. Changes to requirements or architectural decisions MUST
be reflected in the corresponding artifacts.

Implementation MUST NOT begin until all quality gates in the complete Spec Kit flow have
passed. This constitution is normative for all subsequent GitWrapper development.

## Architectural and Technological Constraints

The core and web boundaries in Principles I and II are mandatory system constraints.
All implementation artifacts MUST identify any external dependency, justify it against
the mandatory stack, and avoid introducing alternatives that conflict with this
constitution.

## Development Workflow and Quality Gates

Features MUST follow Spec Kit in specification, clarification, planning, task creation,
and implementation order. Pull requests or equivalent reviews MUST verify requirement
traceability, architecture compliance, test coverage, and security constraints before
approval.

Validation MUST include successful behavior, mocked communication failures, invalid
parameters, authentication failures, rate-limit responses, missing resources, and
sensitive-data exposure checks.

## Governance

This constitution supersedes all other project practices when a conflict exists.
Amendments require a documented proposal, recorded version increment, synchronized
artifacts, and approval through the project review process. The project MUST apply semantic
versioning to constitutional changes:

- MAJOR: a backward-incompatible removal or redefinition of governance or principles.
- MINOR: a new principle or section, or materially expanded mandatory guidance.
- PATCH: clarification, correction, or other non-semantic refinement.

Compliance review MUST occur for every feature specification, technical plan, task list,
implementation review, and pull request. Any unresolved exception MUST be documented,
approved, and reflected in the relevant specification artifacts before implementation.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): Original adoption date is unknown | **Last Amended**: 2026-11-22
