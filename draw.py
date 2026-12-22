"""Render the geometry returned by floorplan.plan at six pixels per unit."""


def comparison(plans):
    nodes = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 628" width="1200" height="628">',
             '<title>Four large or eight small banks storing the same 8 KiB</title>',
             '<desc>Both fit the open core. Only eight fit between the channels. '
             'Only four fit the compact core.</desc>',
             '<g font-family="sans-serif" fill="#112d3d">']

    def box(x, y, w, h, fill, stroke="none"):
        nodes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>')

    def label(x, y, text, size=18, color="#112d3d", weight=400):
        nodes.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                     f'font-weight="{weight}" text-anchor="middle">{text}</text>')

    box(0, 0, 1200, 628, "#f5f8fa")
    label(600, 45, "Same 8 KiB. Which banks fit?", 32, weight=700)
    label(600, 77, "Fixed orientation  ·  one unit of clearance on each edge  ·  orange strips reserve routing space", 18)
    for column, (p, q) in enumerate(zip(plans[::2], plans[1::2])):
        center = 210 + column * 390
        label(center, 125, p["case"].capitalize(), 24, weight=700)
        label(center, 151, f'{p["width"]} × {p["height"]} grid units', 17)
        for row, layout in enumerate((p, q)):
            left, top = center - layout["width"] * 3, 176 + row * 228
            bottom = top + layout["height"] * 6
            box(left, top, layout["width"] * 6, bottom - top, "#e3ebf0", "#8ea9b8")
            for a, b in layout["reserved"]:
                box(left + 6 * a, top, 6 * (b - a), bottom - top, "#f2af65")
            for i, (x, y, w, h) in enumerate(layout["boxes"]):
                u, v = left + x * 6, bottom - (y + h) * 6
                box(u, v, w * 6, h * 6, "#165780" if row == 0 else "#086f68")
                label(u + 3 * w, v + 3 * h + 6, f"B{i}", 16, "#ffffff", 700)
            n = layout["banks"]
            if not layout["boxes"]:
                box(center - 94, top + 54, 188, 48, "#ffffff")
                label(center, top + 85, f'Room for {layout["slots"]} of {n}', 18, "#963e16", 700)
            label(center, bottom + 31, f"{n} banks × {8//n} KiB", 20, weight=700)
    return "\n".join(nodes + ["</g></svg>\n"])
