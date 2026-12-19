# Releasing

[Back to README](./README.md)

| [One-Time Setup](#one-time-setup) | [Dry Run on TestPyPI](#dry-run-on-testpypi) | [Publish a Release](#publish-a-release) | [Later Versions](#later-versions) |

## One-Time Setup

The publish workflow uses Trusted Publishing. PyPI trusts uploads from this repository's workflow, so no API token is stored anywhere. These settings must match the workflow exactly.

### PyPI and TestPyPI

Add a trusted publisher on [PyPI](https://pypi.org/manage/account/publishing/) and on [TestPyPI](https://test.pypi.org/manage/account/publishing/). Use these values on both sites:

| Field | Value |
| --- | --- |
| PyPI project name | `unofficial-lb-writer` |
| Owner | `RichardMcQuiston01` |
| Repository name | `unofficial-lb-writer-py` |
| Workflow name | `publish.yml` |
| Environment name | `pypi` on PyPI, `testpypi` on TestPyPI |

### GitHub Environments

In the repository, open **Settings > Environments** and create two environments:

1. `pypi`: under deployment branches and tags, allow only tags that match `v*`.
2. `testpypi`: no settings are needed.

You can also add a required reviewer to each one, so nothing uploads until someone approves it. This is optional. Creating a release is already the step that publishes, and the workflow refuses a bad tag.

### Rulesets

After `dev` is merged into `main` and CI passes there, import the files in `.github/rulesets/` under **Settings > Rules > Rulesets**. Import them only then, because the `main` ruleset requires the `CI passed` check.

[Back to Top](#releasing)

## Dry Run on TestPyPI

Do this before the first release, and any time the workflow changes.

GitHub lists a workflow, and shows its **Run workflow** button, only when the file is on the default branch (`main`). So `publish.yml` must be merged into `main` before the first dry run. A manual run only uploads to TestPyPI, so merging it first is safe.

1. Open **Actions > Publish > Run workflow**. Pick the branch to build, usually `dev`.
2. If `testpypi` has a required reviewer, approve the deployment when GitHub asks.
3. Install from TestPyPI in a clean folder:

```bash
python -m venv /tmp/lbtest
/tmp/lbtest/bin/pip install --index-url https://test.pypi.org/simple/ unofficial-lb-writer
/tmp/lbtest/bin/python -c "import unofficial_lb_writer as m; print(m.__version__)"
```

TestPyPI keeps every upload. A second dry run of the same version skips the files already there.

[Back to Top](#releasing)

## Publish a Release

1. Check that `__version__` in `src/unofficial_lb_writer/__init__.py` is the version to release.
2. Check that `CHANGELOG.md` has a `## [x.y.z]` section for it, with today's date.
3. Open a pull request from `dev` to `main`. Merge it when CI passes.
4. Create a GitHub release on `main` with the tag `v` plus the version, such as `v0.1.0`:

```bash
gh release create v0.1.0 --target main --title "v0.1.0" --notes-file -
```

Paste the changelog section as the notes, then press Ctrl+D. You can also create the release on the GitHub website.

5. If `pypi` has a required reviewer, approve the deployment when GitHub asks.
6. Install the new version in a clean folder and import it:

```bash
python -m venv /tmp/lbcheck
/tmp/lbcheck/bin/pip install unofficial-lb-writer==0.1.0
/tmp/lbcheck/bin/python -c "import unofficial_lb_writer as m; print(m.__version__)"
```

The workflow stops before it builds anything if the tag does not match the version, the tag is not on `main`, or the changelog has no section for the version. It also runs every test against the built wheel before it uploads.

[Back to Top](#releasing)

## Later Versions

1. On a `feature/` branch, change `__version__` in `src/unofficial_lb_writer/__init__.py`.
2. Move the `Unreleased` notes in `CHANGELOG.md` into a new version section.
3. Merge the branch into `dev`, then follow [Publish a Release](#publish-a-release).

PyPI never accepts the same version twice, even after you delete it. If a release goes wrong, fix it and publish the next patch version.

[Back to Top](#releasing)

---

[Back to README](./README.md)
