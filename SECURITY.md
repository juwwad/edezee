# Security policy

## Supported versions

Edezee is a small project with one live line of development.

| Version | Status | Security fixes |
| --- | --- | --- |
| `main` (v2, public beta in progress) | Supported | Yes |
| v1 release line | Maintenance only | Critical fixes only |

## Reporting a vulnerability

Please do not open a public issue for a security problem. Use GitHub's private
reporting instead: **Security** tab → **Report a vulnerability** on
[github.com/juwwad/edezee](https://github.com/juwwad/edezee/security/advisories/new).
That opens a private advisory visible only to the maintainer.

Please include what you did, what happened, what you expected, and the smallest
input that reproduces it. Do not include a real API key, a real syllabus you do
not own the rights to, or student data in the report.

Expect an acknowledgement within a few days. There is no bug bounty.

## What counts

In scope:

- Reading another user's deck, conversation or stored provider key (v2 work;
  per-user isolation is an invariant, so any cross-tenant read is a bug).
- Extracting a provider key from the API, the logs, the database or the browser
  bundle.
- Server-side request forgery, path traversal, or argument injection through the
  upload, plan or generation endpoints.
- Denial of service that a single ordinary request can trigger (unbounded topic
  counts, memory growth per request, retry storms against a provider).
- Secrets committed to the repository or shipped in a frontend image.

Usually out of scope:

- Prompt injection into *generated slide content*. The design assumes model output
  is untrusted, and the pipeline is measured on not leaking injected instructions
  into a deck. A slide that says something odd is a content-quality bug — report
  it as a normal issue.
- Reports that require a compromised host, a malicious browser extension, or
  physical access.
- Missing security headers on a local development server.

## How secrets are handled

- Configuration is environment-only. `.env`, `.env.local` and real keys are
  gitignored, and `.env.example` ships with empty values.
- A bring-your-own provider key must be encrypted at rest, never logged, never
  returned to the browser, and revocable. A pull request that adds a key to logs,
  diagnostics, error messages or a response body is a security bug.
- Container images install from hashed lock files
  (`backend/requirements.lock`, `package-lock.json`), refuse package install
  scripts, and run as a non-root user.
- `ALLOWED_ORIGINS` is an allowlist, not a wildcard. Do not widen it in code.

## Data leaving the machine

Edezee sends syllabus topic text and research queries to the provider you
configure: OpenRouter for drafting, Tavily for research when a key is set. It
stores nothing else and has no database in v1. If you paste student data or
anything confidential, it reaches those providers.

## Dependencies

Dependency upgrades arrive as pull requests and run the same gates as any other
change: the backend suite, the harness suite, the 12-case mock evaluation, and a
frontend build plus typecheck.
