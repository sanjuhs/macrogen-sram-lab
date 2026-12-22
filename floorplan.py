"""Place identical, axis-aligned SRAM banks on a synthetic integer grid."""
import argparse
import json
from pathlib import Path

# Core width, height and reserved full-height x intervals in abstract units.
CORES = {
    "open": (54, 26, ()),
    "channels": (54, 26, ((12, 14), (26, 28), (40, 42))),
    "compact": (34, 26, ()),
}
BANK = {4: (14, 10), 8: (10, 8)}
HALO = 1


def plan(case, banks):
    """Pack fixed-orientation banks in two rows, leaving a halo at every edge."""
    width, height, strips = CORES[case]
    w, h = BANK[banks]
    pitch_x, pitch_y = w + 2 * HALO, h + 2 * HALO
    # All example cores fit two rows for both bank sizes.
    spans = []
    left = 0
    for right, end in (*strips, (width, width)):
        spans.append((left, right - left))
        left = end

    capacity = sum(span // pitch_x for _, span in spans) * 2 if height >= 2 * pitch_y else 0
    positions = []
    if banks <= capacity:
        remaining = banks // 2
        for x0, span in spans:
            columns = min(remaining, span // pitch_x)
            first_x = x0 + (span - columns * pitch_x) // 2 + HALO
            first_y = (height - 2 * pitch_y) // 2 + HALO
            for i in range(columns):
                for row in range(2):
                    x, y = first_x + i * pitch_x, first_y + row * pitch_y
                    positions.append([x, y, w, h])
            remaining -= columns
    return dict(case=case, banks=banks, words_per_bank=2048 // banks,
                width=width, height=height, reserved=strips, halo=HALO,
                bank_size=[w, h], slots=capacity, boxes=positions)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--case", choices=CORES)
    cli.add_argument("--banks", type=int, choices=BANK)
    cli.add_argument("--json", action="store_true", help="emit lower-left x, y, width and height")
    cli.add_argument("--svg", type=Path, help="draw the full comparison to a new file")
    args = cli.parse_args()
    plans = [plan(case, n) for case in CORES for n in BANK]
    if args.svg:
        from draw import comparison
        with args.svg.open("x", encoding="utf-8") as out:
            out.write(comparison(plans))
    selected = [p for p in plans if (not args.case or p["case"] == args.case)
                and (not args.banks or p["banks"] == args.banks)]
    if args.json:
        print(json.dumps(selected, indent=2))
    else:
        print("Core       Banks   Rows/bank   Slots   Result")
        for p in selected:
            result = "fits" if p["boxes"] else "does not fit"
            print(f'{p["case"]:10} {p["banks"]:5} {p["words_per_bank"]:11} {p["slots"]:7}   {result}')


if __name__ == "__main__":
    main()
