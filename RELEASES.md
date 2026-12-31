# Releases

All release rounds of the `ifdd-de` repositories since the first tag, newest
first. Each round has a few lines and the repositories tagged in it; the
details are in the `CHANGELOG.md` of each repository.

- Version scheme: `YY.MM.XY` since 26.11.11, `YY.MM.N` before (see
  [CHANGELOG.md](CHANGELOG.md)).
- Dates are those of the CHANGELOG sections; a tag may follow a day or more
  later. A round without a CHANGELOG section shows the date of its tag.
- Lines marked *(commit history)* are summarised from the commits, because
  the repository has no CHANGELOG entry for that release.
- Not listed: the tools (`tools-*`), which have versions of their own, and
  `website`, which has no tags.

This page is kept by hand: add a section when a release round is tagged.

## 26.12.14 – 2026-12-31

- `meta`: the description of an installation has one block per service with
  everything about it (host, reference, settings); a service that is not named
  is not installed. Examples to copy: `static`, `core`, `timeseries`, `full`.
- `meta`: services can be added to a running installation and removed from it.
  `create` makes what is missing, `update` also takes changed values along.
- `ts`, `wf` and `lab` run without `be`.
- `proxy`: a new certificate from the local CA that is already there.
- Security: Keycloak 26.8.4 (CVE-2026-127227, account takeover with an external
  identity provider), Grafana 13.4.1 (CVE-2026-142621), Traefik v3.8.3 and
  Kestra v2.1.3. `ifdd-meta build` fetches every upstream image again, so the
  glibc fix for CVE-2026-136270 reaches hosts that have older images.
- Packages raised everywhere, among them FastAPI 0.170 in `be-core` and
  `ts-core`, react-admin 5.15.9 in `ui`, JupyterHub 6.3 in `lab`.
- Upgrade: rewrite `installation.yaml`; `ifdd-meta compile` lists every place,
  the table is in the CHANGELOG of `meta`. Running instances keep their values.
- Upgrade of `wf`: dump the database first, and compare your own flows with the
  migration guide of Kestra for 2.1.

Tagged: `be`, `be-core`, `ct`, `keycloak`, `lab`, `meta`, `model`,
`overview`, `proxy`, `schema`, `ts`, `ts-api`, `ts-core`, `type`, `ui`,
`unit`, `wf`.

## 26.12.13 – 2026-12-31

- `be-core`: a write is committed before the answer is sent; lists filter by
  any field; PUT and PATCH can be bound to a condition (`expect`,
  `If-None-Match: *`); a document can be erased with its history.
- Several backends: `ui` links to objects of other backends and shows their
  names (`POST /names` of `be-core`), with roles of their own in `keycloak`.
- `ui`: no flicker when the token is renewed, sign-in returns to the page it
  started from, aspects of your own without code changes, formatted text,
  and groups of terms in a section of their own (`model` and `type` put
  origin and history there).
- Several installations on one Docker host: `prefix`, `hosts.port` and
  `hosts.http_port` in `meta`, with the variables for them in `proxy`.
- `be` can report every request with person and client to an OpenTelemetry
  collector; off by default.
- `keycloak`: the account console works, and the backup waits for the
  database.
- Upgrade: add the new settings of `be` to its `.env` (`ifdd-meta update`
  names them); in a realm that is already imported, create the two new roles
  and assign the scopes of `account-console` by hand.

Tagged: `be`, `be-core`, `ct`, `keycloak`, `lab`, `meta`, `model`,
`overview`, `proxy`, `schema`, `ts`, `ts-api`, `ts-core`, `type`, `ui`,
`unit`, `wf`.

## 26.12.12 – 2026-12-13

- Units with conversions: `model`, `unit` and `type` describe units and
  quantity kinds with their QUDT matches and the conversion to the SI unit;
  the bounds of a property name their unit (`qudt:hasUnit`). `ts-core`
  converts a sample into the unit of the bounds through the unit service.
- Views of an object: concept 00 describes function, product and location;
  `model`, `schema` and `type` add `model_name`, zones (`inZone`, `zoneHas`)
  and the descriptions of rated and required values.
- `ui` shows embedded objects by type (quantity value, GIS reference, point
  geometry, otherwise compact JSON) and takes the unit from `qudt:hasUnit`;
  `ct` writes it that way.
