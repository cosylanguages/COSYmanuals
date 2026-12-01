# Security policy

COSYmanuals is a public static site. All manual pages are open; the repository must not contain private learner data, credentials, or content that cannot be published.

## Reporting a problem

Use GitHub's **private vulnerability reporting** for this repository (Security → Advisories → Report a vulnerability). Do not open a public issue for a suspected vulnerability, leaked secret, or exposed personal data.

Please include the URL or file, the steps to reproduce, and the impact. If a credential has been committed, rotate it first; deleting the commit is not enough.

## Scope

In scope:

- cross-site scripting or unsafe HTML injection in manual pages, the library, or the studio;
- broken Subresource Integrity, mixed content, or a compromised shared asset;
- exposed credentials, service-role keys, or learner records;
- authentication or authorisation bypass in the legacy Supabase tooling;
- answer-key exposure that is not clearly labelled as a teacher edition.

Out of scope:

- content accuracy or translation quality — use the content-review issue template instead;
- missing native-speaker review — tracked in `docs/audits/`;
- the public nature of lesson text (that is an intentional product decision).

## Current posture

- The site is static GitHub Pages output. There is no live server-side learner database.
- Shared ecosystem CSS and JS are vendored under `shared/vendor/ecosystem-strip/`; the only
  remaining external script is the version-pinned Supabase SDK, protected by Subresource Integrity.
- The Supabase scripts in `scripts/` and `SECURITY_REVIEW.md` describe **inactive legacy tooling**, not the current content source.
- Print booklets keep answer keys hidden by default; a teacher explicitly enables the teacher edition
  with the “Teacher answer key” control or `?answers=1`.
