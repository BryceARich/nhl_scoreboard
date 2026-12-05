# 0057. Require code owner approval on `main` with a ruleset

- **Status:** Proposed
- **Date:** 2026-12-04
- **Issue:** #57

## Context

`.github/CODEOWNERS` names @BryceARich as the only owner, but `main` had no branch protection or
ruleset, so a pull request could merge with no approval. @BryceARich is also the only admin who
reviews, and GitHub doesn't let anyone approve their own pull request.

## Decision

We will protect `main` with a repository ruleset: a pull request with one code owner approval, stale
approvals dismissed, the last push approved by someone else, the two CI checks passing, and no force
pushes or deletion. The Repository admin role can bypass it for pull requests only. A copy lives in
`.github/rulesets/main.json`; the settings are listed in
[`BOT_ACCOUNT.md`](../BOT_ACCOUNT.md#the-ruleset-on-main). The maintainer chose the required checks
and the bypass on 2026-12-04.

## Alternatives considered

- **Classic branch protection.** It can require the same review, but a ruleset matches
  `sports_ingest` and can be exported and imported as a file.
- **Approval only, as in `sports_ingest`.** An approved pull request could then merge with a failing
  licensed-data guard or specs.
- **No bypass.** The maintainer's own pull requests couldn't merge without disabling the ruleset.
- **A second code owner.** The task keeps @BryceARich as the only owner.

## Consequences

- A pull request from the bot waits for @BryceARich; another account's approval doesn't unblock it.
- An admin can merge any pull request past the requirements, failing checks included. That covers a
  `gh` session logged in as the maintainer, so the rule that Claude never merges still matters.
- Direct pushes to `main` are blocked for everyone.
- Renaming a CI job blocks merges until the ruleset is updated; a spec catches the file drifting.
- The ruleset itself is set by hand, and nothing detects the live setting drifting from the file.
