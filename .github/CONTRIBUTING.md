# Contributing

Thank you for your interest in contributing! All changes land through pull requests against **main**, except the nightly
graph refresh. This file is the single source of truth for branch, commit and pull request conventions.

## Before you start

- Opening a pull request does not guarantee it will be merged.
- Don't take it personally if your pull request is rejected or changes are requested.
- Read the code of [conduct](/.github/CODE_OF_CONDUCT.md) and the [security](/.github/SECURITY.md) policy.
- Set up locally with **npm ci**.
- Make changes in a dedicated branch and never commit directly to **main**.
- Sign every commit with a verified
  [signature](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification),
  since **main** requires signed commits.
- Update the relevant documentation or configuration in the same pull request when a change affects them.
- Comments are rare. Prefer a clearer name, a smaller function or a precise type, and comment only a non-obvious reason
  or behaviour the code can't show.

## Branches

The type is one of the [types](#types) below, and the part after the slash uses only lowercase letters, numbers and
hyphens.

```text
<type>/<short-kebab-description>
```

### Examples

- Good: **feat/github-enhance**
- Good: **fix/graph-colors**
- Bad: **add-new-feature** (missing type)
- Bad: **pr-16-september-2026** (no type before a slash)

## Commit messages

Every commit follows the Conventional Commits [specification](https://www.conventionalcommits.org/en/v1.0.0) without a
scope, using the [types](#types) below. CI does not validate commit messages, but a consistent history makes a pull
request much easier to review. The repository is squash-merge only, so the pull request title, not the individual
commits, becomes the commit on **main**. Renovate's commits are exempt from these conventions: its commits carry the
scoped prefixes listed under continuous [integration](#continuous-integration), so its pull request titles match the
title shape below. The nightly [draw-graph](/.github/workflows/draw-graph.yaml) workflow is exempt too: it pushes
**chore(profile): refresh profile graph** directly to **main**, with no pull request.

```text
<type>: <description in lowercase>
```

The description follows the same rule as a pull request [title](#pull-request-titles): it must not start with an
uppercase letter. A **!** after the type marks a breaking change.

### Examples

- Good: **feat: add certifications section**
- Good: **ci: harden workflows**
- Good: **feat!: replace the graph layout**
- Bad: **reworked navigation** (missing type)
- Bad: **revert** (a bare word, with no type, colon and description)

## Pull request titles

CI validates every pull request title against this shape:

```text
<type>(<scope>): <description in lowercase>
```

The type and scope are required and must be one of the [types](#types) and [scopes](#scopes) below, and the description
must not start with an uppercase letter. A **!** before the colon marks a breaking change. The title becomes the squash
commit on **main**, so write it as the final commit message.

### Types

- **build**: tooling configuration.
- **ci**: workflows, actions, Renovate.
- **docs**: documentation only.
- **feat**: new feature or enhancement.
- **fix**: bug fix or style correction.
- **upgrade**: dependency version bumps.

### Scopes

- **core**: root configuration, workflows and repository-level documentation.
- **profile**: the profile [README](/README.md) and the contribution graph.
- **dependencies**: dependency version bumps.
- **config**: used only by Renovate's config-migration pull request.

### Examples

- Good: **feat(profile): add certifications section**
- Good: **docs(core): improve label descriptions**
- Good: **feat(profile)!: replace the graph layout**
- Bad: **Added new feature** (missing type and scope)
- Bad: **feat: add certifications section** (missing scope)
- Bad: **fix(profile): graph** (missing meaningful description)
- Bad: **feat(profile): Add certifications section** (uppercase description)

## Pull request process

1. Fill in the pull request [template](/docs/pull_request_template.md), which GitHub loads into the body of a pull
   request opened on the website: what changed and why, the type of change and the changes made. Keep every section, and
   write None under one with nothing to add.
2. Add the [labels](#labels) that match the change.
3. Run **npm run check** locally while you work on the change, and fix any issues that appear. CI runs it again on the
   pull request.
4. Make sure every CI check is green before requesting a final review. The title and lint checks are required, so GitHub
   blocks the merge until both pass.
5. The maintainer listed in [codeowners](/.github/CODEOWNERS) must approve the pull request before it can be merged.
6. Once approved, the pull request is squash-merged and its head branch deleted automatically.

When formatting or safe lint fixes are needed, run **npm run write** and review the resulting changes before committing
them.

## Labels

Every pull request carries the label of each type of change it makes, the same types the template ticks:

- **feat**: **enhancement**
- **fix**: **bug**
- **docs**: **documentation**
- **build**: **build**
- **ci**: **CI/CD**
- **upgrade**: **dependencies** and **upgrade**

A breaking change, a **!** in the title, also gets **breaking**, and a change under the [github](/.github) directory
also gets **github**. Renovate labels its own pull requests, adding **npm**, **javascript** and **github** for the
ecosystems an update comes from. The maintainer applies **duplicate**, **invalid**, **question** and **wontfix** during
review; nobody sets them when opening a pull request.

## Continuous integration

Every pull request runs two checks, and every push to **main** runs all but the title check:

- [check-title](/.github/workflows/check-title.yaml): validates the title against the types and scopes above.
- [check-lint](/.github/workflows/check-lint.yaml): runs **npm run check**.

On the first Monday of each month, [renovate](/.github/renovate.json) updates its grouped dependency pull requests in
place, all prefixed **upgrade(dependencies)**: one for every minor and patch update, packages and GitHub Actions alike,
one for the majors, and one for lock file maintenance. Between those windows it leaves them alone, unless you tick the
rebase box in the pull request to bring it up to date with **main**.

Its branches start with **upgrade/**, it requests the code owner's review, and a major update waits until it's approved
on the Dependency Dashboard, then is labelled **breaking**. Its labels are listed under [labels](#labels).

Repository settings, the shared setup actions and the workflow security rules are described in the
[ci](/docs/development/ci.md) docs.
