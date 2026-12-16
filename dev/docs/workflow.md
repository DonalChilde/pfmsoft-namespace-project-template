# Dev workflow notes

## Feature dev steps

- Ensure dev branch is current!
- make a feature branch from the dev branch
- code the feature.
- ensure tests are written and pass.
- update docs.
- Make a PR for the feature branch. ENSURE USING THE DEV AND FEATURE BRANCHES!
- squash merge feature branch to dev

## Release steps

- Ensure dev branch is current!
- Make a release branch from the dev branch
- Make a PR for the release branch. ENSURE USING THE DEV AND RELEASE BRANCHES!
- Update the version using `./dev/scripts/bump.sh`
- ensure tests pass
- check docs are up to date.
- Update the changelog by promoting `Unreleased`, make sure to update metadata.
- Ensure local branch pushed to origin
- Accept PR, and merge to dev. ENSURE MERGING TO THE CORRECT BRANCH!
- Merge dev into main
- Make a release branch
- Make a tag on the release branch with `./dev/scripts/tag.sh`
- Make a PR for the release branch against main. ENSURE MERGING TO THE CORRECT BRANCH!
- make Github Release using latest tag.

## Updating Dependencies to current releases

Uses `./dev/scripts/dependency-report.py`
