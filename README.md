# HTML Layout Engine

Building a document tree is the first step toward rendering markup. Despite the project name, this prototype concentrates on parsed structure and diagnostics, not pixel layout.

[![Tests](https://github.com/Ykpern/html-layout-engine/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/html-layout-engine/actions/workflows/tests.yml)

## A tree outline is not a browser renderer

The markup parser extracts tags, nesting and text. The independent outline streams start and end events, treats known void tags specially and tracks parent labels, depth, repeated IDs and remaining unclosed tags.

Recognize void tags so they do not leave a fictitious open parent. Depth and parent metadata describe structure without implementing styles, line boxes or the browser's recovery algorithms.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`markup_parser.py`](markup_parser.py) | Parse markup tree summary | `Parser`, `parse` |
| [`layout_report.py`](layout_report.py) | Structural diagnostics (scenario orchestration) | `base_run`, `run` |
| [`dom_outline.py`](dom_outline.py) | Build parent and depth outline | `Outline`, `analyze` |

## Parse five nodes into an outline

The markup includes nested elements, a void image tag and duplicate ID `a`. The parser counts five nodes and the independent outline reaches depth two while recording the repeated identifier.

`html` is a supplied markup string.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "html": "<main><div id='a'><b>Hi</b></div><p id='a'>World</p><img></main>"
}
```

| Measurement | Result | Report field |
| --- | --- | --- |
| Core detected node count | `5` | `node_count` |
| Independent maximum nesting depth | `2` | `engineering_analysis.max_depth` |
| Repeated ID values | `["a"]` | `engineering_analysis.duplicate_ids` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/html-layout-engine.git
cd html-layout-engine
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Add nested tags and duplicate IDs, then fix the duplicate; compare the outline.

## Model assumptions and limits

CSS cascade, layout, text shaping, painting and browser-grade error recovery are not implemented. This is a structural parsing model.

## Algorithm verification

[`test_dom_outline.py`](test_dom_outline.py) checks the sample invariants, including:

```python
self.assertEqual(report['duplicate_ids'], ['a'])
self.assertEqual(report['max_depth'], 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_markup_parser.py
python test_layout_report.py
python test_server.py
python test_dom_outline.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
