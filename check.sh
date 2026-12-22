#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -B -m unittest -v test_floorplan
work=$(mktemp -d "${TMPDIR:-/tmp}/scratchpad.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
iverilog -g2012 -s tb_scratchpad -o "$work/test" scratchpad.sv tb_scratchpad.sv
vvp "$work/test"
for n in 4 8; do
    verilator --lint-only -Wall -GBANKS="$n" scratchpad.sv
    yosys -q -p "read_verilog -sv scratchpad.sv; chparam -set BANKS $n scratchpad;
        hierarchy -top scratchpad; proc; opt; memory -nomap; opt; check -assert;
        select -assert-count $n t:\$mem_v2"
    echo "PASS $n banks, lint and generic memory count"
done
