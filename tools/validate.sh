#!/bin/bash
# Checks every data file against the contract.
cd "$(dirname "$0")/.." || exit 1
exec tools/test.sh validate_only
