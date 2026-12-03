import json, math, os, random, string, shutil, time
from pathlib import Path

SRC_IMG = Path.home() / '.hermes/cache/scratch/chipstory/img'
REPO = Path.home() / 'dev/school/chip-storymap'
OUT = REPO / 'sm'
PAGES = 'https://dymackenzie.github.io/chip-storymap'
OUT.mkdir(parents=True, exist_ok=True)

rand = random.Random(42)
nodes, resources, uploads = {}, {}, []


def nid(prefix='n'):
    while True:
        k = prefix + '-' + ''.join(rand.choice(string.ascii_letters + string.digits) for _ in range(6))
        if k not in nodes and k not in resources:
            return k


def add(node):
    k = nid()
    nodes[k] = node
    return k


def text(t, kind='paragraph', **extra):
    data = {'type': kind, 'text': t}
    data.update(extra)
    return add({'type': 'text', 'data': data})


def bullets(items, kind='bullet-list'):
    return text(''.join(f'<li>{i}</li>' for i in items), kind)


# images keep the original briefing's file names, already resources on harris11's items
IMGS = {
    'fab': ('JJ9B3n8cW_D7f0Xnc8xJt.png', 1200, 675),
    'cover': ('bpQEFZX5NlbBNirb6Kjz2.png', 612, 344),
    'floor': ('HsPnZcfvyB7lx3K01m8SQ.jpg', 1280, 702),
    'sign': ('Pxlo5tEy32oiCmfbpKIYl.jpeg', 678, 452),
    'wafer': ('tChviyyWdezWStj80TzVM.png', 600, 400),
    'choke': ('jZ4PSqDbdC9jh_sorYE-_.png', 640, 293),
    'globe': ('FgTg8nIY2UCrVCUy0En_N.png', 447, 447),
    'pyramid': ('EXy-Y7unXCCcRwlULBWC0.png', 975, 546),
    'flags': ('unGpEBLihz9KrA8qe8lMR.jpg', 959, 640),
    'concl': ('hfRu9N33OxCM7wrt8G_Ls.jpeg', 600, 399),
}
img_res = {}
for key, (fn, w, h) in IMGS.items():
    r = nid('r')
    resources[r] = {'type': 'image', 'data': {'resourceId': fn, 'provider': 'item-resource', 'height': h, 'width': w}}
    img_res[key] = r
    shutil.copy(SRC_IMG / fn, OUT / fn)
    uploads.append(fn)


def image(key, alt, caption=None, expandable=True, fill=None):
    data = {'image': img_res[key], 'alt': alt, 'isExpandable': expandable}
    if caption:
        data['caption'] = caption
    node = {'type': 'image', 'data': data}
    if fill:
        node['config'] = {'placement': {'type': 'fill', 'fill': {'x': fill[0], 'y': fill[1]}, 'fit': {'color': 'backgroundColor'}}}
    return add(node)


def embed(url, title, caption, ratio):
    return add({'type': 'embed', 'data': {
        'url': url, 'embedType': 'link', 'title': title, 'description': '',
        'providerUrl': PAGES, 'isInteractiveByDefault': True, 'isEmbedSupported': True,
        'display': 'inline', 'embedSrc': url, 'isInteractiveOnMobile': True,
        'aspectRatio': ratio, 'alt': title, 'caption': caption}})


headings = []


def h2(t):
    k = text(t, 'h2')
    headings.append(k)
    return k


# ---- express maps for the swipe ----
def uid():
    return '%08x-%04x-%04x-%04x-%012x' % tuple(rand.getrandbits(b) for b in (32, 16, 16, 16, 48))


STAMP = int(os.environ.get('STAMP') or time.time() * 1000)
CUP = (37.3346, -122.0051)
TPE = (25.0465, 121.5061)
SZ = (22.5522, 114.1217)
EXTENT = {'spatialReference': {'latestWkid': 3857, 'wkid': 102100},
          'xmin': 10630760.17, 'ymin': -2004875.30, 'xmax': 28500825.91, 'ymax': 8395949.85}
CENTER = {'spatialReference': {'latestWkid': 3857, 'wkid': 102100}, 'x': 19565793.04, 'y': 3195537.27}


