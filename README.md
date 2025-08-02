# Data Contract Enforcer

A Python CLI tool for validating data against contracts defined in YAML files.

## Quick Start

### Docker Usage

```bash
# Build the image
docker build -t data-contract-enforcer .

# Run validation
docker run --rm \
  -v $(pwd)/contracts:/app/contracts \
  -v $(pwd)/data:/app/data \
  data-contract-enforcer validate \
  --contract contracts/users.yaml \
  --source data/users.csv
