# Rules for Claude in this repository

This file is public. No personal data here (email addresses, names, local paths with a user name): rules that need them go to `CLAUDE.local.md` (git-ignored).

## Authorship and attribution

- Commits are authored by the owner's GitHub noreply address, as set in the repository's local git config (`git config user.email`); never any other address. A merge made with `gh pr merge` takes the account's default email, so always pass `--author-email` with that same address.
- Add Claude as `Co-Authored-By: Claude <noreply@anthropic.com>` in a commit only where it makes sense, meaning Claude wrote the change.
- Never add "🤖 Generated with Claude Code" or a `Claude-Session` line to commit messages, PR descriptions or release notes.

## Speaking for the owner

- Do not reply to issues, PR reviews or comments on GitHub, CurseForge or anywhere else under the owner's account. Write a draft and give it to the owner; they post it themselves.

## Branches and releases

- Work goes to `dev`. `main` changes only through a PR `dev` → `main` after the owner's «ок».
- Merging a PR and publishing a release (making it Latest) happen only on the owner's explicit «мержи» / «выпускай».
- Translation fixes go only into the base (`resourcepack/overrides.json` and the rest of the base), never into `editions/curseforge/` (see `CONTRIBUTING.md`).
