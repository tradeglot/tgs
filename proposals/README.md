# TGS proposals

Changes to a standard follow a public proposal process, with a comment period before a decision.

1. **Open an issue** describing the problem and the change. The maintainers say whether a proposal is needed (typo fixes and clarifications that change no behavior go straight to a pull request).
2. **Write a proposal** by pull request: copy [`0000-template.md`](0000-template.md) to `NNNN-short-name.md` with the next free number.
3. **Comment period:** at least 14 days for a minor version, 30 days for a major version, counted from the day the pull request is marked ready for review.
4. **Decision:** the maintainers accept, ask for changes, or decline, with the reason written in the pull request. An accepted proposal updates the standard, its schema and its conformance cases in the same pull request, and moves the standard's version.
5. **Accepted proposals are not edited.** A later change is a new proposal that names the one it replaces.

## Index

| Proposal | Title | Status |
| --- | --- | --- |
| [0001](0001-first-stable-versions.md) | First stable versions: TGS-1, TGS-3, TGS-8, TGS-13 | Accepted with the 1.0 release |

The first 1.0 version of a standard has no users to break, so the maintainers accept it without a comment period and say so in its proposal. The periods above apply to every change after it.

Versioning: within one major version a standard only adds (optional fields, new enum values, new cases). Changing the meaning of a field needs a new major version, served in parallel for the period the standard states.