- TLS: `proxy` fixes TLS 1.3, keeps the hybrid post-quantum key exchange
  `X25519MLKEM768` and checks it in its smoke test; the local CA uses P-384.
  ADR 0004 in `overview` covers post-quantum cryptography.
- `be-core` declares only what it imports (Authlib and rdflib removed).
  `overview` shows screenshots in the quick start, taken by its own test.
- Upgrade: `ts-api` needs the new shared `ifdd_unit_url` and a `unit`
  instance; instances of `unit` add the conversions to their own units;
  `proxy` instances with TLS 1.2 speak only TLS 1.3.

Tagged: `be`, `be-core`, `ct`, `keycloak`, `lab`, `meta`, `model`,
`overview`, `proxy`, `schema`, `ts`, `ts-api`, `ts-core`, `type`, `ui`,
`unit`, `wf`.

## 26.12.11 – 2026-12-11

- Role names come from shared variables: `keycloak` creates the roles that
  `be` checks (`ifdd_be_role_*`), and `ui` reads its role names from the same
  variables. Before, renamed roles led to 403 or a `ui` without aspects.
- Context groups are named `ctx_<pattern>`; `meta` adds further ones with
  `ifdd-meta keycloak add-context-group`.
- Upstream images: Traefik v3.8.2, nginx 1.30.9, Grafana 13.4.0,
  VictoriaMetrics v1.158.0, Kestra v2.0.15, Docker-in-Docker 29.10.2,
  minimal-notebook 2026-12-07 (Python 3.14); FastAPI 0.167 in `be-core` and
  `ts-core`.
- CI measures the test coverage: `be-core` at least 93 %, `ts-core` 95 %,
  `meta` 90 %.
- `overview`: README_1st (English, German), an installation on one Linux
  machine in copyable shell blocks, run by its tests.
- `ts` was tagged again on 2026-12-12 with a fix of the Grafana tables
  ("No data").

Tagged: `be`, `be-core`, `ct`, `keycloak`, `lab`, `meta`, `model`,
`overview`, `proxy`, `schema`, `ts`, `ts-api`, `ts-core`, `type`, `ui`,
`unit`, `wf`.

## 26.11.11 – 2026-11-24

- Templates, runtime packages and `meta` carry one version; the scheme
  `YY.MM.XY` starts here.
- Upstream images: nginx 1.30.8 from `nginx/nginx-unprivileged` (`nginxinc`
  gets no newer releases), Traefik v3.8.0, oauth2-proxy v7.15.6, Keycloak
  26.8.2, Grafana 13.3.1, VictoriaMetrics v1.157.0, Kestra v2.0.12; `ct` and
  the runner of `wf` on Python 3.15.
- Keycloak 26.8.2 accepts admin API tokens only with the scope
  `kc-admin-api`; the user admin client of `keycloak` gets it.
- `model` serves its LinkML sources as a web service (first tagged as
  26.11.6).
- `meta`: installations on several servers (services per host, external
  services, `ca_certs`, private `files:`, further realms), stage examples
  prod, int and dev, `protected: true`.
- CI: GitHub Actions pinned to commit SHAs, also in the workflows of the
  instances.

Tagged: `be`, `be-core`, `ct`, `keycloak`, `lab`, `meta`, `model`, `proxy`,
`schema`, `ts`, `ts-api`, `ts-core`, `type`, `ui`, `unit`, `wf`.

## 26.11.6 – 2026-11-23

- `model` as a web service: the instance serves its LinkML sources read-only
  below `/v1/`, like `schema`, `type` and `unit` *(commit history; described
  in the `model` CHANGELOG under 26.11.11)*.

Tagged: `model`.

## 26.11.5 – 2026-11-23

- `meta`: the cron script of the demo server finds `uv` and writes its
  private env file with mode 0600.
- `meta`: `create` with Let's Encrypt empties `IFDD_CT_CA_BUNDLE`; before,
  `ct` failed every HTTPS call.

Tagged: `meta`.

## 26.11.4 – 2026-11-22

- `ifdd-meta rebuild`: purge, create, build and start an installation, then
  optionally load the demo data and run the integration tests; writes a
  status file.
- `docs/demo-server.md`: the demo on its own server, rebuilt once a week
  from the newest release.

Tagged: `meta`.

## 26.11.3 – 2026-11-21

