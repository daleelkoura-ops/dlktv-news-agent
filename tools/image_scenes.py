"""The 80 stock scenes for the DLKTV image library.

One line per scene:  number-name | scene description (goes to the image model) | Arabic keywords | English keywords
Scenes marked [flag] show the Lebanese flag; every other scene is told to leave flags out.
"""

STYLE = (
    "Photorealistic editorial news photograph taken in Lebanon. Natural Mediterranean light, realistic colours, "
    "35mm lens look, one clear subject in sharp focus, readable at phone size. Wide 16:9 landscape frame, with the "
    "main subject in the upper-middle and the lower quarter simple and free of key details. A single photograph, "
    "never a collage or grid."
)

RULES = (
    "Strict rules: no readable text, letters, numbers, logos or watermarks anywhere, in Arabic or English; any sign, "
    "screen, label or license plate is blurred or blank. No recognizable people: show them from behind, at a distance, "
    "in silhouette or with the face out of frame. Ordinary modern Lebanese clothing suited to the season. No party "
    "flags or colours, militia symbols or sectarian signs. No blood, bodies, victims or distressed people. No deserts, "
    "camels, Gulf-style dress or skyscrapers, and no foreign uniforms or vehicles. Cars drive on the right. The scene "
    "is generic and does not recreate a specific real event."
)

FLAG = (
    "The Lebanese flag must be exact: three horizontal bands, red, white, red, the white band twice the height of each "
    "red band, with one green cedar tree centred in the white band and touching both red bands."
)
NO_FLAG = "Do not show any flags."

