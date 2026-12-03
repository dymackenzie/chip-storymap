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
    ('Apple designs', 'Cupertino, California', CUP, 'applepark', 'Apple Park, Cupertino',
     ['Apple designs the products and sets the price and deadlines.']),
    ('Foxconn takes the order', 'New Taipei, Taiwan', TPE, 'honhai', 'Hon Hai Precision (Foxconn) main gate, Tucheng, New Taipei',
     ["Foxconn takes Apple's orders and turns them into production targets for its factories in China."]),
    ('Factories assemble', 'Shenzhen, China', SZ, 'longhua', 'Foxconn campus, Shenzhen',
     ['Where the phones are assembled, mostly by young migrant workers from rural China.',
      'Foxconn City in Shenzhen had 230,000 employees, many working six days a week (Duhigg &amp; Bradsher, 2012).']),
    ('Phones ship back', 'United States', (CUP[0] + 0.02, CUP[1] + 0.02), 'yantian', 'Yantian port, Shenzhen',
     ['Finished phones are sold back here. One phone in three different places.']),
]
for title, where, (lat, lon), img, cap, paras in stops:
    g = uid()
    tour_geoms[g] = {'id': g, 'type': 'POINT_NUMBERED_TOUR', 'nodes': [{'lat': lat, 'long': lon}]}
    media = add({'type': 'carousel', 'children': [image(img, caption=cap, expandable=False)]})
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


def big(title, desc):
    return add({'type': 'large-number', 'data': {'title': title, 'description': desc, 'icon': 'none', 'alignment': 'center',
                                                 'iconPosition': 'top', 'descriptionPosition': 'bottom'},
                'config': {'size': 'standard'}})


def event(title, body):
    return add({'type': 'timeline-event', 'children': [text(title, 'h3', ), text(body)]})


# workers
kids += [h2('The workers: Apple, Foxconn, and who pays'),
         sidecar([
             ([text('Who', 'h3'), text('Young migrants from rural China, working to support their families.', 'large-paragraph')],
              image('glue', caption='An electronics factory in Shenzhen', expandable=False)),
             ([text('Pressure', 'h3'), text('Low prices and tight deadlines lead to longer hours and overtime.', 'large-paragraph'),
               text('<strong>2010:</strong> Worker suicides.'),
               text('13 young workers attempted or committed suicide at two Foxconn sites in southern China between January and May 2010 (Chan &amp; Pun, 2010).'),
               text('After a last-minute screen change, a foreman woke 8,000 workers in the dormitories and started them on a 12-hour shift, according to a former Apple executive (Duhigg &amp; Bradsher, 2012).')],
              image('fiber', caption='Fiber optics testing in a Shenzhen factory', expandable=False)),
             ([text('Why it matters', 'h3'), text('Apple keeps most of the value. Workers carry the cost.', 'large-paragraph'),
               text("Of the iPhone 4's sales price, Apple kept an estimated 58.5% and Chinese labour 1.8% (Kraemer et al., 2011). For the iPhone 3G, Chinese assembly added about $6.50 per phone (Xing &amp; Detert, 2010)."),
               text('<em>Source: Chan, Pun &amp; Selden (2013)</em>')],
              image('c_value', 'Bar chart: Apple profits 58.5% of the iPhone 4 sales price, Chinese labour 1.8%, everything else 39.7%', expandable=False)),
         ])]

# value chain
kids += [
    h2('Why models like this work'),
    text('<strong>Comparative advantage:</strong> Huge technology companies like computer chip companies use different locations for different functions. Pick a stage to see who holds it.'),
    button('Open the value chain: pick a stage', f'{PAGES}/embed/value-chain.html'),
    image('c_leaders', 'Bar chart: the US holds 74% of EDA and core IP, Taiwan 92% of manufacturing below 10 nm with South Korea 8%, and China 38% of assembly, packaging and testing',
          caption='The leading region in three stages of the chip industry (Varas et al., 2021)'),
    text('<strong>A Supplier Ecosystem:</strong> Suppliers all have different links to new potential companies leading up to a huge network over time. Drag the slider to grow it.'),
    button('Open the supplier network: grow it over time', f'{PAGES}/embed/network.html'),
]

# core claims
kids += [h2('Core claims'),
         sidecar([
             ([text('01 Interdependent', 'h3'), text('Regions within China rely on each other for supplies distribution.')],
              image('smic', caption='SMIC, Shenzhen', expandable=False)),
             ([text('02 Uneven relationship', 'h3'), text('China is critical in the production of technology, whilst the U.S. control major inputs.'),
               text("The White House said in 2022 that the US produces about 10% of the world's chips and none of the most advanced ones (The White House, 2022).")],
              image('tsmc', caption='TSMC Fab 12A, Hsinchu, Taiwan', expandable=False)),
             ([text('03 Becoming unstable', 'h3'), text('Due to rising tensions between China and the U.S. arrangements are becoming unstable.')],
              image('chipsact', caption='President Biden signs the CHIPS and Science Act, August 9, 2022', expandable=False)),
         ], 'floating-panel')]

# autonomy
kids += [
    h2("China's push for autonomous production"),
    text("<strong>Automation:</strong> Authors Grimes and Du, both meticulously examine China's efforts to go more computer heavy."),
    text('Although multiple efforts have been made China is still reliant on the U.S.'),
    text('Under Made in China 2025, China has made gains in semiconductors but still depends on foreign tools and equipment, research, and advanced chip production (Sutter, 2024).'),
    image('c_imports', 'Bar chart: China imported $432.6 billion of integrated circuits in 2021 and $257.3 billion of crude oil',
          caption="China's 2021 imports of chips and crude oil (General Administration of Customs of the PRC, 2022)"),
    add({'type': 'gallery', 'data': {'galleryLayout': 'jigsaw'}, 'children': [
        image('smic', caption='SMIC, Shenzhen'),
        image('wafer', caption='A 12-inch silicon wafer')]}),
]