def arc(a, b, bend, n=40):
    (y1, x1), (y2, x2) = a, b

    # cross the pacific, not the atlantic: keep longitudes continuous past 180
    if x2 - x1 > 180:
        x1 += 360
    elif x1 - x2 > 180:
        x2 += 360
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    cx, cy = mx - dy * bend, my + dx * bend
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append({'lat': u * u * y1 + 2 * u * t * cy + t * t * y2,
                    'long': u * u * x1 + 2 * u * t * cx + t * t * x2})
    return pts


def merc(lat, lon):
    return (lon * 20037508.34 / 180,
            math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137)


SR = {'wkid': 102100, 'latestWkid': 3857}
COLORS = {'us': [26, 163, 216, 255], 'tw': [239, 138, 28, 255], 'cn': [217, 65, 42, 255]}
ESRI = 'https://services.arcgisonline.com/ArcGIS/rest/services/'
BASEMAPS = {
    'borders': ('Light Gray Canvas', ['Canvas/World_Light_Gray_Base', 'Canvas/World_Light_Gray_Reference']),
    'routes': ('Oceans', ['Ocean/World_Ocean_Base', 'Ocean/World_Ocean_Reference']),
}

places = [
    ('us', CUP, 'Designer: United States', 'Apple designs the products and sets the price and deadlines.'),
    ('tw', TPE, 'Builders: Taiwan', "Taiwan alone makes roughly 70% of the world's most advanced chips."),
    ('cn', SZ, 'Materials & assembly: China', 'China makes and supplies materials, and factories in Shenzhen assemble.'),
]
legs = [
    ('us', arc(CUP, TPE, .16), 'Design and orders: Cupertino to New Taipei'),
    ('tw', arc(TPE, SZ, .6), 'Production targets: New Taipei to Shenzhen'),
    ('cn', arc(SZ, CUP, -.2), 'Finished phones: Shenzhen back to the United States'),
]

FIELDS = [
    {'name': 'OBJECTID', 'type': 'esriFieldTypeOID', 'alias': 'OBJECTID'},
    {'name': 'name', 'type': 'esriFieldTypeString', 'alias': 'Name', 'length': 120},
    {'name': 'note', 'type': 'esriFieldTypeString', 'alias': 'Note', 'length': 400},
    {'name': 'kind', 'type': 'esriFieldTypeString', 'alias': 'Kind', 'length': 8},
]
KIND_LABEL = {'us': 'United States', 'tw': 'Taiwan', 'cn': 'China'}


def renderer(sym):
    return {'type': 'uniqueValue', 'field1': 'kind',
            'uniqueValueInfos': [{'value': k, 'label': KIND_LABEL[k], 'symbol': sym(c)} for k, c in COLORS.items()]}


def point_layer():
    feats = [{'geometry': dict(zip('xy', merc(lat, lon)), spatialReference=SR),
              'attributes': {'OBJECTID': i + 1, 'name': name, 'note': note, 'kind': k}}
             for i, (k, (lat, lon), name, note) in enumerate(places)]
    sym = lambda c: {'type': 'esriSMS', 'style': 'esriSMSCircle', 'color': c, 'size': 13,
                     'outline': {'type': 'esriSLS', 'style': 'esriSLSSolid', 'color': [255, 255, 255, 255], 'width': 2}}
    return {
        'layerDefinition': {
            'name': 'Places', 'type': 'Feature Layer', 'geometryType': 'esriGeometryPoint', 'objectIdField': 'OBJECTID',
            'fields': FIELDS, 'drawingInfo': {
                'renderer': renderer(sym),
                'labelingInfo': [{'labelExpressionInfo': {'expression': '$feature.name'},
                                  'labelPlacement': 'esriServerPointLabelPlacementAboveCenter',
                                  'symbol': {'type': 'esriTS', 'color': [45, 50, 53, 255], 'haloColor': [255, 255, 255, 255], 'haloSize': 1.5,
                                             'font': {'family': 'Arial', 'size': 11, 'weight': 'bold'}}}]}},
        'featureSet': {'geometryType': 'esriGeometryPoint', 'features': feats},
        'popupInfo': {'title': '{name}', 'description': '{note}'},
        'showLabels': True,
    }


