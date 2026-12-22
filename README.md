# MacroGen SRAM Lab

**Can you fix a floorplan by moving the memory, or do you have to change how it’s built?** Try the same 8 KiB scratchpad twice. Four large banks fit in a compact core. Eight smaller banks fit between narrow routing channels. Both expose the same two ports and the same 2,048 word addresses.

![The open core accepts both organizations. Channels require eight smaller banks, while the compact core fits only the four larger banks.](comparison.svg)

## Try it locally

The floorplan experiment needs only Python 3.10 or newer. Run these commands from the repository root.

```sh
python3 floorplan.py
python3 floorplan.py --case channels --banks 8 --json
python3 floorplan.py --svg my-comparison.svg
python3 -m unittest -v test_floorplan
```

The JSON lists each bank as `[x, y, width, height]`, measured from the bottom left of the core. An empty list means the requested arrangement cannot fit in the two-row template. The SVG command creates a new file and leaves existing files untouched.

To run the RTL simulation, lint and memory checks as well, install Icarus Verilog, Verilator and Yosys, then run `bash check.sh`. No platform kit, external memory model or network connection is needed.

## What changes in the hardware?

[The RTL](scratchpad.sv) has one read/write port with four byte enables and a second read-only port on a shared rising edge. A read captures the bank selector alongside the data so the next address can change without switching the selected result. Each read output holds its last value until another accepted read. Initialize words before reading them. Simultaneous reads of one word are allowed. A read concurrent with a write to the same word falls outside the interface contract.

| Organization | High address bits select | Low bits select | Capacity |
|---|---|---|---|
| Four banks | 2 bits | 512 rows per bank | 4 × 512 × 32 bits |
| Eight banks | 3 bits | 256 rows per bank | 8 × 256 × 32 bits |

For example, word 256 lands in bank 0, row 256 with four banks and bank 1, row 0 with eight. The client still reads word 256. More banks also mean more outputs feeding the return multiplexer.

## What changes on the floorplan?

[The placement script](floorplan.py) uses **synthetic dimensions in grid units**. It places identical banks in two rows with fixed orientation. Each bank has one unit of clearance on all four sides. Reserved channels extend the full height of the core.

| Core | Four banks of 14 × 10 each | Eight banks of 10 × 8 each |
|---|---|---|
| Open, 54 × 26 | Fits | Fits |
| Three reserved channels, 54 × 26 | Too wide for every gap | Fits |
| Compact, 34 × 26 | Fits | Too little area |

The channels leave four gaps exactly 12 units wide. Adding clearance makes a small bank 12 units wide and a large one 16. The compact core has 884 square units, while eight small banks with clearance need 960. These simple bounds explain the failures without an optimizer.

## Reproducible checks

- [Four Python tests](test_floorplan.py) check capacity, slot counts, independent cell-by-cell clearance and diagram reproducibility.
- [The testbench](tb_scratchpad.sv) compares both organizations with a flat array. Each passed **100,352 read comparisons** over all 2,048 words and all 16 byte-enable combinations. The test changes addresses after capture and includes simultaneous reads plus reads during writes to different words.
- [The check script](check.sh) linted both configurations and verified that Yosys retained four and eight generic memories, respectively, before technology mapping.

Tested with Python 3.14.3, Icarus Verilog 13.0, Verilator 5.050 and Yosys 0.68+post. These are directed simulation and geometry results. They establish no silicon area, routed timing, power, manufacturability or formal equivalence.

## How this relates to MacroGen

The broader MacroGen research asks how design tools and agents can generate and integrate memory and mixed-signal macros. That work spans layout geometry, circuit connectivity, electrical simulation and physical integration. This public exercise isolates one decision from the MacroPlace and MacroCompose pilot. Hold the memory contract fixed, change the bank organization and check both behavior and geometric feasibility.

The example uses independently written RTL and abstract rectangles. A physical study would need characterized memory cells, actual pin shapes, routing, timing constraints and extracted parasitics. The lab includes no foundry data or evaluation infrastructure.
