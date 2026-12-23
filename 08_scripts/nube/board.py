FONTS = ("family=Urbanist:wght@300;400;500;600&family=IBM+Plex+Mono:wght@400;500"
         "&family=Instrument+Sans:wght@400;500;600")

MONO = "font-family: 'IBM Plex Mono', monospace; font-size: 11px; letter-spacing: 0.06em; text-transform: uppercase; color: #6B665E"


def label(text):
    return '<p style="margin: 0; %s">%s</p>' % (MONO, text)


def panel(inner, bg="#EEEBE4", h=240, extra=""):
    return ('<div style="height: %dpx; background: %s; border-radius: 12px; display: flex; '
            'align-items: center; justify-content: center; overflow: hidden; %s">%s</div>') % (h, bg, extra, inner)


def figure(inner, cap, bg="#EEEBE4", h=240, extra=""):
    return ('<div style="display: flex; flex-direction: column; gap: 10px; min-width: 0">%s%s</div>'
            % (panel(inner, bg, h, extra), label(cap)))


def row(items, cols=None, gap=24):
    cols = cols or len(items)
    return ('<div style="display: grid; grid-template-columns: repeat(%d, minmax(0, 1fr)); gap: %dpx">%s</div>'
            % (cols, gap, "".join(items)))


def page(title, kicker, lead, body, w, h, extra_head=""):
    return '''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>%(title)s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?%(fonts)s&display=swap" rel="stylesheet">
<style>
body{margin:0}
a{color:#6B665E}a:hover{color:#1C1B19}
%(extra)s
</style>
</helmet>
<div style="width: %(w)dpx; height: %(h)dpx; box-sizing: border-box; padding: 64px; background: #F7F5F0; font-family: 'Urbanist', system-ui, sans-serif; color: #1C1B19; display: flex; flex-direction: column; gap: 36px">
  <div style="display: flex; justify-content: space-between; align-items: flex-end; gap: 48px">
    <div style="display: flex; flex-direction: column; gap: 10px">
      <p style="margin: 0; %(mono)s">%(kicker)s</p>
      <h1 style="margin: 0; font-size: 40px; font-weight: 400; letter-spacing: -0.01em">%(title)s</h1>
    </div>
    <p style="margin: 0; max-width: 560px; font-size: 16px; line-height: 1.5; color: #4A4743">%(lead)s</p>
  </div>
%(body)s
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":%(w)d,"height":%(h)d}}'>
class Component extends DCLogic {
  renderVals() {
    return {};
  }
}
</script>
</body>
</html>
''' % dict(title=title, fonts=FONTS, extra=extra_head, w=w, h=h, mono=MONO.replace("font-size: 11px", "font-size: 12px"),
           kicker=kicker, lead=lead, body=body)