def split_dateline(pts):
    # web maps clip at 180, so a pacific crossing has to be two parts that meet at the date line
    parts, cur = [], []
    for a, b in zip(pts, pts[1:]):
        if not cur:
            cur.append((a['lat'], a['long']))
        if (a['long'] - 180) * (b['long'] - 180) < 0:
            t = (180 - a['long']) / (b['long'] - a['long'])
            lat = a['lat'] + t * (b['lat'] - a['lat'])
            cur.append((lat, 180))
            parts.append(cur)
            cur = [(lat, 180)]
        cur.append((b['lat'], b['long']))
    parts.append(cur)
    out = []
    for part in parts:
        shift = -360 if max(lon for _, lon in part) > 180 or all(lon >= 180 for _, lon in part) else 0
        out.append([list(merc(lat, lon + shift)) for lat, lon in part])
    return out


def line_layer():
    feats = [{'geometry': {'paths': split_dateline(pts), 'spatialReference': SR},
              'attributes': {'OBJECTID': i + 1, 'name': name, 'note': '', 'kind': k}}
             for i, (k, pts, name) in enumerate(legs)]
    sym = lambda c: {'type': 'esriSLS', 'style': 'esriSLSSolid', 'color': c, 'width': 3.5}
    return {
        'layerDefinition': {'name': 'Routes', 'type': 'Feature Layer', 'geometryType': 'esriGeometryPolyline',
                            'objectIdField': 'OBJECTID', 'fields': FIELDS, 'drawingInfo': {'renderer': renderer(sym)}},
        'featureSet': {'geometryType': 'esriGeometryPolyline', 'features': feats},
        'popupInfo': {'title': '{name}'},
    }


def webmap(name, with_routes):
    title, services = BASEMAPS[name]
    layers = ([line_layer()] if with_routes else []) + [point_layer()]
    base = [{'id': f'base{i}', 'layerType': 'ArcGISTiledMapServiceLayer', 'url': ESRI + svc + '/MapServer',
             'visibility': True, 'opacity': 1, 'title': svc.split('/')[-1], **({'isReference': True} if i else {})}
            for i, svc in enumerate(services)]
    return {
        'operationalLayers': [{'id': f'{name}-layer', 'title': 'Routes and places' if with_routes else 'Places',
                               'layerType': 'ArcGISFeatureLayer', 'visibility': True, 'opacity': 1,
                               'featureCollection': {'layers': layers, 'showLegend': True}}],
        'baseMap': {'baseMapLayers': base, 'title': title},
        'spatialReference': SR,
        'initialState': {'viewpoint': {'targetGeometry': EXTENT}},
        'authoringApp': 'ArcGIS Online', 'authoringAppVersion': '2026.4', 'version': '2.31',
    }


(OUT / 'webmap_borders.json').write_text(json.dumps(webmap('borders', False)))
(OUT / 'webmap_routes.json').write_text(json.dumps(webmap('routes', True)))

# item ids are filled in by the upload script, after it creates the two web maps
wm_res = {}
for name in ('borders', 'routes'):
    r = f'r-__WM_{name.upper()}__'
    resources[r] = {'type': 'webmap', 'data': {'type': 'minimal', 'itemType': 'Web Map', 'itemId': f'__WM_{name.upper()}__'}}
    wm_res[name] = r


def wmnode(name, caption):
    return add({'type': 'webmap', 'data': {
        'map': wm_res[name], 'caption': caption, 'timeSlider': False, 'extent': EXTENT, 'center': CENTER, 'zoom': 2,
        'viewpoint': {'rotation': 0, 'scale': 73957190.95, 'targetGeometry': CENTER}}})


def button(label, url):
    # the builder drops button blocks in this account, plain text links survive
    return text(f'<strong><a href="{url}" rel="noopener noreferrer" target="_blank">{label} &rarr;</a></strong>')


# ================= story =================
kids = []

