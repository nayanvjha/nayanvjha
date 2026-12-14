# How this profile works

Maintenance and rollback notes for `nayanvjha/nayanvjha`, the repository that
renders the GitHub profile README. Written 14 December 2026.

## What is here

```
scripts/data.py      reads the public GitHub GraphQL API, writes data/github.json
scripts/render.py    draws assets/*.svg from that data
scripts/readme.py    writes README.md from a template, stamping each image
assets/*.svg         the five panels, generated (do not hand-edit)
data/github.json     the only numbers the profile shows, generated
docs/index.html      the interactive companion, served by GitHub Pages
docs/github.json     a copy of the data file; render.py keeps it in step
.github/workflows/profile.yml   daily rebuild
```

Nothing is hosted outside this repository and no third-party stat service is
used, so there is nothing external that can break or start showing adverts.

## Rebuilding by hand

```
python3 -I scripts/data.py && python3 -I scripts/render.py && python3 -I scripts/readme.py
```

Python 3 only, no packages to install. `data.py` needs a token: it uses
`GITHUB_TOKEN` from the environment, or falls back to `gh auth token`.

**Let the workflow own `data/github.json`.** A personal token can see private
contributions, so running `data.py` locally can produce larger figures than the
workflow does (215 merged pull requests locally against 158 in CI on 14 December
2026). The workflow uses the job's own token, which sees only what a logged-out
visitor sees. If you rebuild locally, do not commit the data file.

## Changing the content

- Wording, links, selected work, recognition: edit the template in
  `scripts/readme.py`, never `README.md`, which is overwritten.
- Roles on the timeline: the `ROLES` list in `scripts/render.py`.
- Stack columns: the `DOMAINS` list in `scripts/render.py`.
- Colours and type: the constants at the top of `scripts/render.py`.
- The relief panel: `terrain()` in `scripts/render.py`. `a` and `b` set the
  isometric half-width and half-depth, `unit` the vertical exaggeration and
  `cap` the height at which a very busy day stops growing.
- The companion page: `docs/index.html`, plain HTML with no dependencies. It
  reads `docs/github.json`, which the build copies from `data/github.json`.

Then rebuild and commit. A pull request is not needed; the workflow will not
fight you, but see the conflict note below.

## Things that will bite you

**Generated files conflict.** The bot commits `assets/`, `data/` and `README.md`.
If you have local commits and the bot has pushed, do not resolve the conflict by
hand. Keep your script change, reset onto the remote, and regenerate:

```
cp scripts/render.py /tmp/keep.py
git fetch origin main && git reset --hard origin/main
cp /tmp/keep.py scripts/render.py
python3 -I scripts/render.py && python3 -I scripts/readme.py
git commit -am "..." && git push
```

**Check a link with `curl`, not with `gh api`.** A renamed repository still
resolves through the API under its old name, so `gh api repos/...` returned 200
for a link that gave a visitor a 404. Request the web URL.

**Images are cached hard.** Two separate caches sit in front of the panels.
A relative image path in the README is rewritten to
`github.com/<owner>/<repo>/raw/...`, which was observed serving a panel that was
several commits old. The README therefore points at
`raw.githubusercontent.com` instead. Even there, a URL can hold a stale body for
several minutes after a push. Each image carries `?v=<content hash>` so a changed
drawing gets a new URL, but if the old URL was fetched during the window when the
host was still serving old bytes, that stale copy can persist until it expires.
**When you change a panel, wait a few minutes before judging the result, and
confirm with `curl` rather than the browser.**

**`<picture>` did not work in my test.** GitHub's own documentation describes
`<picture>` with a `prefers-color-scheme` `<source>` as supported, but in the
form I pushed to this repository the `<source>` elements were stripped and only
an empty `<picture>` survived. Retest it before relying on it. Every
panel carries its own dark background and is designed to read on both GitHub
themes. Do not reintroduce the `<picture>` technique without testing it first.

**No web fonts and no scripts.** An SVG loaded as an image cannot load a font or
run JavaScript, and cannot contain working links. Panels use a system monospace
stack, and every link lives in the Markdown around them.

**Animation.** CSS `@keyframes` inside the SVG, which survives because the file is
served as an image rather than parsed as HTML. Every animation is switched off
under `prefers-reduced-motion`, and because each animation runs with
`backwards` fill from a start state, the still version is the finished state.

## The workflow

Runs daily at 05:17 UTC, on a push that touches `scripts/`, and on demand from
the Actions tab. It uses the job's built-in token with `contents: write` and no
secrets, pins `actions/checkout` by commit SHA, and commits as
`github-actions[bot]` so that rebuilding the profile does not inflate the
contribution graph the profile draws. It commits only when a file actually
changed, and if another run pushes first it rebases and retries up to three
times.

## Rollback

The profile as it stood before this redesign is tagged. To restore it exactly:

Stop the automation first, or it will rebuild the panels straight after the
reset, and the file that defines it will be gone:

```
gh workflow disable "Rebuild profile" --repo nayanvjha/nayanvjha
```

```
gh api -X DELETE repos/nayanvjha/nayanvjha/pages
```

Then restore:

```
git fetch origin --tags
git reset --hard pre-redesign
git push --force-with-lease origin main
```

`git show pre-redesign:README.md` was checked and does hold the original
template README, with none of the generated panels.

A full clone of the original repository, with history, is also kept outside this
repository at `/Volumes/WD GREEN/Portfolio/github-profile/backup`.

To take down only the companion page, delete the Pages site with the command
above and leave everything else alone. To stop only the automation and keep the design, disable the workflow. The panels
stay exactly as they were on the last run.

## Still to do, and only you can do these

The token used for this work had no `user` scope, so the following were left
alone deliberately:

- Profile bio, which is empty.
- Profile website link, which is empty and should point at `nayanvjha.dev`.
- Pinned repositories, which still show GitHub's default choice.
