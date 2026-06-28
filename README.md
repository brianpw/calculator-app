# Calculator App

This repository is a standalone target project for exercising the harness CLI end-to-end: the harness clones this repo, reads `SPEC.md` as its pipeline input, and has agents write all application code (Flask app, SQLite integration, HTML frontend) on a generated feature branch, which is then opened as a pull request against `main`. The `main` branch is permanently the empty scaffold — no application source code ever lands here — so each harness test run starts from a clean, identical baseline. See `SPEC.md` for the full specification of what the harness builds.