_RAW = {
    "economy": """
01-money-exchange | Close view of hands counting banknotes at a small currency exchange counter in Beirut, the banknotes strongly out of focus, warm shop light | صرافة، دولار، ليرة، سعر الصرف، عملة | exchange rate, dollar, lira, currency, cash
02-fuel-station | Ordinary cars queued beside the pumps of a Lebanese roadside fuel station, unbranded canopy, apartment buildings with balconies behind, morning light | محروقات، بنزين، مازوت، محطة وقود، أسعار المحروقات | fuel, petrol, diesel, gas station, fuel prices
03-vegetable-market | Colourful crates of tomatoes, cucumbers, herbs and citrus at a Lebanese open-air vegetable market, shoppers seen from behind | خضار، سوق، أسعار، مواد غذائية، غلاء | vegetables, market, food prices, inflation
04-beirut-port | Stacked containers and tall cranes at the Port of Beirut, blue sea and mountains behind, wide view | مرفأ بيروت، استيراد، تصدير، تجارة، حاويات | port, import, export, trade, containers
05-dekkane | Inside a small Lebanese neighbourhood grocery shop, a dekkane, with full shelves of plain unlabelled goods, shopkeeper seen from behind | دكان، سوبرماركت، سلع، استهلاك، أسعار | grocery, shop, goods, consumer, prices
06-central-bank | Exterior of the Banque du Liban central bank building in Hamra, Beirut, wide street view, few passers-by at a distance | مصرف لبنان، مصارف، ودائع، نقد | central bank, banks, deposits, monetary policy
07-generator | A large neighbourhood electricity generator in a Beirut side street, with a tangle of overhead cables running to old balconies | كهرباء، مولدات، اشتراك، تقنين | electricity, generator, power cuts
08-solar-roofs | Rows of solar panels and water tanks on the rooftops of a Lebanese village, green hills behind, bright sun | طاقة شمسية، كهرباء، ألواح، طاقة متجددة | solar, renewable energy, electricity
09-olive-harvest | Farmers seen from behind harvesting olives by hand onto ground nets in a Koura olive grove, autumn light | زيتون، زراعة، موسم، مزارعين، الكورة، زيت | olives, harvest, agriculture, farmers, Koura, oil
10-hamra-shops | Shoppers seen from behind walking past shop windows on a Hamra commercial street in Beirut, blurred blank signs | تسوق، محال تجارية، الحمرا، حركة تجارية، أعياد | shopping, retail, Hamra, commerce
""",
    "health": """
01-hospital-corridor | Clean, bright Lebanese hospital corridor, a nurse walking away at the far end, calm reassuring daylight | مستشفى، صحة، استشفاء، وزارة الصحة | hospital, healthcare, ministry of health
02-pharmacy | Front of a small Lebanese pharmacy at dusk with a glowing plain green cross, blank sign, stone building | صيدلية، دواء، أدوية، صيادلة | pharmacy, medicine, pharmacists
03-doctor | Doctor in a white coat with a stethoscope, framed from the shoulders down with the face out of frame, bright clinic | طبيب، أطباء، نقابة الأطباء، عيادة | doctor, physicians, clinic
04-ambulance | White Lebanese Red Cross ambulance with a plain red cross and no lettering, parked on a Beirut street in daylight, calm mood | إسعاف، صليب أحمر، طوارئ | ambulance, red cross, emergency
05-medicine | Blank medicine boxes, blister packs and pills arranged on a pharmacy counter, close view, soft light | دواء، أدوية، علاج، أسعار الأدوية | medicine, drugs, treatment, pills
06-laboratory | Gloved hands handling test tubes in a bright modern medical laboratory, close view | مختبر، فحوصات، تحاليل، أبحاث، فيروس | laboratory, tests, research, virus
07-vaccine | A capped syringe and an unlabelled vaccine vial on a clean white table, soft daylight | لقاح، تطعيم، إنفلونزا، مناعة | vaccine, vaccination, flu, immunity
08-blood-pressure | Close view of a nurse's hands checking blood pressure on an adult's arm, hands and arms only | ضغط الدم، قلب، وقاية، فحص | blood pressure, heart, prevention, check-up
09-healthy-food | Fresh Lebanese vegetables, a glass bottle of olive oil, lentils and chickpeas on a wooden kitchen table, window light | غذاء صحي، تغذية، حمية، سلامة الغذاء | healthy food, nutrition, diet, food safety
10-village-clinic | Small empty waiting room of a Lebanese village clinic, simple chairs, a window onto green hills | مستوصف، رعاية صحية، عيادة، قرى | clinic, primary care, village health
""",
    "local": """
01-koura-olives | Wide view over the olive groves of Koura, North Lebanon, with a village of stone houses and red-tiled roofs behind, late afternoon | الكورة، زيتون، قرى، شمال لبنان | Koura, olive groves, villages, north Lebanon
02-village-square | Quiet Lebanese mountain village square with stone houses, red-tiled roofs and an old plane tree, a few residents seen from behind | ساحة، ضيعة، قرية، أهالي | village square, village, residents
03-municipality | Exterior of a typical Lebanese municipality building in pale stone with arched windows, blank facade sign, small forecourt | بلدية، بلديات، مجلس بلدي، اتحاد بلديات | municipality, municipal council, local government
04-amioun | The old town of Amioun in Koura on its rocky limestone hill with ancient openings cut in the cliff, stone houses above, olive trees below | أميون، الكورة، تراث | Amioun, Koura, heritage
05-tripoli-souk | Vaulted stone alley of Tripoli's old souk in North Lebanon with lanterns and small shops, shoppers seen from behind | طرابلس، أسواق، سوق قديم | Tripoli, souk, old market
06-batroun | Batroun's old fishing harbour in North Lebanon with small wooden boats, stone houses and calm blue sea | البترون، ميناء، صيادين، بحر | Batroun, harbour, fishermen, sea
07-roadworks | Road repair in a Lebanese town, a roller on fresh asphalt with orange cones, workers seen from behind, stone buildings around | أشغال، طرقات، تزفيت، صيانة، حفر | roadworks, asphalt, maintenance, infrastructure
08-school | Empty courtyard of a Lebanese school with arcaded classrooms and a basketball hoop, morning light | مدرسة، تعليم، طلاب، عام دراسي، أساتذة | school, education, students, teachers
09-festival | Lebanese village summer festival at night, warm string lights over the square, a crowd seen from behind | مهرجان، احتفال، صيف، سهرة | festival, celebration, summer, event
10-mountain-road | Winding asphalt road through Lebanese mountain villages with red roofs and terraced green slopes, one car on the right side | طريق، جبل، قرى، سير | road, mountain, villages, traffic
""",
    "politics": """
01-parliament | Nejmeh Square in downtown Beirut with its Art Deco clock tower and the Lebanese Parliament building in ochre stone, almost empty, formal composition | مجلس النواب، نواب، جلسة تشريعية، ساحة النجمة، برلمان | parliament, MPs, legislative session, Nejmeh Square
02-grand-serail | Exterior of the Grand Serail in Beirut, the long Ottoman-era sandstone government palace on its hill, wide formal view, clear sky | السراي الحكومي، حكومة، مجلس الوزراء، رئيس الحكومة | Grand Serail, government, cabinet, prime minister
03-baabda | Wide exterior view of Baabda Presidential Palace, a modern low pale building with arches, among pine trees on a hill | قصر بعبدا، رئاسة الجمهورية، رئيس الجمهورية | Baabda Palace, presidency, president
04-flag | [flag] A large Lebanese flag waving against a clear blue sky, low angle | علم لبنان، سيادة، استقلال، وطن | Lebanese flag, sovereignty, independence
05-meeting-table | Empty long formal meeting table with leather chairs, glasses of water and small microphones in a wood-panelled hall | اجتماع، حوار، مفاوضات، لجنة | meeting, dialogue, negotiations, committee
06-microphones | Plain podium with a cluster of unbranded microphones in an empty press hall, softly blurred background | مؤتمر صحافي، تصريح، بيان، كلمة | press conference, statement, speech
07-ballot-box | Close view of a hand placing a folded blank ballot into a transparent ballot box in a school classroom | انتخابات، اقتراع، صندوق، ناخبين | elections, voting, ballot, voters
08-handshake | Two officials in dark suits shaking hands, framed from chest to waist with the faces out of frame, formal hall | لقاء، اتفاق، دبلوماسية، سفير، زيارة | meeting, agreement, diplomacy, ambassador, visit
09-convoy | Black official cars driving in line along a Beirut street, seen from behind at a distance, blurred plates | موكب، مسؤولين، زيارة رسمية | convoy, officials, official visit
10-documents | Official papers and a pen on a dark wooden desk, the writing completely blurred, shallow depth of field | قانون، مرسوم، قرار، وثائق، توقيع | law, decree, decision, documents, signature
""",
    "security": """
01-army-patrol | Olive-green Lebanese Army vehicle without markings driving along a mountain road, seen from behind at a distance | الجيش اللبناني، دورية، انتشار | Lebanese army, patrol, deployment
02-checkpoint | Lebanese Army road checkpoint seen from a distance, concrete blocks, a small shelter and one soldier from behind, calm daylight | حاجز، الجيش، تفتيش، توقيف | checkpoint, army, inspection
03-police-car | Grey Internal Security Forces patrol car without lettering, blue lights on, parked on a Beirut street at dusk | قوى الأمن الداخلي، شرطة، دورية، توقيف | internal security forces, police, patrol
04-fire-truck | Red Lebanese Civil Defense fire truck without lettering on standby outside a station, crew seen from behind | الدفاع المدني، إطفاء، حريق، إنقاذ | civil defense, firefighters, fire, rescue
05-emergency-lights | Close view of glowing blue and red emergency lights on a vehicle roof at night, blurred city lights behind | طوارئ، حادث، أمن | emergency, incident, security
06-police-tape | Plain red and white barrier tape without lettering across an empty Lebanese street, buildings blurred behind | تحقيق، حادث، إقفال طريق | investigation, incident, road closed
07-soldier-silhouette | Silhouette of a standing soldier on a hill at sunset, Lebanese mountains behind, dignified mood | جندي، عسكري، الجيش، حدود | soldier, military, army, border
08-handcuffs | Metal handcuffs on a dark wooden table, dramatic side light, close view | توقيف، قضاء، مطلوب، سرقة | arrest, justice, wanted, theft
09-wildfire | Smoke rising above a pine forest on a Lebanese mountain, small firefighters far away, no homes affected | حريق، حرائق، غابات، أحراج | wildfire, forest fire, smoke
10-road-safety | Red warning triangle on the shoulder of a Lebanese mountain highway, one car stopped safely behind with hazard lights | حادث سير، سلامة مرورية، طريق | road accident, road safety, highway
""",
    "sports": """
01-basketball | Indoor basketball game in a Lebanese arena, players in plain red and plain white kits seen from behind, ball near the hoop | كرة سلة، بطولة لبنان، مباراة | basketball, Lebanese league, match
02-football | Football match on a local Lebanese pitch with mountains behind, players in plain kits seen from a distance | كرة قدم، دوري، مباراة، منتخب | football, soccer, league, national team
03-stadium | Empty Lebanese sports stadium with green pitch and concrete stands, wide view, late afternoon | ملعب، استاد، رياضة، مدينة رياضية | stadium, venue, sport
04-marathon | Runners seen from behind on the Beirut seafront street in the early morning, plain clothes without bibs | ماراثون، ركض، بيروت، سباق | marathon, running, Beirut, race
05-skiing | Skier seen from behind descending a snowy slope at Mzaar, Lebanon, bright blue sky, ridges behind | تزلج، ثلج، مزار، فاريا، كفردبيان | skiing, snow, Mzaar, Faraya
06-volleyball | Volleyball players in plain kits jumping at the net in an indoor hall, seen from behind | كرة طائرة، بطولة، مباراة | volleyball, championship, match
07-swimming | Swimmer in a pool lane mid-stroke, face hidden by the water, cap and goggles, seen from above | سباحة، مسبح، بطولة | swimming, pool, championship
08-cycling | Group of cyclists seen from behind on a Lebanese coastal road, sea on one side, plain jerseys | دراجات، سباق، ساحل | cycling, race, coast
09-trophy | Plain gold trophy without engraving on a stand, blurred stadium lights behind | كأس، بطل، فوز، نهائي، لقب | trophy, champion, win, final, title
10-fans | Cheering fans seen from behind in a stadium, plain red, white and green clothing, arms raised | جمهور، مشجعين، منتخب لبنان | fans, supporters, crowd
""",
    "weather": """
01-corniche-rain | Heavy rain on the Beirut Corniche, wet pavement reflections, palm trees, a person with an umbrella from behind, grey sea | مطر، أمطار، بيروت، شتاء، منخفض جوي | rain, Beirut, winter, low pressure
02-high-waves | High waves breaking over the old sea wall at Batroun, North Lebanon, dramatic cloudy sky | أمواج، بحر، عاصفة، رياح، ارتفاع الموج | waves, sea, storm, wind
03-cedars-snow | Deep fresh snow on the ancient Cedars of God at Bsharri, soft winter light | ثلوج، الأرز، بشري، تساقط الثلوج | snow, cedars, Bsharri, snowfall
04-fog | Thick fog on the Dahr el Baidar mountain road in Lebanon, dim headlights of a few cars | ضباب، ضهر البيدر، رؤية، طرقات جبلية | fog, Dahr el Baidar, visibility, mountain roads
05-heatwave | Strong summer sun and haze over the Lebanese coast and Beirut's apartment buildings, hot golden air | حر، موجة حر، ارتفاع الحرارة، صيف | heatwave, heat, high temperature, summer
06-clear-sky | Clear deep blue sky over Koura's olive groves, bright mild day | صحو، طقس مستقر، مشمس، ربيع | clear sky, stable weather, sunny
07-lightning | Lightning bolt over the sea off the Lebanese coast at night, town lights along the shore | برق، رعد، عواصف رعدية | lightning, thunder, thunderstorm
08-snow-road | Snowplow clearing a snowy Lebanese mountain road, high snowbanks, village with red roofs behind | جرف الثلوج، طرقات مقطوعة، ثلوج، جليد | snowplow, blocked roads, snow, ice
09-wet-street | Cars driving slowly through shallow rainwater on a Beirut street, splashes, grey daylight, no damage | سيول، أمطار، فيضان، تجمع مياه، سير | flooding, rainwater, street, traffic
10-sunset | Calm sea off the Lebanese coast with a partly cloudy orange sunset, wide view | غيوم، غائم جزئيا، غروب، طقس معتدل | partly cloudy, sunset, mild weather
""",
    "misc": """
01-raouche | The Raouche Pigeon Rocks in Beirut at golden hour, calm sea, wide view | الروشة، بيروت، سياحة | Raouche, Beirut, tourism
02-byblos | Byblos old harbour with small fishing boats and the ancient sea wall, bright day | جبيل، ميناء، سياحة، تراث | Byblos, harbour, tourism, heritage
03-baalbek | The tall Roman columns of the temples of Baalbek, Lebanon, warm evening light, a few visitors far away | بعلبك، آثار، سياحة، ثقافة | Baalbek, ruins, tourism, culture
04-coffee | Lebanese coffee in a small cup beside a brass rakwe pot on a balcony table, Beirut buildings softly blurred behind | قهوة، صباح، منوعات | coffee, morning, lifestyle
05-technology | Close view of hands using a laptop in a Beirut cafe, blurred blank screen, window light | تكنولوجيا، إنترنت، ذكاء اصطناعي | technology, internet, artificial intelligence
06-smartphone | Hand holding a smartphone with a blurred screen on a Lebanese street, shallow depth of field | هاتف، اتصالات، تطبيقات، تواصل اجتماعي | phone, telecom, apps, social media
07-university | Students seen from behind walking through a green university campus in Beirut with stone buildings and the sea in the distance | جامعة، طلاب، شباب، امتحانات | university, students, youth, exams
08-airport | Departures hall of Beirut airport, travellers with luggage seen from behind, blurred blank screens | مطار بيروت، سفر، رحلات، مغتربين | airport, travel, flights, expatriates
09-newsroom | Modern Lebanese newsroom with journalists seen from behind at desks, blurred screens on the wall | أخبار، إعلام، صحافة، عاجل | news, media, journalism, breaking
10-mezze | Lebanese family table full of mezze plates, hands reaching to share food, no faces | مازة، مطبخ لبناني، عائلة، طعام | mezze, Lebanese food, family, cuisine
""",
}


def load():
    scenes = []
    for folder, block in _RAW.items():
        for line in block.strip().splitlines():
            key, desc, ar, en = [part.strip() for part in line.split(" | ")]
            number, name = key.split("-", 1)
            has_flag = desc.startswith("[flag] ")
            scenes.append({
                "id": f"{folder}/{number}", "folder": folder, "number": number,
                "stem": f"{folder}_{number}_{name}",
                "description": desc.removeprefix("[flag] "), "flag": has_flag,
                "keywords_ar": ar, "keywords_en": en,
            })
    return scenes


def prompt_for(scene, note=""):
    parts = ["Scene: " + scene["description"] + ".", STYLE, RULES, FLAG if scene["flag"] else NO_FLAG]
    if note:
        parts.append("Important correction: " + note)
    return "\n\n".join(parts)
