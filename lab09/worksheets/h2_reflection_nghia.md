# Lab 09 H2: Build, release, run

GitHub Actions builds the assistant's API and UI images from a specific commit and tags them with its SHA. Docker Compose starts the built images with deployment settings supplied at runtime, so the team can reuse the same images with different settings.

[The Twelve-Factor App, Factor V](https://12factor.net/build-release-run)
