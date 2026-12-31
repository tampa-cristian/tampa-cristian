# Profile

The owner's GitHub profile: the README GitHub shows on the profile page and the workflow that draws its contribution
graph. A link starting with **/** is a repository-root path. Branch, commit, pull request title and label conventions
are in [contributing](/.github/CONTRIBUTING.md).

## Pull requests

- Asked to open or update a pull request, an agent does only that: it commits what belongs in it, pushes, and creates or
  edits it. It runs no checks or review and changes no code for it, and says which checks weren't run. The owner starts
  each review, and CI checks every pull request.
- Every pull request an agent opens or edits, through **gh pr create**, **gh pr edit** or any other tool, has the pull
  request [template](/docs/pull_request_template.md) as its body, filled in full: read the file and pass the result with
  **--body-file**. The contributing [process](/.github/CONTRIBUTING.md#pull-request-process) says how to fill it.
  Replace each placeholder comment with the content it asks for, tick the boxes that are true and leave the rest
  unticked, and never tick a box the work didn't earn. Renovate's pull requests are the one exception: Renovate writes
  its own body.
- The same pull request gets its labels when it's opened, each passed as **--label** to **gh pr create**: the ones the
  contributing [labels](/.github/CONTRIBUTING.md#labels) section maps from the types ticked in the template, plus
  **breaking** and **github** where they apply. Use only labels that section lists, and never create one.