cover_img = image('fab', 'Rows of machines inside a chip fabrication clean room', expandable=False)
kids.append(add({'type': 'storycover', 'data': {
    'type': 'full', 'title': "How does China's chip and tech production shape the global economy?",
    'summary': "How does China's role in the development of computer chips and technological production play a role in the global economy",
    'byline': 'Harris Siddiqi, Amirali Nasrinpay, Marco Tancinco',
    'titlePanelVerticalPosition': 'bottom', 'titlePanelHorizontalPosition': 'start', 'titlePanelStyle': 'gradient'},
    'children': [cover_img]}))
nav_k = add({'type': 'navigation', 'data': {'links': []}, 'config': {'isHidden': False}})
kids.append(nav_k)

# intro
kids += [
    h2("What we're talking about"),
    text("<strong>Question:</strong> How does China's chip and tech production shape the global economy?", 'large-paragraph'),
    text('The US holds the designs and tools, China holds the factories and workers, and both now use these links as leverage.', 'quote'),
    text('<strong>Concept:</strong> transnational connection (Ludden 2003)'),
    text('<strong>Roadmap</strong>', 'h4'),
    bullets(['<strong>Marco:</strong> The workers (Chan et al. 2013)',
             '<strong>Harris:</strong> The value chain (Grimes &amp; Du 2022)',
             '<strong>Amir:</strong> Borders and routes (Ludden 2003)'], 'numbered-list'),
    add({'type': 'separator'}),
]

# route: guided map tour
kids += [h2('The route: From factory to your pocket'),
         text('One phone in three different places. Click through the tour, or scroll the panel.')]

tour_geoms, tour_places = {}, []
stops = [
    ('Apple designs', 'Cupertino, California', CUP, 'cover', 'A processor on a circuit board',
     ['Apple designs the products and sets the price and deadlines.']),
    ('Foxconn takes the order', 'New Taipei, Taiwan', TPE, 'sign', 'Foxconn sign outside a factory campus',
     ["Foxconn takes Apple's orders and turns them into production targets for its factories in China."]),
    ('Factories assemble', 'Shenzhen, China', SZ, 'floor', 'Workers in clean suits at long assembly benches',
     ['Where the phones are assembled, mostly by young migrant workers from rural China.']),
    ('Phones ship back', 'United States', (CUP[0] + 0.02, CUP[1] + 0.02), 'flags', 'A processor printed with the US and Chinese flags',
     ['Finished phones are sold back here. One phone in three different places.']),
]
for title, where, (lat, lon), img, alt, paras in stops:
    g = uid()
    tour_geoms[g] = {'id': g, 'type': 'POINT_NUMBERED_TOUR', 'nodes': [{'lat': lat, 'long': lon}]}
    media = add({'type': 'carousel', 'children': [image(img, alt, expandable=False)]})
    tour_places.append({'id': nid(), 'featureId': g, 'title': text(title, 'h3', ),
                        'media': media,
                        'contents': [text(f'<strong>{where}</strong>')] + [text(p) for p in paras]})
tour_map = add({'type': 'tour-map', 'data': {'geometries': tour_geoms, 'mode': '2d',
                                             'basemap': {'type': 'name', 'value': 'oceans'}}})
kids.append(add({'type': 'tour', 'data': {
    'type': 'guided-tour', 'subtype': 'map-focused', 'narrativePanelPosition': 'start',
    'narrativePanelSize': 'small', 'accentColor': 'themeColor2', 'map': tour_map, 'places': tour_places}}))


def sidecar(slides, subtype='docked-panel'):
    out = []
    for paras, media in slides:
        panel = add({'type': 'immersive-narrative-panel', 'data': {'panelStyle': 'themed', 'position': 'start', 'size': 'small'},
                     'children': paras})
        out.append(add({'type': 'immersive-slide', 'data': {'transition': 'fade'}, 'children': [panel, media]}))
    return add({'type': 'immersive', 'data': {'type': 'sidecar', 'subtype': subtype,
                                             'narrativePanelPosition': 'start', 'narrativePanelSize': 'small'},
                'children': out})


