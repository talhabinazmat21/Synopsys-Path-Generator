#!/usr/bin/env python3
"""Generate paths.sh for Synopsys tools installed under ./installs."""

import os
import re
from datetime import date

INSTALLS_DIR = "installs"
OUTPUT_FILE = "paths.sh"
VERSION_PATTERN = re.compile(r"^([A-Z]-\d{4}\.\d{2}|\d{4}\.\d{2})")


def find_version_dirs(tool_path):
    """Find version subdirectories inside a tool directory."""
    versions = []
    for entry in sorted(os.listdir(tool_path)):
        if os.path.isdir(os.path.join(tool_path, entry)) and VERSION_PATTERN.match(entry):
            versions.append(entry)
    return versions


def make_var_name(dirname):
    """Convert a tool directory name to a shell variable name."""
    name = dirname.upper()
    if name[0].isdigit():
        name = "_" + name
    return name + "_HOME"


def main():
    base = os.path.abspath(INSTALLS_DIR)
    if not os.path.isdir(base):
        print(f"Error: '{INSTALLS_DIR}' directory not found.")
        print("Run this script from the synopsys folder.")
        return 1

    tools = []
    for entry in sorted(os.listdir(base)):
        tool_path = os.path.join(base, entry)
        if not os.path.isdir(tool_path):
            continue
        versions = find_version_dirs(tool_path)
        if not versions:
            continue
        # Use the latest version (last alphabetically)
        tools.append((entry, versions[-1]))

    with open(OUTPUT_FILE, "w") as f:
        f.write("#!/bin/bash\n")
        f.write("# Synopsys Tools Environment Setup\n")
        f.write(f"# Updated for installations in {base}\n")
        f.write(f"# Generated: {date.today()}\n\n")
        f.write("# Base installation path\n")
        f.write(f'SYNOPSYS_BASE="{base}"\n\n')

        for dirname, version in tools:
            var = make_var_name(dirname)
            comment = dirname.replace("_", " ").title()
            f.write(f"# {comment}\n")
            f.write(f'export {var}="$SYNOPSYS_BASE/{dirname}/{version}"\n')
            f.write(f'export PATH="$PATH:${var}/bin"\n\n')

        f.write("# Platform\n")
        f.write('export SNPS_PLATFORM="linux64"\n')
        f.write('export ARCH="linux64"\n')

    print(f"Generated {OUTPUT_FILE} with {len(tools)} tools.")
    return 0


if __name__ == "__main__":
    exit(main())
