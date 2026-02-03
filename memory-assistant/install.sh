#!/bin/bash
# Quick installer for Unix-like systems

cd "$(dirname "$0")"
python3 install.py
exit $?
