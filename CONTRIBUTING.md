# Contributing to ShakeTune

Thank you for your interest in contributing!

## How to Contribute

- Fork the repository and create your branch from `main`.
- Make your changes and commit them with clear messages.
- Push to your fork and open a Pull Request (PR) against the original repository.

## Running Tests

We use GitHub Actions to run smoke tests automatically on PRs and pushes to `main`.

### Local Testing (Linux/Docker)
- You can use the provided `ci/run-smoke-test-docker.sh` script for a local CI-equivalent test run.
- This script is for local use only and does not run in the upstream repository, so it will not incur any cost or use external CI resources.
- Requirements: Docker installed, and `klipper` and `klippain-shaketune` directories present in your workspace.

### CI Testing
- All PRs and pushes to `main` will trigger the `.github/workflows/smoke-test.yml` workflow.
- This workflow builds, installs dependencies, and runs all tests in a clean Ubuntu environment.

## Code Style
- Follow PEP8 for Python code.
- Write clear, concise commit messages.

## Need Help?
Open an issue or discussion in the repository.
