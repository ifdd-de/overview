# IFDD — zuerst lesen

Deutsch · [English](README_1st_en.md)

Diese Seite führt von einer leeren Linux-Maschine zu einer laufenden
IFDD-Installation auf dieser Maschine und gibt einen ersten Überblick über das
System. Jeder Shell-Block lässt sich so kopieren, wie er ist. Der Test
[`tests/test_readme_1st.py`](tests/test_readme_1st.py) führt diese Blöcke aus
(siehe [Hinweise zur Prüfung](#hinweise-zur-prüfung)).

## 1. IFDD in drei Sätzen

- **Domänen behalten ihre Daten.** Jede Domäne veröffentlicht ihre Datensätze
  von ihrem eigenen Endpunkt.
- **Ein gemeinsames Schema ersetzt ein gemeinsames System.** Datensätze werden
  gegen veröffentlichte JSON-LD-Kontexte und Vokabulare geprüft.
- **Identität ist vom Ort getrennt.** Bezeichner bleiben dauerhaft, Hosts dürfen
  sich ändern.

Mehr: [die Idee](README.md), [ein kurzer Gang durch IFDD](docs/concepts/00-introduction.md)
(beides englisch).

## 2. Das System im Überblick

![Sechs Gruppen von Repositories: Konzept, Templates, Modell, Laufzeitpakete, Installationswerkzeug, Werkzeuge](docs/concepts/diagrams/03-1-groups.svg)

Jeder Dienst ist eine Instanz eines cookiecutter-Templates. Das Werkzeug
`ifdd-meta` (Repository [`meta`](https://github.com/ifdd-de/meta)) erzeugt die
Instanzen, baut und startet sie und testet sie. Auf einer Maschine mit dem
Host-Suffix `demo.test` dieser Anleitung:

| Dienst | Repository | Adresse | Zweck |
|---|---|---|---|
| proxy | [`proxy`](https://github.com/ifdd-de/proxy) | Ports 80, 443 | Traefik vor allen Diensten, Login-Schranke für wf |
| keycloak | [`keycloak`](https://github.com/ifdd-de/keycloak) | `https://id.demo.test/` | Identity Provider: Realm, Rollen, Gruppen |
| be | [`be`](https://github.com/ifdd-de/be) | `https://rest.demo.test/` | JSON-LD-Backend, Rechte je Kontext |
| ui | [`ui`](https://github.com/ifdd-de/ui) | `https://ui.demo.test/` | Web-Oberfläche |
| schema, type, unit | [`schema`](https://github.com/ifdd-de/schema), [`type`](https://github.com/ifdd-de/type), [`unit`](https://github.com/ifdd-de/unit) | `https://schema.demo.test/v1/` … | Kontexte, Vokabulare, Einheiten |
| model | [`model`](https://github.com/ifdd-de/model) | `https://model.demo.test/v1/` | LinkML-Quellen des Modells (Prototyp) |
| ct | [`ct`](https://github.com/ifdd-de/ct) | — | Kommandozeilen-Pipelines über JSON-LD-Datensätze, Demodaten |
| ts | [`ts`](https://github.com/ifdd-de/ts) | `https://ts.demo.test/` | Zeitreihen: VictoriaMetrics und Grafana |
| ts-api | [`ts-api`](https://github.com/ifdd-de/ts-api) | `https://ts.demo.test/tsapi/` | REST-Schnittstelle der Zeitreihen |
| wf | [`wf`](https://github.com/ifdd-de/wf) | `https://wf.demo.test/` | Workflows (Kestra), Flows in Git (`https://git.demo.test/`) |
| lab | [`lab`](https://github.com/ifdd-de/lab) | nicht in dieser Anleitung | Notebooks (JupyterHub), optional |

Wie die Repositories zusammenhängen:
[Konzept 03](docs/concepts/03-repositories.md) (englisch).

## 3. Voraussetzungen

- Linux (Debian oder Ubuntu) auf x86_64. Der öffentliche Demo-Server, auf dem
  dieselben Dienste laufen, ist mit 16 GB Arbeitsspeicher und 50 GB Platte
  bemessen ([Demo-Server](https://github.com/ifdd-de/meta/blob/main/docs/demo-server.md#requirements)).
- Docker Engine mit dem Compose-Plugin aus
  [Dockers eigenem Repository](https://docs.docker.com/engine/install/), und Dein
  Benutzer in der Gruppe `docker` (danach neu anmelden). Diese Gruppe ist auf
  der Maschine gleichbedeutend mit root.
- `git`, `curl` und ein normaler Benutzer: `ifdd-meta create` verweigert root.
- `sudo` für zwei Zeilen in Schritt 4 (`/etc/hosts`, Zertifikatsspeicher).

Auf macOS gilt stattdessen [die Colima-Anleitung](https://github.com/ifdd-de/meta/blob/main/docs/local-macos-colima.md).
Für einen öffentlichen Server mit Let's Encrypt siehe
[den Demo-Server](https://github.com/ifdd-de/meta/blob/main/docs/demo-server.md),
für mehrere Server [multi-server](https://github.com/ifdd-de/meta/blob/main/docs/multi-server.md)
(alle englisch).

<!-- test: full -->
```bash
docker version --format '{{.Server.Version}}'
docker compose version
```

## 4. Installieren

Die Blöcke nacheinander im selben Terminal ausführen: Spätere Blöcke nutzen die
Variablen der früheren. Die Pfade sind Beispiele.

**Pfade und Git-Identität.** Jede Instanz wird ein lokales Git-Repository, Git
braucht also einen Namen und eine E-Mail-Adresse (hier nur gesetzt, wenn sie
fehlen):

<!-- test: run -->
```bash
export IFDD_META="$HOME/ifdd/meta"
export IFDD_INST="$HOME/ifdd/installation"
export IFDD_RUN="$HOME/ifdd/run"
git config --global user.name >/dev/null || git config --global user.name "Your Name"
git config --global user.email >/dev/null || git config --global user.email "you@example.org"
```

**uv** ([Doku](https://docs.astral.sh/uv/)), nur wenn es fehlt:

<!-- test: run -->
```bash
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv --version
```

**ifdd-meta** in seinem neuesten Release; alle Templates tragen dieselbe
Release-Nummer:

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

**Die Installation beschreiben.** Alle Dienste außer lab, eine lokale CA für
TLS, kurze Hostnamen unter `demo.test`. `.env` enthält die Pfade dieser
Maschine und später das Passwort des Demo-Benutzers; die Datei kommt nie nach
Git.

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

**Übersetzen, prüfen, erzeugen.** `compile` schreibt die vollständigen
Einstellungen neben die Beschreibung, `create` legt je Dienst eine Instanz in
`$IFDD_RUN/work` an:

<!-- test: run -->
```bash
ifdd-meta compile installation.yaml
ifdd-meta config check
ifdd-meta create
```

**Hostnamen und lokale CA.** `local-setup` gibt die `sudo`-Befehle für
`/etc/hosts` und den Zertifikatsspeicher aus und führt nichts aus. Erst lesen:

<!-- test: run -->
```bash
ifdd-meta local-setup
```

Dann ausführen:

<!-- test: full -->
```bash
ifdd-meta local-setup | grep -v '^#' | bash -e
getent hosts id.demo.test
```

**Bauen und starten.** Der erste `build` lädt und baut mehrere Gigabyte; `up`
startet die Dienste in der richtigen Reihenfolge und wartet, bis jeder gesund
ist:

<!-- test: full -->
```bash
ifdd-meta build
ifdd-meta up
ifdd-meta status
```

**Demodaten und Tests.** `demo load` legt den Benutzer `ifdd-demo` an und lädt
ein erfundenes Energienetz mit Zeitreihen; `test` führt die
Integrationstests aus, die nur lesen:

<!-- test: full -->
```bash
ifdd-meta demo load
ifdd-meta test
```

## 5. Erste Anmeldung

<!-- test: screenshots -->

- <https://ui.demo.test/> als `ifdd-demo`; das Passwort steht in `.env`:
  `grep '^IFDD_META_DEMO_PASSWORD=' "$IFDD_INST/.env"`
- <https://ts.demo.test/> (Grafana), derselbe Benutzer.
- <https://wf.demo.test/> (Kestra) fragt zweimal: zuerst Keycloak, als
  `ifdd-demo` (Login-Sperre des Proxys); danach das eigene Login-Formular von
  Kestra, **nicht** als `ifdd-demo`, sondern als `admin@example.org`
  (`IFDD_WF_ADMIN_USER`) mit `IFDD_WF_ADMIN_PASSWORD`:
  `grep '^IFDD_WF_ADMIN_' "$IFDD_RUN/work/wf/.env"`
- <https://id.demo.test/admin/> (Admin-Konsole von Keycloak): Benutzer und
  Passwort sind `IFDD_KEYCLOAK_ADMIN_USER` und `IFDD_KEYCLOAK_ADMIN_PASSWORD` in
  `$IFDD_RUN/work/keycloak/.env`.

Browser lesen den Zertifikatsspeicher beim Start; nach `local-setup` neu
starten. Firefox und Chromium haben unter Linux einen eigenen Speicher:
`$IFDD_RUN/work/proxy/certs/ca.crt` dort importieren.

**Das erwartet Dich**, wenn alles läuft (Bilder aus Stufe 3 des Tests;
Klick zeigt die volle Größe):

| Was | Bild |
|---|---|
| ui: Dashboard mit der Version von be | <a href="docs/screenshots/ui-dashboard.png"><img src="docs/screenshots/ui-dashboard.png" width="360" alt="ui-Dashboard mit den Aspekten und den Versionen von ui und be"></a> |
| ui: Produkte des erfundenen Energienetzes | <a href="docs/screenshots/ui-products.png"><img src="docs/screenshots/ui-products.png" width="360" alt="ui-Liste der Produkte des Demonetzes"></a> |
| Grafana: Objekte mit Zeitreihen | <a href="docs/screenshots/grafana-overview.png"><img src="docs/screenshots/grafana-overview.png" width="360" alt="Grafana-Dashboard IFDD series overview mit einer Zeile je Objekt"></a> |
| Grafana: Temperatur und Luftfeuchte eines Objekts | <a href="docs/screenshots/grafana-object.png"><img src="docs/screenshots/grafana-object.png" width="360" alt="Grafana-Dashboard IFDD object mit den Kurven eines Objekts"></a> |

## 6. Benutzer und Rechte

Ein Benutzer liest oder schreibt Knoten über eine Gruppe (`ifdd_nodes_readers`,
`ifdd_nodes_writers`, `ifdd_nodes_privileged`) und sieht nur die Kontexte
seiner Kontextgruppen (`ctx_<muster>`). Der Realm hat die Gruppe der
Kontextwurzel, `ctx_ifdd.de`. Das Passwort landet in einer neuen Datei
(Modus 0600) und wird nie angezeigt:

<!-- test: full -->
```bash
cd "$IFDD_INST"
ifdd-meta keycloak add-user jane --group ifdd_nodes_readers --group ctx_ifdd.de \
    --grafana-role viewer --password-file "$IFDD_RUN/jane.password" --temporary
ifdd-meta keycloak add-context-group grid.example.ifdd.de
ifdd-meta keycloak add-user john --group ifdd_nodes_writers --group ctx_grid.example.ifdd.de \
    --password-file "$IFDD_RUN/john.password"
```

Mehr (englisch): [Benutzer anlegen](https://github.com/ifdd-de/meta/blob/main/README.md#add-a-user),
[Gruppe für ein Kontextmuster](https://github.com/ifdd-de/meta/blob/main/README.md#add-a-group-for-a-context-pattern),
[Dienst-Clients](https://github.com/ifdd-de/meta/blob/main/README.md#add-a-service-client),
[der Realm](https://github.com/ifdd-de/keycloak/blob/main/README.md).

## 7. Im Alltag

In einem neuen Terminal die Pfade aus Schritt 4 wieder setzen (oder in
`~/.bashrc` eintragen), dann:

<!-- test: run -->
```bash
source "$IFDD_META/.venv/bin/activate"
cd "$IFDD_INST"
```

Stoppen und starten; die Daten bleiben in den Docker-Volumes:

<!-- test: full -->
```bash
ifdd-meta down
ifdd-meta up
```

Die Logs der Befehle liegen in `$IFDD_RUN/work/logs` (Modus 0600; sie können
Secrets enthalten), die Logs der Container holt `ifdd-meta logs --output <verzeichnis>`.

**Aktualisieren** auf ein neueres Release: neuester Tag von meta, dieselbe
Referenz in der Beschreibung, dann führt `update` die Template-Änderungen in
die Instanzen ein (`cruft update`). Danach `build`, `up` und `test` wie in
Schritt 4.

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

Eine Beschreibung von vor 26.12.14 (Dienste in einer Zeile, `wf_git`) hält
`compile` an; die Meldung nennt jede Stelle und was dort stehen muss.

**Alles entfernen:** erst die Zeilen in `/etc/hosts` und die CA (dafür wird die
CA-Datei gebraucht), dann Container, Volumes, Netze und Instanzen.
`down --purge` behält die Keycloak-Dumps in `$IFDD_RUN/state`;
`rm -rf "$IFDD_RUN"` entfernt auch diese.

<!-- test: full -->
```bash
cd "$IFDD_INST"
ifdd-meta local-setup --remove | grep -v '^#' | bash -e
ifdd-meta down --purge
```

## 8. Weiterlesen

Alle verlinkten Dokumente sind englisch.

| Thema | Wo |
|---|---|
| alle Befehle von `ifdd-meta` | [meta-README](https://github.com/ifdd-de/meta/blob/main/README.md) |
| Entwurf des Installationswerkzeugs | [design](https://github.com/ifdd-de/meta/blob/main/docs/design.md) |
| mehrere Server, Stages | [multi-server](https://github.com/ifdd-de/meta/blob/main/docs/multi-server.md) |
| öffentlicher Server, Let's Encrypt | [Demo-Server](https://github.com/ifdd-de/meta/blob/main/docs/demo-server.md) |
| macOS | [Colima-Anleitung](https://github.com/ifdd-de/meta/blob/main/docs/local-macos-colima.md) |
| ein Dienst im Detail | das README seines Repositorys (Tabelle in Schritt 2) |
| Namen und Namensräume | [Konzept 02](docs/concepts/02-namespace.md), [ADR 0002](docs/decisions/0002-reserve-example-ifdd-de.md) |
| alle Repositories und Pakete | [ifdd.de](https://ifdd.de) |

## Hinweise zur Prüfung

Der Test hat drei Stufen; Stufe 1 und 2 laufen bei jedem Pull Request, Stufe 3
von Hand und einmal pro Woche ([Workflow](.github/workflows/readme-1st.yml)):

1. ohne Netz: Die Shell-Blöcke beider Sprachen sind gleich, jeder Block ist
   markiert, `bash -n` nimmt ihn an, die relativen Links existieren;
2. ohne Docker: Jeder mit `run` markierte Block läuft in einem frischen
   Home-Verzeichnis (Klonen, `compile`, `config check`, `create`,
   `local-setup`, `update`), und die Links in `ifdd-de`-Repositories zeigen auf
   vorhandene Dateien und Überschriften;
3. mit Docker und `sudo`: jeder mit `run` oder `full` markierte Block.

- Geprüft, bevor das Release 26.12.11 getaggt war: Stufe 1 und 2 gegen lokale
  Kopien des Release-Stands (alle Templates und meta in den Kopien mit
  `v26.12.11` getaggt), unter Ubuntu mit uv 0.11.32, Python 3.14.6 für meta,
  git 2.43.
- Geprüft auf GitHub (`ubuntu-latest`, 2026-12-12, meta und Templates
  `v26.12.11`): Stufe 1 und 2 im Pull Request und auf `main`, Stufe 3 von Hand
  gestartet; Stufe 3 hat alle Blöcke in 9 Minuten ausgeführt, der Job dauerte 11.
- Die Bilder in Schritt 5 stammen aus Stufe 3 (`tests/screenshots.py`, das
  Artefakt `screenshots` des Workflows) und kommen von Hand nach
  `docs/screenshots/`.
- Nicht geprüft: Debian, Docker aus den Paketen einer Distribution, die
  Anmeldungen im Browser aus Schritt 5.
