# Rules for Claude in this repository

## Authorship and attribution

- Commits are authored by `DoShyRaGg <228671052+DoShyRaGg@users.noreply.github.com>` (the repository's local git config). Never use another address. A merge made with `gh pr merge` takes the account's default email, so always pass `--author-email 228671052+DoShyRaGg@users.noreply.github.com`.
- Add Claude as `Co-Authored-By: Claude <noreply@anthropic.com>` in a commit only where it makes sense, meaning Claude wrote the change.
- Never add "🤖 Generated with Claude Code" or a `Claude-Session` line to commit messages, PR descriptions or release notes.

## Speaking for the owner

- Do not reply to issues, PR reviews or comments on GitHub, CurseForge or anywhere else under the owner's account. Write a draft and give it to the owner; they post it themselves.

## Branches and releases

- Work goes to `dev`. `main` changes only through a PR `dev` → `main` after the owner's «ок».
- Merging a PR and publishing a release (making it Latest) happen only on the owner's explicit «мержи» / «выпускай».
- Translation fixes go only into the base (`resourcepack/overrides.json` and the rest of the base), never into `editions/curseforge/` (see `CONTRIBUTING.md`).
