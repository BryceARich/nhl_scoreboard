# Bot account setup

Claude contributes as **BryceAIRich**; the rules are in
[`CLAUDE.md`](../CLAUDE.md#claudes-github-identity). Once per clone:

1. Log the bot in to `gh` next to your own account, then `gh auth switch` back to yourself. Its
   token needs `repo`, `project`, `read:org` and `workflow` (for `.github/workflows/`).
2. Invite the bot to the repo with write access, and accept as the bot.
3. Add its remote and credentials. Nothing here is committed, and the token stays in `gh`:

   ```bash
   git config --local claude.botUser BryceAIRich
   git remote add bot https://BryceAIRich@github.com/BryceARich/nhl_scoreboard.git
   git config --local --add 'credential.https://BryceAIRich@github.com.helper' ''
   git config --local --add 'credential.https://BryceAIRich@github.com.helper' \
     '!f() { test "$1" = get && echo username=BryceAIRich && echo "password=$(gh auth token --user BryceAIRich)"; }; f'
   ```

Check it: `GH_TOKEN=$(gh auth token --user BryceAIRich) gh api repos/BryceARich/nhl_scoreboard -q .permissions.push`
should print `true`.

## The ruleset on `main`

[`.github/CODEOWNERS`](../.github/CODEOWNERS) makes @BryceARich the only code owner, but alone it
only requests their review. A repository ruleset makes it required. It is a repo setting, so
[`.github/rulesets/main.json`](../.github/rulesets/main.json) is the copy to check it against or
recreate it from; editing the file changes nothing on GitHub. Why: [ADR 0057](adr/0057-require-code-owner-approval-with-a-ruleset.md).

"Protect main" applies to the default branch:

| Rule | Setting |
|---|---|
| Require a pull request | 1 approval, from a code owner |
| New commits | dismiss stale approvals; someone other than the last pusher must approve |
| Required checks | `Licensed-data guard` and `Specs and lint (Ubuntu ARM64)`, from GitHub Actions; the branch needn't be up to date |
| Force pushes, branch deletion | blocked |
| Bypass | Repository admin role, for pull requests only |

The bypass is how @BryceARich merges a PR they authored, which GitHub won't let them approve. It
skips every requirement, failing checks included. If you push to a bot PR, you were the last pusher,
so merging it needs the bypass too. Renaming a CI job means updating the ruleset and the JSON.

**Create it** (once, from an admin account; the bot can't): in Settings → Rules → Rulesets, choose
New ruleset → Import a ruleset and pick the JSON file, or run this with your own account active in
`gh`:

```bash
gh api -X POST repos/BryceARich/nhl_scoreboard/rulesets --input .github/rulesets/main.json
```

**Check it:** this should list `pull_request` with `require_code_owner_review: true`, along with
`required_status_checks`, `non_fast_forward` and `deletion`:

```bash
gh api repos/BryceARich/nhl_scoreboard/rules/branches/main
```

The bypass list only shows to an admin, on the ruleset's settings page.
