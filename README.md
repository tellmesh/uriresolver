# uriresolver

URI resolver: YAML targets, uri_aliases, runtime_profile overlay, target selection.

Part of the TellMesh URI ecosystem (extracted from uriresolver). See `uricontrol`.

## Ekosystem TellMesh

Orchestrator: **[urisys](https://github.com/tellmesh/urisys)** · Mapa: **[MESH.md](https://github.com/tellmesh/urisys/blob/main/docs/MESH.md)** · Model: **[ECOSYSTEM.md](https://github.com/tellmesh/urisys/blob/main/docs/ECOSYSTEM.md)**

| Pole | Wartość |
|------|---------|
| **Warstwa** | Intent resolver (GDZIE) |
| **Moduł** | `uri_resolver` |
| **Orchestrator** | [urisys](https://github.com/tellmesh/urisys) |
| **Rola** | Resolver YAML, uri_aliases, target selection |

Runtime edge: **`uri_control.edge`** w pakiecie **`uricontrol`** (legacy PyPI `uricore` / `urisysedge` usunięty 2026-06).
Resolver intencji: **`uriresolver`** (`uri_resolver`) + transport w **`uritransport`**; policy gate: **`uriguard`** (`uri_guard`).

<!-- end-ecosystem -->