# workers
kids += [h2('The workers: Apple, Foxconn, and who pays'),
         sidecar([
             ([text('Who', 'h3'), text('Young migrants from rural China, working to support their families.', 'large-paragraph')],
              image('floor', 'Workers in clean suits at long assembly benches', expandable=False)),
             ([text('Pressure', 'h3'), text('Low prices and tight deadlines lead to longer hours and overtime.', 'large-paragraph'),
               text('<strong>2010:</strong> Worker suicides.')],
              image('sign', 'Foxconn sign outside a factory campus', expandable=False)),
             ([text('Why it matters', 'h3'), text('Apple keeps most of the value. Workers carry the cost.', 'large-paragraph'),
               text('<em>Source: Chan, Pun &amp; Selden (2013)</em>')],
              image('floor', 'Workers at assembly benches', expandable=False, fill=(0.2, 0.6))),
         ])]

# value chain
kids += [
    h2('Why models like this work'),
    text('<strong>Comparative advantage:</strong> Huge technology companies like computer chip companies use different locations for different functions. Pick a stage to see who holds it.'),
    button('Open the value chain: pick a stage', f'{PAGES}/embed/value-chain.html'),
    text('<strong>A Supplier Ecosystem:</strong> Suppliers all have different links to new potential companies leading up to a huge network over time. Drag the slider to grow it.'),
    button('Open the supplier network: grow it over time', f'{PAGES}/embed/network.html'),
]

# core claims
kids += [h2('Core claims'),
         sidecar([
             ([text('01 Interdependent', 'h3'), text('Regions within China rely on each other for supplies distribution.')],
              image('wafer', 'A worker inspecting a silicon wafer', expandable=False)),
             ([text('02 Uneven relationship', 'h3'), text('China is critical in the production of technology, whilst the U.S. control major inputs.')],
              image('fab', 'Machines inside a chip fab', expandable=False)),
             ([text('03 Becoming unstable', 'h3'), text('Due to rising tensions between China and the U.S. arrangements are becoming unstable.')],
              image('flags', 'A processor printed with the US and Chinese flags', expandable=False)),
         ], 'floating-panel')]

# autonomy
kids += [
    h2("China's push for autonomous production"),
    text("<strong>Automation:</strong> Authors Grimes and Du, both meticulously examine China's efforts to go more computer heavy."),
    text('Although multiple efforts have been made China is still reliant on the U.S.'),
    add({'type': 'gallery', 'data': {'galleryLayout': 'jigsaw'}, 'children': [
        image('wafer', 'A worker inspecting a silicon wafer on a production line'),
        image('cover', 'Close-up of a processor on a circuit board')]}),
]


def event(title, body):
    return add({'type': 'timeline-event', 'children': [text(title, 'h3', ), text(body)]})


# tension
kids += [
    h2('Road blocks caused by tension'),
    add({'type': 'timeline', 'data': {'type': 'condensed'}, 'children': [
        event('Steadily increasing tension', 'The impacts of politics impacts the global value chain.'),
        event('Uncertainty', 'Unclear for the future of global chip production.'),
        event('Control as leverage', 'Linking to points made by Farrell and Newman: Both authors explain how this control can be used as leverage.'),
    ]}),
    image('choke', 'Chips supply chain choke points: graphics processor units, advanced memory, lithography equipment, design software',
          caption='Chips supply chain choke points'),
]

# borders
kids += [
    h2("Borders don't stop the goods, they steer them"),
    image('globe', 'A globe circled by two arrows', expandable=False),
    bullets(['Designer -&gt; United States', 'Builders -&gt; Taiwan', 'Materials &amp; Assembly -&gt; China'], 'numbered-list'),
    add({'type': 'swipe', 'data': {'contents': {'0': wmnode('borders', 'Seen as countries'), '1': wmnode('routes', 'Seen as routes')},
                                   'viewPlacement': 'extent',
                                   'caption': 'Drag the handle. Left: the three places seen as countries. Right: the same places seen as routes.'},
         'config': {'size': 'wide'}}),
    bullets(['<strong>Concept:</strong> Trade routes, not borders, are what actually moved goods, people, and power across Asia for centuries (Ludden, 2003)',
             "<strong>Argument:</strong> States don't stop that movement, they try to steer and control it instead"]),
    add({'type': 'large-number', 'data': {'title': '~70%', 'description': "Taiwan alone makes roughly 70% of the world's most advanced chips, one key point in a network no single country owns",
                                          'icon': 'none', 'alignment': 'center', 'iconPosition': 'top', 'descriptionPosition': 'bottom'},
         'config': {'size': 'standard'}}),
    text('<strong>Link:</strong> Grimes and Du (2022) shows the real version, China makes and supplies materials while the U.S. and its allies hold the design and tools, the same imbalance Ludden describes between who moves the goods and who controls the route.'),
]

