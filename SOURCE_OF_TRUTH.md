# Source of Truth

`skills/` in this repository is the canonical source for the skill library.

Local host directories such as `D:\.codex\skills`, `D:\.claude\skills`, `D:\.grok\skills`, and `D:\.agents\skills` are deployment targets, not independent sources. Do not make long-term edits only in those directories.

When a skill needs local configuration, use documented environment variables or a local ignored configuration file. Keep machine-specific paths out of shared instructions where practical.

Suggested release flow:

1. Edit a skill under `skills/`.
2. Test it locally.
3. Record notable changes in `CHANGELOG.md`.
4. Commit and push this repository.
5. Pull and deploy the changed skill on other computers.
