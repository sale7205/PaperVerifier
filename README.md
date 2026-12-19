![PaperVerifier — Recompute published statistics](docs/banner.svg)

[![Checks](https://github.com/sale7205/PaperVerifier/actions/workflows/test.yml/badge.svg)](https://github.com/sale7205/PaperVerifier/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.12--3.14-376998)
[![MCP](https://img.shields.io/badge/MCP-stdio-246b64)](#codex-and-mcp)
[![MIT](https://img.shields.io/badge/license-MIT-56647a)](LICENSE)

Recalculate reported regression statistics and prediction errors from paired observations. PaperVerifier records the input digest and shows the measured error against each declared tolerance.

[Quickstart](#quickstart) · [Benchmark](#benchmark) · [CLI](#cli) · [Codex and MCP](#codex-and-mcp) · [Source](plugin/engine.py)

## Quickstart

Run the self-contained example on macOS or Linux with Git and either uv or Python 3 with pip and venv.

```sh
git clone https://github.com/sale7205/PaperVerifier.git
cd PaperVerifier
./run benchmark
```

The first run downloads locked dependencies and sets up a local environment. The launcher installs uv locally if needed. The CLI works without a model or API key.

## Benchmark

### Do four different datasets really produce the same line?

The example uses 44 pairs from F. J. Anscombe’s [*Graphs in Statistical Analysis* (1973)](https://doi.org/10.1080/00031305.1973.10478966). The [printed observations](https://www.sjsu.edu/faculty/gerstman/StatPrimer/anscombe1973.pdf) produce slightly different coefficients when recalculated.

| Dataset | Slope | Intercept | R² |
| --- | ---: | ---: | ---: |
| I | 0.500091 | 3.000091 | 0.666542 |
| II | 0.500000 | 3.000909 | 0.666242 |
| III | 0.499727 | 3.002455 | 0.666324 |
| IV | 0.499909 | 3.001727 | 0.666707 |

**24 of 24 checks met their declared tolerances.** Each series contributes its size, two means, slope, intercept and R². A deliberately altered slope of 0.75 failed. The [comparison plan](plugin/examples/plan.json) specifies the project’s own absolute tolerances, including 0.001 for R² and 0.01 for the intercept.

Agreement on these summaries says little about the shapes of the data. Inspect the plots before treating any line as a good model.

[Raw JSON](benchmark.json) · [Reproduce the fixture](plugin/checks.py)

The benchmark checks deterministic behavior. It does not measure model accuracy.

## CLI

```sh
./run plugin/examples/quartet.csv plugin/examples/plan.json
```

For another paper, supply a UTF-8 CSV and a JSON plan with a source and named runs. Each run pairs two columns with a method and claims. A claim has a numeric value and an absolute tolerance. A missing metric fails verification. An optional SHA-256 digest pins the input bytes.

- `ols` accepts x and y, fits an intercept and requires at least three points with nonconstant x and y.
- `prediction` accepts actual and predicted values and reports MAE, RMSE and mean prediction minus actual.

The CLI reports mismatches in the JSON `verified` field. It runs only these built-in calculations. The host agent reads the paper and identifies data and claims. The checks do not establish the validity of the research design.

## Codex and MCP

From the repository root, install the [Codex skill](plugin/skills/paper-verifier/SKILL.md) and its local MCP server together.

```sh
codex plugin marketplace add "$PWD"
codex plugin add paper-verifier@paper-verifier-tools
```

In a new session, try this prompt.

> Use `$paper-verifier` to check the reported coefficients against the CSV. Cite the table and explain each mismatch.

Use `compute_metrics` with numeric pairs and a method, then `verify_claims` with the observed metrics and reported claims.

Other MCP clients can start the server over stdio with this configuration. Replace the path with the absolute location of your checkout.

```json
{
  "mcpServers": {
    "paper-verifier": {
      "command": "/absolute/path/to/PaperVerifier/run",
      "args": [
        "serve"
      ]
    }
  }
}
```

The MCP tools process structured inputs. Use the CLI for local files and the host model for interpretation.

## Development

```sh
./run test
./run benchmark > result.json
diff -u benchmark.json result.json
```

The [test suite](plugin/test_plugin.py) connects a real MCP client over stdio. [CI](.github/workflows/test.yml) also checks that the generated results match the committed benchmark on Linux.