# leverage
kids += [
    h2('Whoever controls the network controls the leverage'),
    text('The two countries that depend on each other the most are also the two now trying to restrict each other the most', 'quote'),
    button('Open the leverage switch: trade or leverage', f'{PAGES}/embed/leverage.html'),
    bullets(["Farrell and Newman (2019) show that controlling a network's key hubs turn that control into a weapon, not just trade",
             "That's why the U.S. limits which chips and tools it sells China, and why China restricts materials it controls",
             'The same connections that made the chip industry work so well are now being used against each other']),
    image('pyramid', 'Diagram: recommended placement of a disruption shaper strategy in supply chain strategy, from mission down to measure and metric'),
]

# narrative
kids += [
    h2('Behind the trade numbers are real people and old narrative'),
    image('flags', 'A processor printed with the US and Chinese flags'),
    bullets(['Tchen (2014) trace how the word &quot;Asian&quot; has never had one fixed meaning, tied to both wanting Asian goods and fearing Asian people (the &quot;yellow peril&quot; framing)',
             "some of today's &quot;chip war&quot; coverage follows that same pattern",
             'Chan, Pun, and Selden (2013) studied Foxconn and found young migrant workers facing long hours, which is a reminder the supply chain is people not just countries and companies']),
]

# conclusion
kids += [
    h2("So, how does China's role in chips shape the global economy?"),
    image('concl', 'Letter tiles spelling conclusion on a blue background', expandable=False),
    text("China's role in the global chip economy isn't a story of winning or losing. It's a story about who gets to draw the routes, and who has to follow them", 'quote'),
    bullets(["<strong>Back to Ludden:</strong> trade network existed before fixed borders, and states manage that movement, they don't stop it",
             "<strong>Big picture:</strong> China sits inside a network it doesn't fully control, needing the U.S. for design and the tools, while the U.S. and the world need China for materials and manufacturing",
             '<strong>Pulling it together:</strong> Farrell and Newman show that dependence becomes leverage. Chan, Pun, and Selden remind us workers carry that cost. Tchen reminds us how we label it is political.']),
]

kids.append(add({'type': 'credits', 'children': [
    text('Sources', 'h4'),
    text('Chan, Pun &amp; Selden (2013); Farrell &amp; Newman (2019); Grimes &amp; Du (2022); Ludden (2003); Tchen (2014)'),
    text(f'Interactive pieces: <a href="{PAGES}/" rel="noopener noreferrer" target="_blank">{PAGES}/</a>'),
]}))

nodes[nav_k]['data']['links'] = [{'nodeId': k, 'linkType': 'story-heading'} for k in headings]

theme = nid('r')
resources[theme] = {'type': 'story-theme', 'data': {'themeId': 'summit', 'themeBaseVariableOverrides': {}}}
root = nid()
nodes[root] = {'type': 'story', 'data': {'storyTheme': theme},
               'config': {'coverDate': 'first-published', 'storyLocale': 'en-US'}, 'children': kids}

draft = {'root': root, 'nodes': nodes, 'resources': resources}

# every child id must exist
for k, n in nodes.items():
    for c in n.get('children', []):
        assert c in nodes, (k, c)
    for v in (n.get('data') or {}).values():
        if isinstance(v, str) and v.startswith('r-'):
            assert v in resources, (k, v)

(OUT / 'draft_template.json').write_text(json.dumps(draft))
draft_name = 'draft_template.json'

manifest = {
    'title': "How does China's chip and tech production shape the global economy?",
    'draft': draft_name,
    'typeKeywords': ['arcgis-storymaps', f'smdraftresourceid:{draft_name}', 'smitem1', 'smstatusdraft',
                     'smversiondraft:26.47.1423', 'StoryMap', 'Web Application'],
    'uploads': uploads,
    'base': f'{PAGES}/sm/',
}
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2))
print(json.dumps(manifest, indent=2))
print(len(nodes), 'nodes', len(resources), 'resources')
