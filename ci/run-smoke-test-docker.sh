#!/bin/bash
# Docker-based local runner for ShakeTune full smoke test (CI-equivalent)
# Usage: ./ci/run-smoke-test-docker.sh
# Runs the full smoke test suite in a disposable container, matching GitHub CI.

set -euo pipefail

# Set project root (assume script is in project root or adjust as needed)
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Use Ubuntu as base (matches CI)
IMAGE="ubuntu:24.04"

# Name for the container
CONTAINER_NAME="shaketune-smoke-test-$(date +%s)"

docker run --rm -it \
  --name "$CONTAINER_NAME" \
  -v "$PROJECT_ROOT:/workspace" \
  -w /workspace \
  $IMAGE bash -c '
    set -euo pipefail
    export DEBIAN_FRONTEND=noninteractive
    apt-get update
    apt-get install -y python3 python3-pip python3-venv make gcc-avr avr-libc git

    # Clone/copy Klipper if not present (assume workspace has both klipper and klippain-shaketune)
    if [ ! -d klipper ]; then
      echo "Error: klipper directory not found in workspace."
      exit 1
    fi
    if [ ! -d klippain-shaketune ]; then
      echo "Error: klippain-shaketune directory not found in workspace."
      exit 1
    fi

    # Build klipper MCU dictionary
    pushd klipper
    cp ../klippain-shaketune/ci/smoke-test/klipper-smoketest.kconfig .config
    make olddefconfig
    make out/compile_time_request.o
    popd

    # Setup Python venv and install requirements
    python3 -m venv klippy-env
    ./klippy-env/bin/python -m pip install --upgrade pip
    ./klippy-env/bin/python -m pip install -r klipper/scripts/klippy-requirements.txt
    ./klippy-env/bin/python -m pip install -r klippain-shaketune/requirements.txt

    # Symlink shaketune into klipper extras
    ln -sf $PWD/klippain-shaketune/shaketune $PWD/klipper/klippy/extras/shaketune

    # Run ShakeTune unit tests
    pushd klippain-shaketune
    ../klippy-env/bin/python -m unittest \
      tests.test_accelerometer \
      tests.test_shaper_computation \
      tests.test_signal_aggregation
    popd

    # Klipper import test
    ./klippy-env/bin/python klipper/klippy/klippy.py --import-test

    # Build dicts dir and copy MCU dict
    mkdir -p dicts
    cp klipper/out/klipper.dict dicts/atmega2560.dict

    # Run integrated smoke test (must run from klipper dir for relative paths)
    pushd klipper
    ../klippy-env/bin/python scripts/test_klippy.py -d ../dicts ../klippain-shaketune/ci/smoke-test/klippy-tests/simple.test
    popd
  '
