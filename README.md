# HTML Layout Engine

[![Tests](https://github.com/Ykpern/html-layout-engine/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/html-layout-engine/actions/workflows/tests.yml)

Building a document tree is the first step toward rendering markup. Despite the project name, this prototype concentrates on parsed structure and diagnostics, not pixel layout.

## How it works

The markup parser extracts tags, nesting and text. The independent outline streams start and end events, treats known void tags specially and tracks parent labels, depth, repeated IDs and remaining unclosed tags.

### Streaming document outline

The outline tracks nesting using a stack, handles a limited void-element list and records repeated IDs from start-tag attributes.

```mermaid
flowchart TD
    A["HTML input"] --> B["Stream parser events"]
    B --> C{"Event kind"}
    C -->|Start tag| D["Capture parent and current depth"]
    D --> E{"ID attribute already recorded?"}
    E -->|Yes| F["Add duplicate ID"]
    E -->|No| G["Update ID inventory if present"]
    F --> H{"Void element?"}
    G --> H
    H -->|Yes| B
    H -->|No| I["Push tag onto stack"]
    I --> B
    C -->|End tag| J{"Matching tag in stack?"}
    J -->|Yes| K["Pop matching tag and nested suffix"]
    J -->|No| B
    K --> B
    C -->|End of input| L["Return nodes, max depth and unclosed tags"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/html-layout-engine.git
cd html-layout-engine
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`html` is a supplied markup string.

| Field | Shape in the fixture |
| --- | --- |
| `html` | string |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "html": "<main><div id='a'><b>Hi</b></div><p id='a'>World</p><img></main>"
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `node_count` | Core detected node count | `5` |
| `engineering_analysis.max_depth` | Independent maximum nesting depth | `2` |
| `engineering_analysis.duplicate_ids` | Repeated ID values | `["a"]` |

The `engineering_analysis` section comes from `dom_outline.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add nested tags and duplicate IDs, then fix the duplicate; compare the outline.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`markup_parser.py`](markup_parser.py) | Parse markup tree summary. |
| [`layout_report.py`](layout_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`dom_outline.py`](dom_outline.py) | Build parent and depth outline. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `dom_outline.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_dom_outline.py`](test_dom_outline.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['duplicate_ids'], ['a'])
self.assertEqual(report['max_depth'], 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_markup_parser.py
python test_layout_report.py
python test_server.py
python test_dom_outline.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

CSS cascade, layout, text shaping, painting and browser-grade error recovery are not implemented. This is a structural parsing model.
