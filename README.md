# Skill Library

This repository is the source of truth for the custom and installed Codex skills maintained by this workspace.

## Layout

- `skills/<skill-name>/SKILL.md` — each skill's workflow and instructions.
- `SOURCE_OF_TRUTH.md` — maintenance and migration rules.
- `CHANGELOG.md` — noteworthy changes to the skill library.

## Install on another computer

1. Clone this repository.
2. Copy or link the required skill folders from `skills/` to that computer's Codex skill directory (normally `D:\.codex\skills`).
3. Install any dependencies described by the individual skill, then configure local paths, API keys, and logins separately.

Do not commit `.env` files, API keys, browser profiles, cookies, or personal data.

## Maintenance

Make changes in this repository first. Update `CHANGELOG.md` for meaningful workflow or dependency changes, commit, and push. Then sync the changed skill directory to the local Codex skill root.
