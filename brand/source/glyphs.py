"""Outline text from OFL fonts into skia-pathops paths (SVG coordinates, y down)."""
import io
import pathops, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen, DecomposingRecordingPen

class Face:
    def __init__(self, path, axes=None, font_number=0):
        f = TTFont(path, fontNumber=font_number, lazy=False)
        if axes and 'fvar' in f:
            f = instancer.instantiateVariableFont(f, axes)
        f.flavor = None
        buf = io.BytesIO(); f.save(buf); self.data = buf.getvalue()
        self.tt = TTFont(io.BytesIO(self.data))
        self.gs = self.tt.getGlyphSet(); self.upm = self.tt['head'].unitsPerEm
        self.hbfont = hb.Font(hb.Face(hb.Blob(self.data)))
        self.order = self.tt.getGlyphOrder()

    def glyph(self, gname, size, x, base, sx=1.0):
        s = size / self.upm
        rp = DecomposingRecordingPen(self.gs); self.gs[gname].draw(rp)
        p = pathops.Path(); pen = p.getPen()
        rp.replay(TransformPen(pen, (s*sx, 0, 0, -s, x, base)))
        return p

    def text(self, txt, size, x=0, base=0, tracking=0.0, kern=True, sx=1.0, pair=None):
        """Shapes txt with HarfBuzz (kerning on), adds tracking (em), returns (path, width)."""
        buf = hb.Buffer(); buf.add_str(txt); buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {'kern': kern, 'liga': False})
        s = size / self.upm; pen_x = x; out = None; pair = pair or {}
        for i, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
            g = self.glyph(self.order[info.codepoint], size, pen_x + pos.x_offset*s*sx, base - pos.y_offset*s, sx)
            out = g if out is None else pathops.op(out, g, pathops.PathOp.UNION)
            pen_x += pos.x_advance*s*sx
            if i < len(txt) - 1:
                pen_x += tracking*size + pair.get(txt[i:i+2], 0)*size
        return out, pen_x - x