- New template `lab`: JupyterHub behind the proxy with login through
  Keycloak; notebooks call IFDD services with the rights of the person
  logged in. Internet access is a switch, off by default.
- `keycloak`: optional client and groups for `lab`, session times per
  client. `proxy`: further Docker networks (`ifdd_proxy_extra_networks`).
- First release of `meta` (`ifdd-meta`): compiles a short description into
  the variables, creates the instances with cruft, builds, starts and
  updates them, loads demo data, runs integration and browser tests, and
  manages Keycloak users and clients.
- CI: GitHub Actions pinned to commit SHAs in these four repositories.

Tagged: `keycloak`, `lab`, `meta`, `proxy`.

## 26.11.2 – 2026-11-18

- Fixes found by the integration run of `meta`: `keycloak` accepts an empty
  `ifdd_keycloak_proxy_gate_hosts` (installation without `wf`); `proxy` and
  `wf` document that Java sends no server name for host names without a
  dot; `ui` shows a hint to a signed-in user without a read role.
- `be` and `ts-api`: instance version 26.11.2; the documentation says that
  the runtime packages are on PyPI.
- `wf`: disk space in the prerequisites.
- `overview`: the diagram check compares the decoded PlantUML source of
  every SVG *(commit history)*.

Tagged: `be`, `keycloak`, `overview`, `proxy`, `ts-api`, `ui`, `wf`.

## 26.11.1 – 2026-11-14

- New template `model` (prototype): LinkML sources of the example
  namespaces generate the JSON-LD contexts, vocabularies and units for
  `schema`, `type` and `unit`.
- Several servers: setup pages and fixtures for installations on several
  servers; `keycloak` gives further realms secrets of their own; `proxy`
  and `wf` share the name of the oauth2-proxy service, which ends a login
  loop.
- `ts`: VictoriaMetrics runs as a host user in production instead of root.
- Documentation: diagrams in PlantUML instead of Mermaid; READMEs with a
  section on the use of large language models and without test reports.
  `be-core` and `ts-core` show maintainers and project URLs on PyPI.
- `overview`: page on how the repositories fit together, diagrams in
  PlantUML, ADR 0002 (`example.ifdd.de`) and ADR 0003 (LinkML as the source
  of the model) *(commit history)*.

Tagged: `be`, `be-core`, `ct`, `keycloak`, `model`, `overview`, `proxy`,
`schema`, `ts`, `ts-api`, `ts-core`, `type`, `ui`, `unit`, `wf`.

## 26.10.3 – 2026-10-30

- FastAPI 0.162 in `be-core` and `ts-core`; lower bounds of the
  dependencies raised to the current releases.
- Upstream images: Keycloak 26.8.1, Traefik v3.7.16, Grafana 13.3.0,
  VictoriaMetrics v1.155.0, Kestra v2.0.8, nginx 1.30.6; Node 26 for `ui`.
- Traefik names follow the project slug in `be` and `proxy`, and `be` takes
  the proxy network from the shared `ifdd_proxy_network`.
- `keycloak`: scheduled backups of its database.
- Time series example: the namespace `climate.ops.example.ifdd.de` in
  `type`, the units °C and %RH in `unit`, and `ct` plugins that generate
  samples and write them to `ts-api`.
- `ui`: further CA certificates for the image build, e.g. behind a
  TLS-intercepting web proxy. `overview`: pins of the logo generator
  *(commit history)*.

Tagged: `be`, `be-core`, `ct`, `keycloak`, `overview`, `proxy`, `schema`,
`ts`, `ts-api`, `ts-core`, `type`, `ui`, `unit`, `wf`.

## 26.10.2 – 2026-10-14 to 2026-10-23

- `be-core`: its own API documentation pages, without CDN or inline script;
  `/whoami` replaces `/private` (incompatible).
- First version of the time series API: `ts-core` on VictoriaMetrics, with
  every sample checked against the vocabulary of its property, and the
  template `ts-api`.
- Templates: the documentation of the instances in English and German as
  Sphinx sources, checked in CI.
- `type` and `unit`: one vocabulary document per namespace; `schema`: two
  example domain contexts. `be` runs as an unprivileged user.

Tagged: `be-core`, `ts-core`. The other repositories describe 26.10.2 in
their CHANGELOGs but have no tag of it.
