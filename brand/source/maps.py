"""Builds the two DAJARIA maps as SVG path data from Natural Earth (public domain).

hero   Orthographic globe centred halfway between Cork and Hefei and turned so that both
       cities lie on one horizontal line. Land is engraved with the globe's own meridians.
europe Equal-area map of Europe. EU member states are engraved with circles centred on Cork.
No national borders are drawn; EU membership only changes the weight of the line.
"""
import json, sys
import numpy as np, shapely
from shapely.geometry import shape, box, Polygon
from shapely.ops import unary_union
src, out = sys.argv[1], sys.argv[2]
CORK, HEFEI = (51.90, -8.47), (31.82, 117.23)
EU = "AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE".split()

land = unary_union([shape(f["geometry"]).buffer(0) for f in json.load(open(f"{src}/ne_50m_land.geojson"))["features"]])
eu = []
for f in json.load(open(f"{src}/ne_50m_admin_0_countries.geojson"))["features"]:
    if f["properties"]["ADM0_A3"] in EU: eu.append(shape(f["geometry"]).buffer(0))
assert len(eu) == 27, len(eu)
eu = unary_union(eu).intersection(box(-12, 34, 35, 72)).buffer(0.02)
shapely.prepare(land); shapely.prepare(eu)

def vec(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return np.array([np.cos(a)*np.cos(b), np.cos(a)*np.sin(b), np.sin(a)])
def runs(mask):
    d = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return zip(np.where(d == 1)[0], np.where(d == -1)[0]-1)
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".").replace("-0.", "-.") if abs(v) >= .05 else "0"

# ---------- hero ----------
c, h = vec(*CORK), vec(*HEFEI)
mid = (c+h)/np.linalg.norm(c+h); up = np.cross(c, h); up /= np.linalg.norm(up)
if up[2] < 0: up = -up
right = np.cross(up, mid)
R = 1000
green = unary_union([box(-169, 5, -26, 84), box(-26, 67.5, -10, 84)])   # North America and Greenland would sit under the headline: left out
islands = unary_union([box(-26, 62, -12, 67.5), box(8, 73, 36, 82)])          # so would Iceland and Svalbard, on the wide map only
def hero(step, tall=False):
    base, core = [], []
    phi = np.radians(np.arange(-60, 60, .08))
    for lam in np.arcsin(np.arange(-994, 995, step)/R):
        p = up[:, None]*np.sin(phi) + (mid*np.cos(lam)+right*np.sin(lam))[:, None]*np.cos(phi)
        lat, lon = np.degrees(np.arcsin(p[2])), np.degrees(np.arctan2(p[1], p[0]))
        on = shapely.contains_xy(land, lon, lat) & ~shapely.contains_xy(green, lon, lat)
        if not tall: on &= ~shapely.contains_xy(islands, lon, lat)
        ineu = shapely.contains_xy(eu, lon, lat)
        x, y = R*np.cos(phi)*np.sin(lam), -R*np.sin(phi); rx = R*abs(np.sin(lam))
        for mask, dst in ((on & ~ineu, base), (ineu, core)):
            for i, j in runs(mask):
                if (phi[j]-phi[i])*R < 6: continue
                if tall:   # turned a quarter clockwise: (x, y) -> (-y, x)
                    dst.append(f"M{n(-y[i])} {n(x[i])}A{R} {n(rx)} 0 0 {1 if lam<0 else 0} {n(-y[j])} {n(x[j])}")
                else:
                    dst.append(f"M{n(x[i])} {n(y[i])}A{n(rx)} {R} 0 0 {1 if lam<0 else 0} {n(x[j])} {n(y[j])}")
    return "".join(base), "".join(core)
hb, hc = hero(7); tb, tc = hero(12, True)

# ---------- europe ----------
la0, lo0 = np.radians(53), np.radians(12); K = 1000/.62
def laea(lon, lat):
    a, b = np.radians(lat), np.radians(lon)-lo0
    k = np.sqrt(2/(1+np.sin(la0)*np.sin(a)+np.cos(la0)*np.cos(a)*np.cos(b)))
    return K*k*np.cos(a)*np.sin(b), -K*k*(np.cos(la0)*np.sin(a)-np.sin(la0)*np.cos(a)*np.cos(b))
def proj(g):
    return shapely.transform(g, lambda q: np.column_stack(laea(q[:, 0], q[:, 1]))).buffer(0)
frame = box(-760, -900, 1100, 900)
eul = proj(shapely.segmentize(eu, .25)).intersection(frame)
rest = proj(shapely.segmentize(land.intersection(box(-32, 15, 85, 82)), .25)).intersection(frame).difference(eul.buffer(1.5))
rest = shapely.simplify(rest, 1.1)
def poly(g):
    d = ""
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 30: continue
        for r in [p.exterior, *p.interiors]:
            q = np.array(r.coords)
            if Polygon(q).area < 30: continue
            d += "M" + "L".join(f"{n(a)} {n(b)}" for a, b in q[:-1]) + "Z"
    return d
cx, cy = laea(np.array(CORK[1]), np.array(CORK[0])); shapely.prepare(eul)
rings = ""
for r in np.arange(9, 1500, 9):
    t = np.radians(np.arange(-180, 180, max(.03, 60/r/12)))
    x, y = cx+r*np.cos(t), cy+r*np.sin(t)
    for i, j in runs(shapely.contains_xy(eul, x, y)):
        if (t[j]-t[i])*r < 3: continue
        rings += f"M{n(x[i])} {n(y[i])}A{n(r)} {n(r)} 0 {int(t[j]-t[i]>np.pi)} 1 {n(x[j])} {n(y[j])}"
P = lambda la, lo: [round(float(v), 1) for v in (R*vec(la, lo)@right, -R*vec(la, lo)@up)]
json.dump({"hero_base": hb, "hero_eu": hc, "tall_base": tb, "tall_eu": tc, "cork": P(*CORK), "hefei": P(*HEFEI),
           "eur_rest": poly(rest), "eur_eu": rings, "tall": 1, "eur_cork": [round(float(cx), 1), round(float(cy), 1)]}, open(out, "w"))
print({k: len(v) for k, v in dict(hb=hb, hc=hc, rest=poly(rest), rings=rings).items()}, P(*CORK), P(*HEFEI), float(cx), float(cy))

import os
A = sys.argv[3]; ns = 'xmlns="http://www.w3.org/2000/svg" fill="none"'
def w(name, body): open(f"{A}/{name}", "w").write(body)
w("map-eurasia.svg", f'<svg {ns} viewBox="-960 -760 1920 1140"><path stroke="#98AEC3" stroke-width="1.9" d="{hb}"/><path stroke="#0E2238" stroke-width="3.2" d="{hc}"/></svg>')
w("map-eurasia-tall.svg", f'<svg {ns} viewBox="-480 -800 960 1600"><path stroke="#98AEC3" stroke-width="3" d="{tb}"/><path stroke="#0E2238" stroke-width="5.4" d="{tc}"/></svg>')
w("map-europe.svg", f'<svg {ns} viewBox="-560 -640 1240 1240"><path fill="#C9D8E4" d="{poly(rest)}"/><path stroke="#0E2238" stroke-width="3.6" d="{rings}"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="13" fill="#B0176A" stroke="#DCE8F1" stroke-width="5"/></svg>')