# tension
kids += [
    h2('Road blocks caused by tension'),
    add({'type': 'timeline', 'data': {'type': 'condensed'}, 'children': [
        event('Steadily increasing tension', 'The impacts of politics impacts the global value chain.'),
        event('Uncertainty', 'Unclear for the future of global chip production.'),
        event('Control as leverage', 'Linking to points made by Farrell and Newman: Both authors explain how this control can be used as leverage.'),
    ]}),
    image('c_choke', 'Four choke points: AI chip designs, electronic design automation software, semiconductor manufacturing equipment, equipment components',
          caption='Chips supply chain choke points (Allen, 2022)'),
]

# borders
kids += [
    h2("Borders don't stop the goods, they steer them"),
    image('selden', caption='The Selden Map of China, c. 1620, with sea routes linking Chinese ports to Southeast Asia'),
    bullets(['Designer -&gt; United States', 'Builders -&gt; Taiwan', 'Materials &amp; Assembly -&gt; China'], 'numbered-list'),
    add({'type': 'swipe', 'data': {'contents': {'0': wmnode('borders', 'Seen as countries'), '1': wmnode('routes', 'Seen as routes')},
                                   'viewPlacement': 'extent',
                                   'caption': 'Drag the handle. Left: the three places seen as countries. Right: the same places seen as routes.'},
         'config': {'size': 'wide'}}),
    bullets(['<strong>Concept:</strong> Trade routes, not borders, are what actually moved goods, people, and power across Asia for centuries (Ludden, 2003)',
             "<strong>Argument:</strong> States don't stop that movement, they try to steer and control it instead"]),
    big('~70%', "Taiwan alone makes roughly 70% of the world's most advanced chips, one key point in a network no single country owns"),
    text('Taiwan makes about 70% of chips under 7 nanometres (Tung, 2023). Counting all capacity below 10 nanometres in 2019, Taiwan held 92% and South Korea 8% (Varas et al., 2021).'),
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
    add({'type': 'timeline', 'data': {'type': 'condensed'}, 'children': [
        event('August 9, 2022', 'The CHIPS and Science Act provides $52.7 billion for American semiconductor research, manufacturing and workforce (The White House, 2022).'),
        event('October 7, 2022', "U.S. export controls restrict China's ability to obtain advanced computing chips and manufacture advanced semiconductors (Bureau of Industry and Security, 2022)."),
        event('August 2023', 'China requires licences for gallium exports (U.S. Geological Survey, 2025).'),
        event('September 1, 2023', 'Under U.S. pressure, the Netherlands requires licences to export certain advanced chipmaking equipment, affecting ASML (Race, 2023).'),
        event('December 3, 2024', "A day after a new U.S. crackdown on China's chip sector, China bans exports of gallium, germanium and antimony to the U.S. (Lv &amp; Munroe, 2024)."),
    ]}),
    image('gallium', caption='Gallium crystals'),
    big('750,000 kg', "China's estimated primary gallium production in 2024, out of 760,000 kg worldwide (U.S. Geological Survey, 2025)"),
]

# narrative
kids += [
    h2('Behind the trade numbers are real people and old narrative'),
    image('puck', caption='"The Anti-Chinese Wall", Puck, 1882. Historical anti-Chinese imagery, shown as a primary source.'),
    bullets(['Tchen (2014) trace how the word &quot;Asian&quot; has never had one fixed meaning, tied to both wanting Asian goods and fearing Asian people (the &quot;yellow peril&quot; framing)',
             "some of today's &quot;chip war&quot; coverage follows that same pattern",
             'Chan, Pun, and Selden (2013) studied Foxconn and found young migrant workers facing long hours, which is a reminder the supply chain is people not just countries and companies']),
    text('McInerney (2024) finds the same Yellow Peril and techno-Orientalist tropes in talk of a US-China "AI arms race".'),
]

# conclusion
kids += [
    h2("So, how does China's role in chips shape the global economy?"),
    image('kaohsiung', caption='Container cranes at Kaohsiung Harbour, Taiwan', expandable=False),
    text("China's role in the global chip economy isn't a story of winning or losing. It's a story about who gets to draw the routes, and who has to follow them", 'quote'),
    bullets(["<strong>Back to Ludden:</strong> trade network existed before fixed borders, and states manage that movement, they don't stop it",
             "<strong>Big picture:</strong> China sits inside a network it doesn't fully control, needing the U.S. for design and the tools, while the U.S. and the world need China for materials and manufacturing",
             '<strong>Pulling it together:</strong> Farrell and Newman show that dependence becomes leverage. Chan, Pun, and Selden remind us workers carry that cost. Tchen reminds us how we label it is political.']),
]

REFS = json.loads((REPO / 'references.json').read_text())
photo_lines = list(dict.fromkeys(img_credit[k]['attribution'] for k in IMGS))

kids.append(add({'type': 'credits', 'children': [
    text('References', 'h4'),
    *[text(r) for r in REFS],
    text('Images', 'h4'),
    *[text(a) for a in photo_lines],
    text('Charts were made from the data sources named on each chart.'),
    text(f'Interactive pieces: <a href="{PAGES}/" rel="noopener noreferrer" target="_blank">{PAGES}/</a>'),
]}))
