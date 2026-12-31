# Security policy

How to report a vulnerability, and how dependency updates and CI are kept secure.

## Reporting a vulnerability

Do not open a public issue or pull request for a security problem. Email the
[maintainer](mailto:tampacristianw@gmail.com) at tampacristianw@gmail.com with a description, reproduction steps, impact
and affected files. You will receive an acknowledgement, and fixes are coordinated privately before any disclosure.

## Dependency updates

GitHub's Dependabot alerts report known vulnerabilities in the dependencies, and Renovate's Dependency Dashboard lists
them. Fixes land through Renovate's monthly grouped updates, as set in its [configuration](/.github/renovate.json), and
an urgent one is forced from the dashboard or bumped by hand. The grouping, the cooldown and how vulnerabilities are
handled are in the [renovate](/docs/development/ci.md#renovate) section of the CI documentation.

## Continuous integration

Workflow hardening is described in the workflow [security](/docs/development/ci.md#workflow-security) rules.
