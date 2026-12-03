# Quick start

Fixtures mode, from a fresh clone to a green `make test`. Python 3.12 or newer. No AWS account and no credentials.

```bash
git clone https://github.com/ajwill85/soc1-itgc-evidence-aws.git
cd soc1-itgc-evidence-aws
python3 --version
make setup
make validate
make test
```

`make setup` creates `.venv` and installs the package with dev extras (`pip install -e ".[dev]"`). `make validate` checks every file in `controls/*.yaml` against `controls/schema/control-objective.schema.json`. `make test` runs pytest.

When the scaffold is healthy, `make validate` and `make test` exit 0. That means the schema, CO-02, and the command-line skeleton still hang together. It does not mean a control was tested, and it is not an attestation.

Optional, after setup:

```bash
make lint
make all
```

`make all` runs lint, validate, and test. `itgc run` prints that only fixtures mode is planned. `itgc run --mode live` exits nonzero because live mode is not implemented.

Coaming, Inc. is fictional. See [DISCLAIMER.md](DISCLAIMER.md).
