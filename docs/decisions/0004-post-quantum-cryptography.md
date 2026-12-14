# 0004 — Post-quantum cryptography

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

Traffic recorded today can be decrypted later, once a quantum computer
breaks the classical key exchange ("harvest now, decrypt later"). Signatures
are less urgent: a forged signature only matters while the key is in use.

- BSI TR-02102-1 (2026-01) allows classical asymmetric schemes alone only
  until the end of 2031, for highly sensitive applications until the end of
  2030, and recommends hybrid schemes (classical and post-quantum combined).
- Chrome announced on 2026-12-03 that it will stop trusting CA keys on P-256
  from 2027-03-15 (as reported, for chains to the Chrome Root Store; the
  policy text was not yet published).

Where cryptography is used in an installation, by priority:

| No. | Place | Kind | Priority | State |
|---|---|---|---|---|
| I1 | clients to the proxy | key exchange | high | hybrid ML-KEM negotiated by Traefik; TLS 1.2 was an option without it |
| I2 | service to service through the proxy (several servers) | key exchange | high | Python and Go clients can offer ML-KEM; Java only from JDK 27 |
| I3 | SSH (administration, synchronisation) | key exchange | high | depends on the OpenSSH versions of the hosts |
| I4 | backups and archives that leave the host | encryption at rest | high | not covered by the templates |
| I5 | local CA of the proxy template | signature, trust anchor | medium | was P-256, valid for 10 years |
| I6 | access tokens (RS256, short-lived) | signature | low | algorithm configurable in be-core |
| I7 | PostgreSQL inside the compose network | key exchange | low while local | no TLS |
| I8 | disk encryption, `.env` | symmetric | – | AES-256 is sufficient |

## Decision

- **TLS (I1):** The proxy speaks TLS 1.3 only. Traefik keeps Go's default
  groups, which offer the hybrid `X25519MLKEM768` and keep classical groups
  for older clients. The proxy template tests the negotiated group and, as a
  counter-check, a Traefik without ML-KEM.
- **SSH (I3):** First check per host which key exchange is negotiated; once
  every connection shows a post-quantum one, the servers allow only
  `mlkem768x25519-sha256` and `sntrup761x25519-sha512`, with console access
  as the way back.
- **Backups (I4):** Whatever leaves the host is encrypted symmetrically with
  AES-256 beforehand, with a key kept off the servers. Asymmetric encryption
  alone (RSA, X25519) is not allowed for backups.
- **Certificates (I5):** The local CA and the default certificate use EC
  P-384 keys and SHA-384 signatures; the CA is valid for 5 years, server
  certificates for 825 days.
- **Databases (I7):** Databases stay in the compose network of their host.
  A database that must be reachable over the network uses TLS 1.3 only with
  `ssl_groups` that include ML-KEM (PostgreSQL 18 or later, OpenSSL 3.5 or
  later).

## Consequences

- Clients without TLS 1.3 can no longer connect to the proxy.
- Traefik warns at every start that a key exchange which is not post-quantum
  may be used, because the classical fallback stays open. Limiting
  `curvePreferences` to hybrid groups would remove the warning and refuse
  every client without ML-KEM; that is left for later.
- Known gaps:
  - Java services before JDK 27 (Keycloak and Kestra at the time of this
    record) open outgoing connections with a classical key exchange. Their
    Java version is checked with every release.
  - Access tokens stay RS256 until the identity provider and the token
    libraries support ML-DSA for JOSE (RFC 9964). Before switching, the
    header and cookie limits of the proxy, the application servers and the
    login gate are tested with the larger tokens.
- A new local CA must be trusted anew in browsers and operating systems;
  existing certificates stay valid until they expire.
- Installations with their own PKI check the key type of their CA and
  intermediate CAs and replace P-256 keys before 2027-03-15.
