# Continuous integration

How pull requests are checked and how the repository is configured on GitHub. The branch, commit and pull request
conventions contributors follow are in [contributing](/.github/CONTRIBUTING.md). The workflow, action and Renovate files
under [github](/.github) are the source of truth for their steps and settings; this page covers what each is for and the
rules they follow.

## Repository settings

Squash merge is the only merge method, so the pull request title becomes the commit on **main**, and the head branch is
deleted on merge.

The **main** ruleset requires the jobs of the two check workflows, Validate title and Validate code, to pass on a branch
that is up to date with **main**. It also blocks force pushes and deleting the branch, and requires signed commits and a
linear history. Deploy keys are on its bypass list, so the nightly [graph](#profile-graph) can push directly. The code
owner's approval is enforced by review, not by the platform.

Issues, which the Dependency Dashboard and the config warning need, the dependency graph and Dependabot alerts stay on;
Dependabot security updates and version updates stay off, since Renovate owns the updates.

## Workflows

The [workflows](/.github/workflows) directory holds two checks, the graph workflow and one maintenance workflow. The
checks run on pull requests, and check-lint also runs on every push to **main**.

- [check-title](/.github/workflows/check-title.yaml) validates the pull request title against the **title** naming
  [pattern](#naming-patterns): an allowed type, a required scope and a subject that doesn't start with an uppercase
  letter.
- [check-lint](/.github/workflows/check-lint.yaml) runs **npm run check** on the shared setup.
- [draw-graph](/.github/workflows/draw-graph.yaml) redraws the contribution graph every night and publishes it, as the
  [graph](#profile-graph) section describes.
- [reset-workflow](/.github/workflows/reset-workflow.yaml): Warning: it irreversibly empties the Actions history, every
  run of every workflow but its own, with their logs and artifacts, and every Actions cache of every branch, and it runs
  from **Run workflow** on the Actions tab with no confirmation. It cancels the other queued and running runs first,
  waits out the API rate limit as it goes, and a run that fails leaves what it didn't delete to the next one.

No workflow audits the dependencies. A lockfile-wide audit fails every pull request, the update that fixes one advisory
included, as long as any other advisory is open, so known vulnerabilities are tracked by GitHub's Dependabot alerts and
fixed through Renovate's updates instead, as the [renovate](#renovate) section describes.

## Profile graph

draw-graph runs on a nightly schedule and from **Run workflow** on the Actions tab, in two jobs:

- **draw** runs the third-party graph action with a read-only token and hands the image over as an artifact.
- **publish** checks the image, restyles it, adds the languages donut and pushes **chore(profile): refresh profile
  graph** directly to **main**. An image with unexpected content or a new layout fails the job, and an unchanged one
  makes no commit.

The publish job reads two repository secrets:

- **GRAPH_DEPLOY_KEY** is the private half of the deploy key, with write access, that pushes the commit. The workflow's
  own token can't bypass the ruleset.
- **GRAPH_LANGUAGES_TOKEN** reads the languages of the owner's repositories. When it's rejected, the graph is published
  without the donut and the run shows a warning.

## Composite actions

The [actions](/.github/actions) directory holds the shared setup: [setup-project](/.github/actions/setup-project) chains
[setup-node](/.github/actions/setup-node), which installs the Node in the [nvmrc](/.nvmrc), then runs **npm ci
--ignore-scripts**.

A script longer than one command lives in the [scripts](/.github/scripts) directory, in a folder named after the
workflow or action that runs it, as a **.sh** file that starts with **set -euo pipefail** or as a **.py** file. That
workflow or action runs it with `bash .github/scripts/<workflow-or-action>/<name>.sh` or
`python3 .github/scripts/<workflow-or-action>/<name>.py` from the checked-out repository, passing its inputs as **env**.
A one-line command, such as **npm run check**, stays inline in **run**.

## Renovate

Dependency updates come from the Renovate GitHub app, configured by the [renovate](/.github/renovate.json) file. How it
behaves:

- New versions arrive once a month, in a window on the first Monday in the configured time zone, and only that window
  opens a branch or updates an open one.
- Every minor and patch update, npm packages, Node in the nvmrc, npm in **packageManager** and the GitHub Actions alike,
  shares one group, and every major shares another. Each group is one pull request titled **upgrade(dependencies)** on
  an **upgrade/** branch, so both match the naming [patterns](#naming-patterns), labelled **dependencies**, **upgrade**
  and the ecosystems it holds, from the contributing [labels](/.github/CONTRIBUTING.md#labels). The runner image is left
  out.
- A major waits for approval on the Dependency Dashboard and gets the **breaking** label, and stays apart from the rest
  so a breaking release never holds the others back.
- A group keeps one branch and one pull request. Between windows it falls behind when **main** moves, so before merging
  one that's behind, tick the rebase box in its body or on the Dependency Dashboard: Renovate then rebases it outside
  the window, with the newer versions that are out of their cooldown, and the checks run against the current **main**.
  Renovate stops updating a branch someone else pushed a commit to, until that commit is dropped, and a group closed
  without merging comes back in the next window.
- Every pull request requests a review from the [codeowners](/.github/CODEOWNERS) and is merged by hand once every check
  passes.
- A version is offered only after a cooldown that grows from patch to major, and lock file maintenance, which refreshes
  the transitive dependencies, opens its own pull request in the same window. A version still inside its cooldown is
  listed on the pinned Dependency Dashboard, where a box forces it early.
- Versions stay exact, and **engines** ranges aren't touched.
- Renovate opens no separate security pull requests, so a fix never repeats a bump already in a group: the next group
  update that reaches a fixed release carries it. Dependabot alerts report a vulnerability as soon as it's published,
  the dashboard lists the known ones, and a fix that can't wait for the window is forced from the dashboard or bumped by
  hand.
- **replacements:all** and **workarounds:all** are taken alone rather than through **config:recommended**, whose
  semantic commit prefixes set **chore** and **fix** per package, win over **upgrade** and fail check-title.

## Workflow security

- Every action is pinned to a full commit SHA with its exact release tag as a trailing comment, never a floating major,
  a branch or a bare tag, because a tag can be moved and a SHA can't. Renovate's
  **helpers:pinGitHubActionDigestsToSemver** preset pins any tag it finds to its SHA with the full release tag as the
  comment, and bumps the SHA and the comment together in its monthly window.
- Least privilege: each workflow declares the minimum **permissions** it needs, and **GITHUB_TOKEN** is never granted
  write access, except **actions: write** in reset-workflow, which deleting runs and caches needs. It runs only when
  dispatched by hand, by someone with write access to the repository.
- **actions/checkout** runs with **persist-credentials: false**, so no credentials are left behind on the runner. The
  graph's publish job is the exception, since it pushes a commit.
- No workflow uses **pull_request_target**, and only the graph's publish job reads repository secrets. It never runs on
  a pull request.
- Runs for the same pull request share a concurrency group with **cancel-in-progress: true**, and every job declares a
  **timeout-minutes**. A second reset-workflow dispatch queues behind the first, which either cancels it as a pending
  run or, when it arrives during the delete phase, leaves the rest of the reset to it. A second draw-graph run waits for
  the first to finish.
- Jobs run on a pinned runner image, never **ubuntu-latest**. Renovate leaves the image alone, so it's bumped by hand.
  check-title is the exception: it runs on **ubuntu-slim**, the cheaper single-core runner, which GitHub offers under no
  pinned label. It fits only a short job that needs no checkout or build.

## Naming patterns

The conventions from CONTRIBUTING as regular expressions, for tooling and agents:

```text
branch   ^(build|ci|docs|feat|fix|upgrade)/[a-z0-9-]+$
commit   ^(build|ci|docs|feat|fix|upgrade)!?: (?![A-Z]).+$
title    ^(build|ci|docs|feat|fix|upgrade)\((core|profile|dependencies|config)\)!?: (?![A-Z]).+$
```

Only the pull request title is enforced, by check-title. Branch names and commit messages are checked in review.
Renovate's branches match **branch**, its commit messages are exempt, and its pull request titles match **title**. The
graph's nightly commit is exempt too, since it has no pull request.

## Known limitations

- The hosted Renovate app runs a release that can trail the newest one, and rejects the whole file over an option it
  doesn't know yet: it reports the file on the config warning issue and stops until it catches up. The
  **dependencyDashboard** object needs Renovate 44.233.0 or newer. Check the **renovateVersion** at the top of the app's
  job log on the Mend portal, and validate a change with that release:

```bash
npm exec --package=renovate@<renovateVersion> -- renovate-config-validator --strict
```
