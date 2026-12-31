# IFDD — read me first

[Deutsch](README_1st_de.md) · English

This page gets you from an empty Linux machine to a running IFDD installation on
that machine, and gives a first overview of the system. Every shell block can be
copied as it is. The test [`tests/test_readme_1st.py`](tests/test_readme_1st.py)
runs these blocks (see [Honesty notes](#honesty-notes)).

## 1. IFDD in three sentences

- **Domains keep their data.** Every domain publishes its own records from its
  own endpoint.
- **A shared schema replaces a shared system.** Records are checked against
  published JSON-LD contexts and vocabularies.
- **Identity is separate from location.** Identifiers are permanent, hosts may
  change.

More: [the idea](README.md), [a short walk through IFDD](docs/concepts/00-introduction.md).

## 2. The system at a glance

![Six groups of repositories: concept, templates, model, runtime packages, installation tool, tools](docs/concepts/diagrams/03-1-groups.svg)

Every service is an instance of a cookiecutter template. The tool `ifdd-meta`
(repository [`meta`](https://github.com/ifdd-de/meta)) creates the instances,
builds and starts them and tests them. On one machine with the host suffix
`demo.test` of this guide:

| Service | Repository | Address | Purpose |
|---|---|---|---|
| proxy | [`proxy`](https://github.com/ifdd-de/proxy) | ports 80, 443 | Traefik in front of every service, login gate for wf |
| keycloak | [`keycloak`](https://github.com/ifdd-de/keycloak) | `https://id.demo.test/` | identity provider: realm, roles, groups |
| be | [`be`](https://github.com/ifdd-de/be) | `https://rest.demo.test/` | JSON-LD backend, rights per context |
| ui | [`ui`](https://github.com/ifdd-de/ui) | `https://ui.demo.test/` | web frontend |
| schema, type, unit | [`schema`](https://github.com/ifdd-de/schema), [`type`](https://github.com/ifdd-de/type), [`unit`](https://github.com/ifdd-de/unit) | `https://schema.demo.test/v1/` … | contexts, vocabularies, units |
| model | [`model`](https://github.com/ifdd-de/model) | `https://model.demo.test/v1/` | LinkML sources of the model (prototype) |
| ct | [`ct`](https://github.com/ifdd-de/ct) | — | command line pipelines over JSON-LD records, demo data |
| ts | [`ts`](https://github.com/ifdd-de/ts) | `https://ts.demo.test/` | time series: VictoriaMetrics and Grafana |
| ts-api | [`ts-api`](https://github.com/ifdd-de/ts-api) | `https://ts.demo.test/tsapi/` | REST interface of the time series |
| wf | [`wf`](https://github.com/ifdd-de/wf) | `https://wf.demo.test/` | workflows (Kestra), flows in Git (`https://git.demo.test/`) |
| lab | [`lab`](https://github.com/ifdd-de/lab) | not in this guide | notebooks (JupyterHub), optional |

How the repositories fit together:
[concept 03](docs/concepts/03-repositories.md).

## 3. Requirements

- Linux (Debian or Ubuntu) on x86_64. The public demo server, which runs the
  same services, is sized at 16 GB of memory and 50 GB of disk
  ([demo server](https://github.com/ifdd-de/meta/blob/main/docs/demo-server.md#requirements)).
- Docker Engine with the Compose plugin, from
  [Docker's own repository](https://docs.docker.com/engine/install/), and your
  user in the group `docker` (log in again afterwards). That group is
  equivalent to root on this machine.
- `git`, `curl`, and a normal user: `ifdd-meta create` refuses root.
- `sudo` for two lines in step 4 (`/etc/hosts`, trust store).

On macOS, follow [the Colima guide](https://github.com/ifdd-de/meta/blob/main/docs/local-macos-colima.md)
instead. For a public server with Let's Encrypt see
[the demo server](https://github.com/ifdd-de/meta/blob/main/docs/demo-server.md),
for several servers [multi-server](https://github.com/ifdd-de/meta/blob/main/docs/multi-server.md).

<!-- test: full -->
```bash
docker version --format '{{.Server.Version}}'
docker compose version
```

## 4. Install

Run the blocks one after the other in the same terminal: later blocks use the
variables of earlier ones. The paths are examples.

**Paths and Git identity.** Every instance becomes a local Git repository, so
Git needs a name and an e-mail address (only set here if missing):

<!-- test: run -->
```bash
export IFDD_META="$HOME/ifdd/meta"
export IFDD_INST="$HOME/ifdd/installation"
export IFDD_RUN="$HOME/ifdd/run"
git config --global user.name >/dev/null || git config --global user.name "Your Name"
git config --global user.email >/dev/null || git config --global user.email "you@example.org"
```

**uv** ([docs](https://docs.astral.sh/uv/)), only if missing:

<!-- test: run -->
```bash
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv --version
```

**ifdd-meta** at its newest release; all templates share that release number:

<!-- test: run -->
```bash
git clone https://github.com/ifdd-de/meta "$IFDD_META"
cd "$IFDD_META"
TAG=$(git tag --list 'v*' --sort=-version:refname | head -n 1)
git -c advice.detachedHead=false checkout --quiet "$TAG"
uv sync --quiet --python 3.14
source .venv/bin/activate
echo "ifdd-meta $TAG"
```

**Describe the installation.** Every service except lab, a local CA for TLS,
short host names below `demo.test`. `.env` holds the paths of this machine and
later the password of the demo user; it never goes into Git.

<!-- test: run -->
```bash
mkdir -p "$IFDD_INST" "$IFDD_RUN"
cd "$IFDD_INST"
cat > installation.yaml <<EOF
installation: local
hosts:
  suffix: demo.test
tls: local-ca
realm: ifdd
context_root: ifdd.de
templates:
  ref: $TAG
services:
  proxy: {}
  keycloak: {}
  be: {}
  ui: {}
  schema: {}
  type: {}
  unit: {}
  ct: {}
  ts: {}
  ts-api: {}
  wf: {}
  model: {}
EOF
(umask 077; printf 'IFDD_META_WORKDIR=%s\nIFDD_META_PERSIST=%s\n' "$IFDD_RUN/work" "$IFDD_RUN/state" > .env)
```

**Compile, check, create.** `compile` writes the complete settings next to the
description, `create` makes one instance per service in `$IFDD_RUN/work`:

<!-- test: run -->
```bash
ifdd-meta compile installation.yaml
ifdd-meta config check
ifdd-meta create
```

**Host names and the local CA.** `local-setup` prints the `sudo` commands for
`/etc/hosts` and the trust store and runs nothing. Read them first:

<!-- test: run -->
```bash
ifdd-meta local-setup
```

Then run them:

<!-- test: full -->
```bash
ifdd-meta local-setup | grep -v '^#' | bash -e
getent hosts id.demo.test
```

**Build and start.** The first `build` pulls and builds several gigabytes; `up`
starts the services in order and waits until each one is healthy:

<!-- test: full -->
```bash
ifdd-meta build
ifdd-meta up
ifdd-meta status
```

**Demo data and tests.** `demo load` creates the user `ifdd-demo` and loads a
fake energy grid with time series; `test` runs the integration tests that only
read:

<!-- test: full -->
```bash
ifdd-meta demo load
ifdd-meta test
```

## 5. First login

<!-- test: screenshots -->

- <https://ui.demo.test/> as `ifdd-demo`; the password is in `.env`:
  `grep '^IFDD_META_DEMO_PASSWORD=' "$IFDD_INST/.env"`
- <https://ts.demo.test/> (Grafana), same user.
- <https://wf.demo.test/> (Kestra) asks twice: first Keycloak, as `ifdd-demo`
  (login gate of the proxy); then Kestra's own login form, **not** as
  `ifdd-demo` but as `admin@example.org` (`IFDD_WF_ADMIN_USER`) with
  `IFDD_WF_ADMIN_PASSWORD`:
  `grep '^IFDD_WF_ADMIN_' "$IFDD_RUN/work/wf/.env"`
- <https://id.demo.test/admin/> (Keycloak admin console): user and password are
  `IFDD_KEYCLOAK_ADMIN_USER` and `IFDD_KEYCLOAK_ADMIN_PASSWORD` in
  `$IFDD_RUN/work/keycloak/.env`.

Browsers read the trust store when they start; restart them after `local-setup`.
Firefox and Chromium on Linux keep their own store: import
`$IFDD_RUN/work/proxy/certs/ca.crt` there.

**What to expect** once everything runs (pictures of level 3 of the test;
click for full size):

| What | Picture |
|---|---|
| ui: the dashboard with the version of be | <a href="docs/screenshots/ui-dashboard.png"><img src="docs/screenshots/ui-dashboard.png" width="360" alt="ui dashboard with the aspects and the versions of ui and be"></a> |
| ui: products of the fake energy grid | <a href="docs/screenshots/ui-products.png"><img src="docs/screenshots/ui-products.png" width="360" alt="ui list of products of the demo grid"></a> |
| Grafana: objects with time series | <a href="docs/screenshots/grafana-overview.png"><img src="docs/screenshots/grafana-overview.png" width="360" alt="Grafana dashboard IFDD series overview with one row per object"></a> |
| Grafana: temperature and humidity of one object | <a href="docs/screenshots/grafana-object.png"><img src="docs/screenshots/grafana-object.png" width="360" alt="Grafana dashboard IFDD object with the curves of one object"></a> |

## 6. Users and rights

A user reads or writes nodes through a group (`ifdd_nodes_readers`,
`ifdd_nodes_writers`, `ifdd_nodes_privileged`) and sees only the contexts of
its context groups (`ctx_<pattern>`). The realm has the group of the context
root, `ctx_ifdd.de`. The password goes into a new file (mode 0600) and is never
shown:

<!-- test: full -->
```bash
cd "$IFDD_INST"
ifdd-meta keycloak add-user jane --group ifdd_nodes_readers --group ctx_ifdd.de \
    --grafana-role viewer --password-file "$IFDD_RUN/jane.password" --temporary
ifdd-meta keycloak add-context-group grid.example.ifdd.de
ifdd-meta keycloak add-user john --group ifdd_nodes_writers --group ctx_grid.example.ifdd.de \
    --password-file "$IFDD_RUN/john.password"
```

More: [add a user](https://github.com/ifdd-de/meta/blob/main/README.md#add-a-user),
[add a group for a context pattern](https://github.com/ifdd-de/meta/blob/main/README.md#add-a-group-for-a-context-pattern),
[service clients](https://github.com/ifdd-de/meta/blob/main/README.md#add-a-service-client),
[the realm](https://github.com/ifdd-de/keycloak/blob/main/README.md).

## 7. Daily use

In a new terminal, set the paths of step 4 again (or put them into
`~/.bashrc`), then:

<!-- test: run -->
```bash
source "$IFDD_META/.venv/bin/activate"
cd "$IFDD_INST"
```

Stop and start; the data stays in the Docker volumes:

<!-- test: full -->
```bash
ifdd-meta down
ifdd-meta up
```

Logs of the commands are in `$IFDD_RUN/work/logs` (mode 0600; they can hold
secrets), the logs of the containers come with `ifdd-meta logs --output <dir>`.

**Update** to a newer release: newest tag of meta, the same reference in the
description, then `update` merges the template changes into the instances
(`cruft update`). Afterwards `build`, `up` and `test` as in step 4.

<!-- test: run -->
```bash
cd "$IFDD_META"
git fetch --quiet --tags origin
TAG=$(git tag --list 'v*' --sort=-version:refname | head -n 1)
git -c advice.detachedHead=false checkout --quiet "$TAG"
uv sync --quiet --python 3.14
cd "$IFDD_INST"
sed -i "s/^  ref: .*/  ref: $TAG/" installation.yaml
ifdd-meta compile installation.yaml
ifdd-meta update --check
ifdd-meta update
```

A description from before 26.12.14 (services in one line, `wf_git`) stops
`compile`; the message names every place to change and what to write there.

**Remove everything:** first the lines of `/etc/hosts` and the CA (they need
the CA file), then containers, volumes, networks and instances. `down --purge`
keeps the Keycloak dumps in `$IFDD_RUN/state`; `rm -rf "$IFDD_RUN"` removes
those too.

<!-- test: full -->
```bash
cd "$IFDD_INST"
ifdd-meta local-setup --remove | grep -v '^#' | bash -e
ifdd-meta down --purge
```

## 8. Read on

| Topic | Where |
|---|---|
| all commands of `ifdd-meta` | [meta README](https://github.com/ifdd-de/meta/blob/main/README.md) |
| design of the installation tool | [design](https://github.com/ifdd-de/meta/blob/main/docs/design.md) |
| several servers, stages | [multi-server](https://github.com/ifdd-de/meta/blob/main/docs/multi-server.md) |
| public server, Let's Encrypt | [demo server](https://github.com/ifdd-de/meta/blob/main/docs/demo-server.md) |
| macOS | [Colima guide](https://github.com/ifdd-de/meta/blob/main/docs/local-macos-colima.md) |
| one service in detail | the README of its repository (table in step 2) |
| names and namespaces | [concept 02](docs/concepts/02-namespace.md), [ADR 0002](docs/decisions/0002-reserve-example-ifdd-de.md) |
| all repositories and packages | [ifdd.de](https://ifdd.de) |

## Honesty notes

The test has three levels; level 1 runs on every pull request, level 2 as well,
level 3 by hand and once a week ([workflow](.github/workflows/readme-1st.yml)):

1. without network: the shell blocks of both languages are identical, every
   block is marked, `bash -n` accepts it, the relative links exist;
2. without Docker: every block marked `run` runs in a fresh home directory
   (clone, `compile`, `config check`, `create`, `local-setup`, `update`), and
   the links into `ifdd-de` repositories point to existing files and headings;
3. with Docker and `sudo`: every block marked `run` or `full`.

- Tested before the release 26.12.11 was tagged: levels 1 and 2 against local
  copies of the release state (all templates and meta tagged `v26.12.11` in the
  copies), on Ubuntu with uv 0.11.32, Python 3.14.6 for meta, git 2.43.
- Tested on GitHub (`ubuntu-latest`, 2026-12-12, meta and templates
  `v26.12.11`): levels 1 and 2 on the pull request and on `main`, level 3 run
  by hand; level 3 ran every block in 9 minutes, the job took 11.
- The pictures of step 5 come from level 3 (`tests/screenshots.py`, the
  artifact `screenshots` of the workflow) and are copied into
  `docs/screenshots/` by hand.
- Not tested: Debian, Docker from the packages of a distribution, the browser
  logins of step 5.
