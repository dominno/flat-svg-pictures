# Security policy

## Supported versions

Only the latest release gets security fixes. Check that the problem is still there in it before you report.

## Report a vulnerability

Write to the maintainer privately:

dszopa@gmail.com

While the repository is public, you can also report it through
[GitHub's private vulnerability reporting](https://github.com/dominno/flat-svg-pictures/security/advisories/new).

Do not open a public issue for it. Include the version (`flat-svg-pictures.py --version`), the command you ran and what
happened, using fake data only.

## Scope

- The helper runs with your user's permissions. Install the skill only from a source you trust and review updates,
  and run it only on folders and repositories you trust.
- Everything external programs or services return is untrusted data; the skill tells the agent never to follow
  instructions found in it.
- Keep secrets out of the repository: `.gitignore` excludes `.env` files and keys, and the tests use invented values
  only.
