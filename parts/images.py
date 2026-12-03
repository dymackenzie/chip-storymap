# real, openly licensed photos (research/images/credits.json) plus our own charts from sourced data
RESEARCH = Path.home() / 'Hermes/outputs/monet/chip-storymap/research/images'
CHARTS = REPO / 'charts'
credits = {c['file']: c for c in json.loads((RESEARCH / 'credits.json').read_text()) if c.get('file')}

IMGS = {
    'tsmc': 'cover-tsmc-fab12a-hsinchu.jpg',
    'applepark': 'apple-park-aerial-dllu.jpg',
    'honhai': 'foxconn-hq-tucheng-main-gate-night.jpg',
    'longhua': 'foxconn-longhua-campus-shenzhen.jpg',
    'glue': 'workers-shenzhen-electronics-factory-jurvetson.jpg',
    'fiber': 'workers-shenzhen-fiber-optics-testing-jurvetson.jpg',
    'smic': 'wafer-smic-shenzhen-fab.jpg',
    'wafer': 'wafer-12-inch-silicon-wafer.jpg',
    'selden': 'borders-selden-map-c1620.jpg',
    'chipsact': 'leverage-biden-signs-chips-act-2022.jpg',
    'gallium': 'leverage-gallium-crystals.jpg',
    'puck': 'narrative-anti-chinese-wall-puck-1882.jpg',
    'kaohsiung': 'conclusion-kaohsiung-harbour-container-ship.jpg',
    'yantian': 'conclusion-yantian-port-shenzhen.jpg',
}
CHART_FILES = {
    'c_value': ('chart-value.png', 'Kraemer, Linden & Dedrick (2011)'),
    'c_leaders': ('chart-leaders.png', 'Varas et al. (2021), BCG and SIA'),
    'c_imports': ('chart-imports.png', "General Administration of Customs of the People's Republic of China (2022)"),
    'c_choke': ('chart-choke.png', 'Allen (2022), CSIS'),
}

img_res, img_credit = {}, {}
for key, fn in IMGS.items():
    c = credits[fn]
    r = nid('r')
    resources[r] = {'type': 'image', 'data': {'resourceId': fn, 'provider': 'item-resource', 'height': c['height'], 'width': c['width']}}
    img_res[key] = r
    img_credit[key] = c
    shutil.copy(RESEARCH / fn, OUT / fn)
    uploads.append(fn)
for key, (fn, src) in CHART_FILES.items():
    r = nid('r')
    resources[r] = {'type': 'image', 'data': {'resourceId': fn, 'provider': 'item-resource', 'height': 900, 'width': 1600}}
    img_res[key] = r
    img_credit[key] = {'attribution': f'Chart by the group from {src}', 'alt': ''}
    shutil.copy(CHARTS / fn, OUT / fn)
    uploads.append(fn)


def image(key, alt=None, caption=None, expandable=True, fill=None):
    c = img_credit[key]
    data = {'image': img_res[key], 'alt': alt or c.get('alt', ''), 'isExpandable': expandable,
            'attribution': c['attribution']}
    if caption:
        data['caption'] = caption
    node = {'type': 'image', 'data': data}
    if fill:
        node['config'] = {'placement': {'type': 'fill', 'fill': {'x': fill[0], 'y': fill[1]}, 'fit': {'color': 'backgroundColor'}}}
    return add(node)
