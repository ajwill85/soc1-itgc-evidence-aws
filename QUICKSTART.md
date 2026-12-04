# Quick start

Fixtures mode, from a fresh clone to a green `make test`. Python 3.12 or newer. No AWS account and no credentials.

```bash
git clone https://github.com/ajwill85/soc1-itgc-evidence-aws.git
cd soc1-itgc-evidence-aws
python3 --version
make setup
make install-opa
make validate
make test
make policy
```

`make setup` creates `.venv` and installs the package with dev extras (`pip install -e ".[dev]"`). `make install-opa` downloads the pinned linux/amd64 OPA binary and checks its SHA-256. `make validate` checks every file in `controls/*.yaml` against `controls/schema/control-objective.schema.json`. `make test` runs pytest. `make policy` runs the Rego gates and evaluates `fixtures/`.

When the scaffold is healthy, `make validate` and `make test` exit 0. That means the schema, CO-02, and the command-line skeleton still hang together. It does not mean a control was tested, and it is not an attestation.

Optional, after setup:

```bash
make lint
make all
```

`make all` runs lint, validate, test, and policy. `itgc run` prints that only fixtures mode is planned. `itgc run --mode live` exits nonzero because live mode is not implemented. `itgc policy` evaluates the synthetic fixtures with OPA. It does not call AWS. A green policy run is not an attestation.

Coaming, Inc. is fictional. See [DISCLAIMER.md](DISCLAIMER.md).
