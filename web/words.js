'use strict';
// Maps words in nine languages to the vocabulary the public engine already understands.
// Entry syntax: label first, then synonyms. "word*" also takes any ending, "word+" a German
// adjective ending, "~word" may touch other letters (compounds), "=word" only counts in its own
// interface language, "-word" is shown but left for the engine to read.
const CONCEPTS={
'world.fairy':'fairy','world.coral':'coral','world.oasis':'oasis','world.east-asian':'east-asian','world.outpost':'outpost','world.timber':'timber','world.cloud':'cloud',
'use.bookshop':'bookshop','use.post-office':'post-office','use.music-shop':'music-shop','use.smithy':'smithy','use.herbalist':'herbalist','use.reading-room':'reading-room','use.observatory':'observatory',
'form.jetty':'jetty','form.veranda':'veranda','form.arcade':'arcade','form.pods':'pods','form.reef':'reef','form.treehouse':'treehouse',
'covering.planks':'planks','covering.thatch':'thatch','covering.shell':'shell','covering.leaves':'leaves','covering.tiles':'tiles',
'cover.terracotta':'red','cover.honey':'yellow','cover.foliage':'green','cover.verdigris':'teal','cover.ion':'blue','cover.petal':'pink','cover.slate':'black',
'body.lime':'white','body.brass':'gold','body.oak':'brown',
'size.4':'small','size.7':'large','floor.1':'one-story','floor.2':'two-story',
'roof.vault':'vault','roof.spire':'spire','roof.swept':'swept','roof.terrace':'terrace','roof.module':'module',
'wall.posts':'나무벽','wall.earth':'mud','wall.panels':'metal',
'door.lattice':'살문','door.arch':'archway','door.lock':'airlock',
'windows.lattice':'격자창','windows.arch':'아치창','windows.glass':'glass',
'ornament.pearls':'pearl','ornament.leaves':'잎사귀','ornament.fins':'방열판','ornament.none':'무장식',
'fixture.plants':'planter','fixture.desk':'desk','fixture.chair':'chair','fixture.tools':'tools','fixture.stack':'books',
'without.tiles':'no tiles'
};
const WORDS={
en:{
'world.fairy':'Fairy forest|fairytale|fairy tale|fairies|enchanted forest|magic forest|magical forest|elven',
'world.coral':'Coral kingdom|underwater|undersea|=sea|mermaid',
'world.oasis':'Desert oasis|arabian',
'world.east-asian':'Hanok|east asian|japanese|chinese|korean',
'world.outpost':'Space outpost|space station|outer space|moon base|sci-fi|science fiction|futuristic|=mars',
'world.timber':'Medieval|medieval village|medieval town|half-timbered',
'world.cloud':'Cloud kingdom|clouds',
'use.bookshop':'Bookshop|book shop|book store',
'use.post-office':'Post office',
'use.music-shop':'Music shop|music store|instrument shop|instrument store|musical instruments',
'use.smithy':'Smithy|blacksmith|weapon shop',
'use.herbalist':'Herbalist|apothecary|pharmacy|potion shop|flower shop',
'use.reading-room':'Reading room|study room',
'use.observatory':'Observatory|astronomy',
'form.jetty':'Jetty','form.veranda':'Veranda','form.arcade':'Arcade','form.pods':'Pods','form.reef':'Reef','form.treehouse':'Treehouse|tree house',
'covering.planks':'Planks','covering.thatch':'Thatch|thatched','covering.shell':'Shell|shells|seashells','covering.leaves':'Leaves','covering.tiles':'-Tiles|tiled',
'cover.terracotta':'Red','cover.honey':'Yellow','cover.foliage':'Green','cover.verdigris':'Teal|turquoise','cover.ion':'Blue','cover.petal':'Pink','cover.slate':'Black',
'body.lime':'White','body.brass':'Gold|golden','body.oak':'Brown',
'size.4':'Small|little|cozy','size.7':'Large|big|huge',
'floor.1':'One-story|one story|single-story|single story|one-storey|1-story|1 story','floor.2':'Two-story|two story|two-storey|two storey|two floors|2-story|2 story|2-storey|2 floors',
'roof.vault':'Dome|domed','roof.spire':'Spire|steeple|pointed roof','roof.swept':'Swept roof|curved roof','roof.terrace':'Flat roof','roof.module':'Module roof|modular roof',
'wall.posts':'Timbered walls|wooden walls','wall.earth':'Mud walls|clay walls|earthen walls','wall.panels':'Metal walls|metal panels|steel walls',
'door.lattice':'Lattice door','door.arch':'Archway|arched door','door.lock':'Airlock',
'windows.lattice':'Lattice windows','windows.arch':'Arched windows|arched window','windows.glass':'Glass windows|glass window',
'ornament.pearls':'Pearls','ornament.leaves':'-Foliage','ornament.fins':'Cooling fins|fins','ornament.none':'No ornament|no ornaments|no decoration|unadorned',
'fixture.plants':'Planter|planters|potted plants|flower pots','fixture.desk':'Desk|desks','fixture.chair':'Chair|chairs','fixture.tools':'Tools','fixture.stack':'Book stack|stack of books'
},
ko:{
'world.fairy':'요정 숲|요정의 숲|마법의 숲|마법 숲|동화 속 숲',
'world.coral':'산호 왕국|산호초|바닷속|바다 속|인어',
'world.oasis':'사막 오아시스',
'world.east-asian':'한옥|한옥풍|동양풍|일본풍|중국풍|한국풍',
'world.outpost':'우주 기지|우주기지|우주 정거장|달 기지',
'world.timber':'중세|중세 마을|중세 유럽|중세풍|유럽풍',
'world.cloud':'구름 왕국',
'use.bookshop':'서점|책 가게|책가게',
'use.post-office':'우체국',
'use.music-shop':'악기점|악기 가게|음악 가게',
'use.smithy':'대장간|대장장이|무기점|무기 가게',
'use.herbalist':'약방|약초방|약초 가게|약국|꽃 가게|꽃가게|물약 가게',
'use.reading-room':'독서실|열람실',
'use.observatory':'천문대|관측소',
'form.jetty':'상층 돌출|상층돌출','form.veranda':'툇마루','form.arcade':'회랑','form.pods':'연결 모듈','form.reef':'-산호형','form.treehouse':'나무집|나무 집|트리하우스|트리 하우스',
'covering.planks':'판재','covering.thatch':'초가|초가지붕|초가집','covering.shell':'조개|조개껍데기|조개 껍데기|조개껍질','covering.leaves':'잎 지붕|잎지붕','covering.tiles':'-기와',
'cover.terracotta':'빨간색|붉은색|주황색','cover.honey':'노란색','cover.foliage':'초록색|녹색','cover.verdigris':'청록색','cover.ion':'파란색|파랑|푸른색|하늘색','cover.petal':'분홍색','cover.slate':'검은색|검정',
'body.lime':'흰색|하얀색|흰 벽','body.brass':'황금색|금색','body.oak':'갈색',
'size.4':'작은|소형','size.7':'대형|큰',
'floor.1':'단층|1층짜리|1층','floor.2':'2층|2층짜리|이층집|이층짜리',
'roof.vault':'돔|둥근 지붕','roof.spire':'첨탑|뾰족지붕|뾰족 지붕|뾰족한 지붕','roof.swept':'팔작지붕|곡선 지붕','roof.terrace':'평지붕','roof.module':'모듈 지붕',
'wall.posts':'나무벽|나무 벽|목재 벽','wall.earth':'흙벽|흙 벽','wall.panels':'금속 벽|금속벽',
'door.lattice':'격자문|격자 문','door.arch':'아치문|아치 문|아치형 문','door.lock':'기밀문',
'windows.lattice':'격자창|격자 창','windows.arch':'아치창|아치 창|아치형 창','windows.glass':'유리창|유리 창',
'ornament.pearls':'진주','ornament.leaves':'나뭇잎 장식|잎사귀 장식','ornament.fins':'방열판','ornament.none':'무장식|장식 없는|장식 없이',
'fixture.plants':'화분','fixture.desk':'책상','fixture.chair':'의자','fixture.tools':'공구','fixture.stack':'책더미|책 더미'
},
ja:{
'world.fairy':'妖精の森|妖精の国|妖精|フェアリー|魔法の森|魔法|おとぎの国|おとぎ話|童話|メルヘン|エルフ|森',
'world.coral':'サンゴの王国|珊瑚の王国|サンゴ礁|珊瑚礁|サンゴ|さんご|珊瑚|海底|海中|水中|海の中|海の底|海|人魚',
'world.oasis':'砂漠のオアシス|砂漠|オアシス|アラビア風|アラビア',
'world.east-asian':'東アジア風|和風|日本風|日本家屋|日本|町家|古民家|中華風|中国風|韓国風|韓屋|東洋風|東アジア',
'world.outpost':'宇宙基地|宇宙ステーション|宇宙|近未来|未来|月面基地|火星|SF|サイバー',
'world.timber':'中世|中世の村|中世の町|中世ヨーロッパ|中世風|ヨーロッパ風|ヨーロッパ|西洋風|木組みの家',
'world.cloud':'雲の王国|雲の上|雲',
'use.bookshop':'本屋|書店|古本屋|ブックショップ',
'use.post-office':'郵便局',
'use.music-shop':'楽器店|楽器屋|音楽店|楽器|音楽|ギター',
'use.smithy':'鍛冶屋|鍛冶場|鍛冶|武器屋',
'use.herbalist':'薬草店|薬草屋|薬屋|薬局|薬草|ポーション屋|ポーション|花屋|錬金術',
'use.reading-room':'読書室|図書館|図書室|自習室|読書',
'use.observatory':'天文台|天文|天体観測|星座|望遠鏡',
'form.jetty':'上階の張り出し|張り出し|せり出し','form.veranda':'縁側|ベランダ','form.arcade':'回廊|アーケード','form.pods':'連結モジュール|ポッド','form.reef':'サンゴ型|珊瑚型','form.treehouse':'ツリーハウス|木の上の家|樹上の家',
'covering.planks':'板葺き|板ぶき','covering.thatch':'茅葺き|茅葺|茅ぶき|かやぶき|藁葺き|わらぶき','covering.shell':'貝殻|貝がら|貝','covering.leaves':'葉の屋根|葉っぱの屋根|木の葉の屋根','covering.tiles':'瓦|瓦屋根|瓦葺き|かわら',
'cover.terracotta':'赤|赤い|赤色|朱色|オレンジ色|オレンジ','cover.honey':'黄色|黄色い|イエロー','cover.foliage':'緑|緑色|グリーン','cover.verdigris':'青緑|青緑色|ターコイズ','cover.ion':'=青|青い|青色|青の|水色|空色|紺色|ブルー','cover.petal':'ピンク|ピンク色|桃色','cover.slate':'黒|黒い|黒色|ブラック',
'body.lime':'白|白い|白色|白壁|ホワイト','body.brass':'金色|黄金|ゴールド','body.oak':'茶色|茶色い|ブラウン',
'size.4':'小さな|小さい|小型|こぢんまりした','size.7':'大きな|大きい|大型|広い|広々とした',
'floor.1':'平屋|平屋建て|一階建て|1階建て','floor.2':'2階建て|二階建て|2階|二階',
'roof.vault':'ドーム|ドーム型|丸屋根|丸い屋根','roof.spire':'尖塔|とんがり屋根|尖った屋根','roof.swept':'反り屋根|入母屋屋根|入母屋','roof.terrace':'平らな屋根|平屋根|陸屋根','roof.module':'モジュール屋根|モジュール',
'wall.posts':'木の壁|木造|木壁|板壁','wall.earth':'土壁|土の壁','wall.panels':'金属の壁|金属|メタル|鉄の壁',
'door.lattice':'格子戸|格子扉','door.arch':'アーチ扉|アーチドア|アーチ型の扉|アーチの扉|アーチ','door.lock':'エアロック|気密扉',
'windows.lattice':'格子窓','windows.arch':'アーチ窓|アーチ型の窓','windows.glass':'ガラス窓|ガラス',
'ornament.pearls':'真珠|パール','ornament.leaves':'葉の飾り|葉飾り','ornament.fins':'放熱フィン|フィン|放熱板','ornament.none':'飾りなし|装飾なし|無装飾',
'fixture.plants':'植木鉢|鉢植え|プランター','fixture.desk':'=机|書き物机|勉強机|デスク','fixture.chair':'椅子|いす|イス','fixture.tools':'工具|道具','fixture.stack':'本の山|積まれた本|積み重ねた本',
'without.tiles':'瓦なし|瓦無し|瓦屋根なし|瓦を使わない|瓦は使わない|瓦以外|瓦ではない|瓦じゃない'
},
'zh-Hant':{
'world.fairy':'精靈森林|妖精森林|童話森林|魔法森林|仙女森林|童話|魔法|精靈|妖精|仙女|森林',
'world.coral':'珊瑚王國|珊瑚|海底世界|海底|水下|海洋|大海|人魚|美人魚',
'world.oasis':'沙漠綠洲|沙漠|綠洲|阿拉伯',
'world.east-asian':'東方古風|東方|古風|中式|中國風|日式|和風|韓屋|韓式|東亞',
'world.outpost':'太空基地|太空站|太空|宇宙|未來|科幻|火星|月球基地|賽博龐克',
'world.timber':'中世紀|中世紀村莊|歐洲|歐式|西式',
'world.cloud':'雲朵王國|雲端|雲朵|雲上|雲',
'use.bookshop':'書店|書鋪|書局',
'use.post-office':'郵局',
'use.music-shop':'樂器行|樂器店|音樂店|樂器|音樂|吉他',
'use.smithy':'鐵匠鋪|鐵匠舖|鐵匠|打鐵鋪|武器店',
'use.herbalist':'藥草店|草藥店|草藥鋪|藥鋪|藥店|藥局|藥房|藥水店|藥水|花店|煉金術',
'use.reading-room':'閱覽室|閱讀室|圖書館|自習室|閱讀',
'use.observatory':'天文臺|天文台|觀星臺|觀星台|天文|觀星|望遠鏡|星座',
'form.jetty':'懸挑樓層|懸挑|出挑','form.veranda':'簷廊|外廊|門廊','form.arcade':'拱廊|迴廊','form.pods':'連接艙|艙體','form.reef':'珊瑚造型|珊瑚形','form.treehouse':'樹屋',
'covering.planks':'木板','covering.thatch':'茅草|茅草屋頂|稻草','covering.shell':'貝殼','covering.leaves':'樹葉屋頂|葉片屋頂','covering.tiles':'瓦片|瓦屋頂|瓦頂|瓦',
'cover.terracotta':'紅色|紅|橘色|橙色','cover.honey':'黃色|黃','cover.foliage':'綠色|綠','cover.verdigris':'藍綠色|青綠色','cover.ion':'藍色|藍|天藍色|深藍色','cover.petal':'粉紅色|粉紅|粉色','cover.slate':'黑色|黑',
'body.lime':'白色|白牆|白','body.brass':'金色|黃金','body.oak':'棕色|褐色|咖啡色',
'size.4':'小型|小巧|=小','size.7':'大型|巨大|寬敞|=大',
'floor.1':'單層|一層樓|一層|1層|平房','floor.2':'兩層|兩層樓|二層樓|二層|雙層|2層',
'roof.vault':'圓頂|穹頂|圓屋頂','roof.spire':'尖塔|尖頂|尖屋頂','roof.swept':'飛簷|歇山頂|曲面屋頂','roof.terrace':'平屋頂|平頂','roof.module':'模組屋頂|模組化屋頂',
'wall.posts':'木牆|木造','wall.earth':'土牆|夯土牆','wall.panels':'金屬牆|金屬|鋼鐵',
'door.lattice':'格子門','door.arch':'拱門|拱形門','door.lock':'氣密門|氣閘',
'windows.lattice':'格子窗|花窗','windows.arch':'拱形窗|拱窗','windows.glass':'玻璃窗|玻璃',
'ornament.pearls':'珍珠','ornament.leaves':'葉飾|葉子裝飾|藤蔓','ornament.fins':'散熱鰭片|散熱片|鰭片','ornament.none':'無裝飾|沒有裝飾|不要裝飾',
'fixture.plants':'盆栽|花盆','fixture.desk':'書桌|桌子','fixture.chair':'椅子','fixture.tools':'工具','fixture.stack':'書堆|一堆書|一疊書',
'without.tiles':'不要瓦片|不要瓦|無瓦片|無瓦|沒有瓦片|沒有瓦|不用瓦片|不用瓦'
},
'zh-Hans':{
'world.fairy':'精灵森林|妖精森林|童话森林|魔法森林|仙女森林|童话|魔法|精灵|妖精|仙女|森林',
'world.coral':'珊瑚王国|珊瑚|海底世界|海底|水下|海洋|大海|人鱼|美人鱼',
'world.oasis':'沙漠绿洲|沙漠|绿洲|阿拉伯',
'world.east-asian':'东方古风|东方|古风|中式|中国风|日式|和风|韩屋|韩式|东亚',
'world.outpost':'太空基地|空间站|太空|宇宙|未来|科幻|火星|月球基地|赛博朋克',
'world.timber':'中世纪|中世纪村庄|欧洲|欧式|西式',
'world.cloud':'云朵王国|云端|云朵|云上|云',
'use.bookshop':'书店|书铺|书屋',
'use.post-office':'邮局',
'use.music-shop':'乐器店|乐器行|琴行|音乐店|乐器|音乐|吉他',
'use.smithy':'铁匠铺|铁匠|打铁铺|武器店',
'use.herbalist':'药草店|草药店|草药铺|药铺|药店|药房|药水店|药水|花店|炼金术',
'use.reading-room':'阅览室|阅读室|图书馆|自习室|阅读',
'use.observatory':'天文台|观星台|天文|观星|望远镜|星座',
'form.jetty':'悬挑楼层|悬挑|出挑','form.veranda':'檐廊|外廊|门廊','form.arcade':'拱廊|回廊','form.pods':'连接舱|舱体','form.reef':'珊瑚造型|珊瑚形','form.treehouse':'树屋',
'covering.planks':'木板','covering.thatch':'茅草|茅草屋顶|稻草','covering.shell':'贝壳','covering.leaves':'树叶屋顶|叶片屋顶','covering.tiles':'瓦片|瓦屋顶|瓦顶|瓦',
'cover.terracotta':'红色|红|橘色|橙色','cover.honey':'黄色|黄','cover.foliage':'绿色|绿','cover.verdigris':'蓝绿色|青绿色','cover.ion':'蓝色|蓝|天蓝色|深蓝色','cover.petal':'粉红色|粉红|粉色','cover.slate':'黑色|黑',
'body.lime':'白色|白墙|白','body.brass':'金色|黄金','body.oak':'棕色|褐色|咖啡色',
'size.4':'小型|小巧|=小','size.7':'大型|巨大|宽敞|=大',
'floor.1':'单层|一层楼|一层|1层|平房','floor.2':'两层|两层楼|二层楼|二层|双层|2层',
'roof.vault':'圆顶|穹顶|圆屋顶','roof.spire':'尖塔|尖顶|尖屋顶','roof.swept':'飞檐|歇山顶|曲面屋顶','roof.terrace':'平屋顶|平顶','roof.module':'模块屋顶|模块化屋顶',
'wall.posts':'木墙|木造','wall.earth':'土墙|夯土墙','wall.panels':'金属墙|金属|钢铁',
'door.lattice':'格子门','door.arch':'拱门|拱形门','door.lock':'气密门|气闸',
'windows.lattice':'格子窗|花窗','windows.arch':'拱形窗|拱窗','windows.glass':'玻璃窗|玻璃',
'ornament.pearls':'珍珠','ornament.leaves':'叶饰|叶子装饰|藤蔓','ornament.fins':'散热鳍片|散热片|鳍片','ornament.none':'无装饰|没有装饰|不要装饰',
'fixture.plants':'盆栽|花盆','fixture.desk':'书桌|桌子','fixture.chair':'椅子','fixture.tools':'工具','fixture.stack':'书堆|一堆书|一摞书',
'without.tiles':'不要瓦片|不要瓦|无瓦片|无瓦|没有瓦片|没有瓦|不用瓦片|不用瓦'
},
'pt-BR':{
'world.fairy':'Floresta das fadas|floresta de fadas|floresta encantada|floresta mágica|conto de fadas|fadas|fada|élfic*|floresta|bosque',
'world.coral':'Reino de coral|reino dos corais|corais|coral|fundo do mar|mar|oceano|submarin*|subaquátic*|sereia*',
'world.oasis':'Oásis|oásis no deserto|deserto|árabe|árabes',
'world.east-asian':'Leste asiático|asiátic*|oriental|japonês|japonesa|chinês|chinesa|coreano|coreana|hanok',
'world.outpost':'Base espacial|estação espacial|espacial|espaço sideral|cosmos|futurista|futuristas|marte|base lunar|ficção científica|cyberpunk',
'world.timber':'Medieval|vila medieval|aldeia medieval|idade média|enxaimel',
'world.cloud':'Reino das nuvens|nuvens|nuvem',
'use.bookshop':'Livraria|loja de livros|sebo',
'use.post-office':'Correios|agência dos correios|correio',
'use.music-shop':'Loja de música|loja de instrumentos|instrumentos musicais|instrumentos|música|violão|guitarra',
'use.smithy':'Ferraria|ferreiro|forja|loja de armas',
'use.herbalist':'Loja de ervas|herbanário|botica|boticário|farmácia|loja de poções|poções|floricultura|alquimia|alquimista',
'use.reading-room':'Sala de leitura|biblioteca|sala de estudos',
'use.observatory':'Observatório|observatório astronômico|astronomia|telescópio',
'form.jetty':'Andar em balanço|em balanço','form.veranda':'Varanda','form.arcade':'Arcada|arcadas','form.pods':'Módulos conectados|módulos|cápsulas','form.reef':'Recife','form.treehouse':'Casa na árvore',
'covering.planks':'Tábuas|tábua','covering.thatch':'Palha|sapê|telhado de palha','covering.shell':'Conchas|concha','covering.leaves':'Folhas|telhado de folhas','covering.tiles':'Telhas|telha',
'cover.terracotta':'Vermelho|vermelha|vermelhos|vermelhas|laranja','cover.honey':'Amarelo|amarela|amarelos|amarelas','cover.foliage':'Verde|verdes','cover.verdigris':'Verde-azulado|verde-azulada|azul-petróleo|turquesa','cover.ion':'Azul|azuis|azul-marinho|azul-celeste','cover.petal':'Rosa|cor-de-rosa','cover.slate':'Preto|preta|pretos|pretas',
'body.lime':'Branco|branca|brancos|brancas','body.brass':'Dourado|dourada|dourados|douradas|ouro','body.oak':'Marrom|marrons',
'size.4':'Pequeno|pequena|pequenos|pequenas|aconchegante','size.7':'Grande|grandes|enorme|espaçoso|espaçosa',
'floor.1':'Casa térrea|construção térrea|térrea|de um andar|um só andar|1 andar','floor.2':'Dois andares|2 andares|sobrado|dois pavimentos',
'roof.vault':'Cúpula|abóbada|domo','roof.spire':'Pináculo|telhado pontudo|torre pontuda','roof.swept':'Telhado curvo|telhado curvado','roof.terrace':'Telhado plano|laje plana','roof.module':'Telhado modular',
'wall.posts':'Paredes de madeira|parede de madeira','wall.earth':'Paredes de barro|parede de barro|taipa','wall.panels':'Paredes de metal|parede de metal|metal|metálic*|aço',
'door.lattice':'Porta treliçada|porta de treliça','door.arch':'Porta em arco|porta arqueada','door.lock':'Porta hermética|eclusa de ar|câmara de descompressão',
'windows.lattice':'Janelas treliçadas|janela treliçada|janelas de treliça|janela de treliça','windows.arch':'Janelas em arco|janela em arco','windows.glass':'Janelas de vidro|janela de vidro|vidro',
'ornament.pearls':'Pérolas|pérola','ornament.leaves':'Folhagem|enfeites de folhas','ornament.fins':'Aletas de resfriamento|aletas','ornament.none':'Sem enfeites|sem ornamentos|sem decoração',
'fixture.plants':'Floreira|floreiras|vaso de plantas|vasos de plantas|jardineira','fixture.desk':'Escrivaninha|mesa de trabalho|=mesa','fixture.chair':'Cadeira|cadeiras','fixture.tools':'Ferramentas|ferramenta','fixture.stack':'Pilha de livros|pilhas de livros|livros',
'without.tiles':'sem telhas|sem telha'
},
de:{
'world.fairy':'Feenwald|~feenwald|~feen|=fee|zauberwald|~zauberwald|märchenwald|~märchen|märchenhaft+|elfen|elfenwald|magisch+|verzaubert+|wald',
'world.coral':'Korallenreich|~korallen|koralle|unterwasser|~unterwasser|unterwasserwelt|meer|meeresgrund|ozean|tiefsee|meerjungfrau|meerjungfrauen',
'world.oasis':'Wüstenoase|oase|oasen|~wüsten|wüste|arabisch+',
'world.east-asian':'Ostasien|asien|ostasiatisch+|asiatisch+|fernöstlich+|japanisch+|chinesisch+|koreanisch+|hanok',
'world.outpost':'Weltraumbasis|~weltraum|weltall|raumstation|mondbasis|futuristisch+|zukunft|science-fiction|cyberpunk|mars',
'world.timber':'Mittelalter|~mittelalter|mittelalterlich+|mittelalterdorf|fachwerk|~fachwerk|fachwerkhaus',
'world.cloud':'Wolkenreich|~wolken|wolke',
'use.bookshop':'Buchladen|~buchladen|~buchhandlung|~buchgeschäft|~bücherladen|antiquariat',
'use.post-office':'Postamt|~postamt|postfiliale|poststelle|=post',
'use.music-shop':'Musikladen|~musikladen|~musikgeschäft|~musikhaus|~instrumentenladen|musikinstrumente|instrumente|musik|gitarre|gitarren',
'use.smithy':'Schmiede|~schmiede|schmied|waffenladen|~waffenladen',
'use.herbalist':'Kräuterladen|~kräuterladen|kräuter|kräuterhändler|~apotheke|~zaubertrank|zaubertränke|~blumenladen|~blumengeschäft|florist|alchemist|alchemie',
'use.reading-room':'Lesesaal|~lesesaal|~lesezimmer|~leseraum|~lesestube|~bibliothek|~bücherei',
'use.observatory':'Sternwarte|~sternwarte|~observatorium|astronomie|teleskop|sternbilder',
'form.jetty':'Auskragung|auskragend+|überhängendes obergeschoss','form.veranda':'Veranda|~veranda','form.arcade':'Arkaden|arkade|arkadengang|laubengang','form.pods':'Verbundene Module|=module|modulen|kapseln','form.reef':'Riff|riffform','form.treehouse':'Baumhaus|~baumhaus',
'covering.planks':'Holzbretter|holzbrettern|bretter|brettern|planken','covering.thatch':'Reet|~reetdach|reetgedeckt+|~strohdach|strohgedeckt+|stroh','covering.shell':'Muscheln|muschel|muscheldach','covering.leaves':'Blätterdach|blätter|blättern','covering.tiles':'Dachziegel|dachziegeln|ziegel|ziegeln|ziegeldach',
'cover.terracotta':'Rot|rot+|orange|orangefarben+','cover.honey':'Gelb|gelb+','cover.foliage':'Grün|grün+','cover.verdigris':'Türkis|türkisfarben+|blaugrün+','cover.ion':'Blau|blau+|hellblau+|dunkelblau+|himmelblau+','cover.petal':'Rosa|rosafarben+|pinkfarben+','cover.slate':'Schwarz|schwarz+',
'body.lime':'Weiß|weiß+|weiss+','body.brass':'Gold|golden+|goldfarben+','body.oak':'Braun|braun+',
'size.4':'Klein|klein+|winzig+|gemütlich+','size.7':'Groß|groß+|gross+|riesig+|geräumig+',
'floor.1':'Einstöckig|einstöckig+|eingeschossig+|ebenerdig+|1-stöckig+','floor.2':'Zweistöckig|zweistöckig+|zweigeschossig+|2-stöckig+|zwei stockwerke|zwei stockwerken|zwei etagen',
'roof.vault':'Kuppel|~kuppel|~kuppeldach|kuppeln','roof.spire':'Spitzdach|~spitzdach|turmspitze|spitzes dach|spitzem dach','roof.swept':'Geschwungenes Dach|geschwungen+','roof.terrace':'Flachdach|~flachdach|flaches dach|flachem dach','roof.module':'Moduldach|modulares dach|modularem dach',
'wall.posts':'Holzwände|holzwänden|holzwand','wall.earth':'Lehmwände|lehmwänden|lehmwand|lehm','wall.panels':'Metallwände|metallwänden|metallwand|metall|stahl',
'door.lattice':'Gittertür|gittertüren','door.arch':'Bogentür|rundbogentür|torbogen','door.lock':'Luftschleuse|schleuse',
'windows.lattice':'Gitterfenster|gitterfenstern|sprossenfenster|sprossenfenstern','windows.arch':'Bogenfenster|bogenfenstern|rundbogenfenster|rundbogenfenstern','windows.glass':'Glasfenster|glasfenstern|glas',
'ornament.pearls':'Perlen|perle','ornament.leaves':'Blattschmuck|laubwerk|blattwerk','ornament.fins':'Kühlrippen','ornament.none':'Ohne Verzierung|ohne verzierungen|ohne schmuck|schmucklos+',
'fixture.plants':'Blumenkasten|blumenkästen|blumentopf|blumentöpfe|blumentöpfen|topfpflanzen','fixture.desk':'Schreibtisch|schreibtische|schreibtischen','fixture.chair':'Stuhl|stühle|stühlen','fixture.tools':'Werkzeuge|werkzeug|werkzeugen','fixture.stack':'Bücherstapel|stapel bücher|bücher|büchern',
'without.tiles':'ohne ziegel|ohne dachziegel|ohne ziegeldach|keine ziegel|keine dachziegel'
},
fr:{
'world.fairy':'Forêt féerique|forêt des fées|forêt enchantée|forêt magique|conte de fées|fées|=fée|féerique|féeriques|elfique|elfiques|forêt',
'world.coral':'Royaume de corail|corail|coraux|fond marin|fonds marins|sous-marin|sous-marine|sous la mer|sous l\'eau|océan|mer|sirène|sirènes',
'world.oasis':'Oasis du désert|oasis dans le désert|désert|arabe|arabes',
'world.east-asian':'Asie de l’Est|asie orientale|asiatique|asiatiques|extrême-orient|japonais|japonaise|chinois|chinoise|coréen|coréenne|hanok',
'world.outpost':'Base spatiale|station spatiale|spatial|spatiale|espace sidéral|cosmos|futuriste|futuristes|science-fiction|base lunaire|planète mars|cyberpunk',
'world.timber':'Médiéval|médiévale|médiévaux|médiévales|village médiéval|moyen âge|moyen-âge|colombages|à colombages',
'world.cloud':'Royaume des nuages|nuages|nuage',
'use.bookshop':'Librairie|boutique de livres|bouquiniste',
'use.post-office':'Bureau de poste|la poste|=poste',
'use.music-shop':'Magasin de musique|magasin d\'instruments|boutique d\'instruments|instruments de musique|luthier|lutherie|musique|guitare|guitares',
'use.smithy':'Forge|forgeron|armurerie|boutique d\'armes',
'use.herbalist':'Herboristerie|herboriste|apothicaire|pharmacie|boutique de potions|potions|fleuriste|alchimiste|alchimie',
'use.reading-room':'Salle de lecture|bibliothèque|salle d\'étude',
'use.observatory':'Observatoire|observatoire astronomique|astronomie|télescope',
'form.jetty':'Encorbellement|étage en encorbellement|en encorbellement','form.veranda':'Véranda','form.arcade':'Arcades|arcade|galerie à arcades','form.pods':'Modules reliés|modules|capsules','form.reef':'Récif|récif corallien','form.treehouse':'Cabane dans un arbre|cabane dans les arbres|cabane perchée|maison dans un arbre',
'covering.planks':'Planches|planche','covering.thatch':'Chaume|toit de chaume|chaumière|chaumières|paille','covering.shell':'Coquillages|coquillage|coquilles|coquille','covering.leaves':'Feuilles|toit de feuilles','covering.tiles':'Tuiles|tuile',
'cover.terracotta':'Rouge|rouges|orange','cover.honey':'Jaune|jaunes','cover.foliage':'Vert|verte|verts|vertes','cover.verdigris':'Bleu-vert|bleu canard|turquoise','cover.ion':'Bleu|bleue|bleus|bleues|bleu ciel|bleu marine','cover.petal':'=Rose|=roses','cover.slate':'Noir|noire|noirs|noires',
'body.lime':'Blanc|blanche|blancs|blanches','body.brass':'Doré|dorée|dorés|dorées','body.oak':'Marron|marrons|brun|brune|bruns|brunes',
'size.4':'Petit|petite|petits|petites|minuscule','size.7':'Grand|grande|grands|grandes|immense|vaste',
'floor.1':'Plain-pied|de plain-pied|un seul niveau|un niveau|1 niveau','floor.2':'Deux niveaux|2 niveaux|à étage|un étage|1 étage',
'roof.vault':'Dôme|coupole|voûte','roof.spire':'Flèche|toit pointu|toit en pointe','roof.swept':'Toit courbe|toit incurvé|toit recourbé','roof.terrace':'Toit plat|toit-terrasse','roof.module':'Toit modulaire',
'wall.posts':'Murs en bois|mur en bois|murs de bois','wall.earth':'Murs en terre|mur en terre|torchis|pisé','wall.panels':'Murs en métal|mur en métal|métal|métallique|métalliques|acier',
'door.lattice':'Porte à croisillons|porte à claire-voie','door.arch':'Porte voûtée|porte en arc|porte cintrée','door.lock':'Sas|sas étanche',
'windows.lattice':'Fenêtres à croisillons|fenêtre à croisillons','windows.arch':'Fenêtres cintrées|fenêtre cintrée|fenêtres en arc|fenêtre en arc','windows.glass':'Fenêtres vitrées|fenêtre vitrée|vitres|verre',
'ornament.pearls':'Perles|perle','ornament.leaves':'Feuillage|feuillages','ornament.fins':'Ailettes','ornament.none':'Sans ornement|sans ornements|sans décoration|sans décor',
'fixture.plants':'Jardinière|jardinières|pot de fleurs|pots de fleurs|plantes en pot','fixture.desk':'=Bureau|table de travail','fixture.chair':'Chaise|chaises','fixture.tools':'Outils|outil','fixture.stack':'Pile de livres|piles de livres|livres',
'without.tiles':'sans tuiles|sans tuile|pas de tuiles'
},
es:{
'world.fairy':'Bosque de hadas|bosque de las hadas|bosque encantado|bosque mágico|cuento de hadas|hadas|hada|élfic*|bosque',
'world.coral':'Reino de coral|reino del coral|corales|coral|fondo del mar|bajo el mar|mar|océano|submarin*|sirena|sirenas',
'world.oasis':'Oasis en el desierto|oasis del desierto|desierto|árabe|árabes',
'world.east-asian':'Asia oriental|asiátic*|oriental|japonés|japonesa|chino|=china|coreano|coreana|hanok',
'world.outpost':'Base espacial|estación espacial|espacial|espacio exterior|cosmos|futurista|futuristas|marte|base lunar|ciencia ficción|ciberpunk',
'world.timber':'Medieval|pueblo medieval|aldea medieval|edad media|entramado de madera',
'world.cloud':'Reino de nubes|reino de las nubes|nubes|nube',
'use.bookshop':'Librería|tienda de libros',
'use.post-office':'Oficina de correos|correos|correo',
'use.music-shop':'Tienda de música|tienda de instrumentos|instrumentos musicales|instrumentos|música|guitarra|guitarras',
'use.smithy':'Herrería|herrero|forja|fragua|tienda de armas|armería',
'use.herbalist':'Herbolario|tienda de hierbas|hierbas|herboristería|botica|boticario|farmacia|tienda de pociones|pociones|floristería|florería|alquimista|alquimia',
'use.reading-room':'Sala de lectura|biblioteca|sala de estudio',
'use.observatory':'Observatorio|observatorio astronómico|astronomía|telescopio',
'form.jetty':'Voladizo|planta en voladizo','form.veranda':'Veranda|porche','form.arcade':'Arcada|arcadas|soportales','form.pods':'Módulos conectados|módulos|cápsulas','form.reef':'Arrecife','form.treehouse':'Casa del árbol|casa en el árbol|casa en un árbol',
'covering.planks':'Tablones|tablas','covering.thatch':'Paja|techo de paja|tejado de paja','covering.shell':'Conchas|concha','covering.leaves':'Hojas|tejado de hojas|techo de hojas','covering.tiles':'Tejas|teja',
'cover.terracotta':'Rojo|roja|rojos|rojas|naranja','cover.honey':'Amarillo|amarilla|amarillos|amarillas','cover.foliage':'Verde|verdes','cover.verdigris':'Verde azulado|verde azulada|turquesa','cover.ion':'Azul|azules|azul marino|azul cielo','cover.petal':'Rosa|rosado|rosada','cover.slate':'Negro|negra|negros|negras',
'body.lime':'Blanco|blanca|blancos|blancas','body.brass':'Dorado|dorada|dorados|doradas|oro','body.oak':'Marrón|marrones',
'size.4':'Pequeño|pequeña|pequeños|pequeñas|acogedor|acogedora','size.7':'Grande|grandes|gran|enorme|amplio|amplia',
'floor.1':'Edificio de una planta|de una planta|una sola planta|un piso|de 1 planta|1 piso','floor.2':'Edificio de dos plantas|dos plantas|dos pisos|2 plantas|2 pisos',
'roof.vault':'Cúpula|bóveda|domo','roof.spire':'Chapitel|tejado puntiagudo|techo puntiagudo','roof.swept':'Tejado curvo|techo curvo','roof.terrace':'Tejado plano|techo plano|azotea','roof.module':'Tejado modular|techo modular',
'wall.posts':'Paredes de madera|pared de madera','wall.earth':'Paredes de barro|pared de barro|adobe','wall.panels':'Paredes de metal|pared de metal|metal|metálic*|acero',
'door.lattice':'Puerta de celosía|puerta con celosía','door.arch':'Puerta en arco|puerta de arco','door.lock':'Puerta hermética|esclusa de aire',
'windows.lattice':'Ventanas de celosía|ventana de celosía|ventanas con celosía','windows.arch':'Ventanas en arco|ventana en arco|ventanas de arco','windows.glass':'Ventanas de cristal|ventana de cristal|ventanas de vidrio|vidrio|cristal',
'ornament.pearls':'Perlas|perla','ornament.leaves':'Follaje|adornos de hojas','ornament.fins':'Aletas de refrigeración|aletas','ornament.none':'Sin adornos|sin ornamentos|sin decoración',
'fixture.plants':'Jardinera|jardineras|maceta|macetas','fixture.desk':'Escritorio|escritorios|=mesa','fixture.chair':'Silla|sillas','fixture.tools':'Herramientas|herramienta','fixture.stack':'Pila de libros|pilas de libros|libros',
'without.tiles':'sin tejas|sin teja'
}};
// Articles, particles and "roof": reported words would only be noise. Never list negations here.
const FILLER={
en:'a|an|the|with|in|of|on|at|to|and|for|roof',ko:'의|이|가|을|를|은|는|에|과|와|로|으로|있는|지붕|지은|얹은|올린|덮은',
ja:'の|と|な|に|で|を|は|が|も|へ|ある|した|付き|つき|さん|風|屋根|型|建ての','zh-Hant':'的|和|與|在|裡|裏|中|有|之|座|間|家|棟|一|個|帶|屋頂','zh-Hans':'的|和|与|在|里|中|有|之|座|间|家|栋|一|个|带|屋顶',
'pt-BR':'um|uma|o|a|os|as|de|do|da|dos|das|com|e|em|na|no|nas|nos|num|numa|para|ao|à|telhado',
de:'ein|eine|einen|einem|einer|eines|der|die|das|dem|den|des|mit|im|in|am|an|auf|und|von|vom|aus|für|dach',
fr:"un|une|le|la|les|l'|d'|d'un|d'une|de|du|des|avec|et|à|au|aux|dans|en|sur|pour|toit",
es:'un|una|el|la|los|las|de|del|con|y|en|para|al|a|tejado|techo'
};
const CJK=/[\u1100-\u11ff\u3040-\u30ff\u3130-\u318f\u3400-\u9fff\uac00-\ud7a3]/;
const LETTER=/[\p{L}\p{N}]/u;
const touches=c=>!!c&&LETTER.test(c)&&!CJK.test(c);
// Length-preserving: positions in the folded text match the original.
function fold(text){
  let out='';
  for(const c of text.split('')){
    let k=c>='\uff01'&&c<='\uff5e'?String.fromCharCode(c.charCodeAt(0)-0xfee0):c==='\u3000'?' ':c==='’'?"'":c;
    if(/[\u00c0-\u024f]/.test(k))k=k.normalize('NFD')[0];
    k=k.toLowerCase();out+=k.length===1?k:c;
  }
  return out;
}
const lexicon={};
function entries(language){
  if(lexicon[language])return lexicon[language];
  const seen=new Map(),order=[language,...Object.keys(WORDS).filter(l=>l!==language)];
  for(const l of order)for(const [concept,list] of Object.entries(WORDS[l]))for(let word of list.split('|')){
    if(word[0]==='-')continue;
    if(word[0]==='='){if(l!==language)continue;word=word.slice(1)}
    const loose=word[0]==='~';if(loose)word=word.slice(1);
    const tail='*+'.includes(word.at(-1))?word.at(-1):'';if(tail)word=word.slice(0,-1);
    word=fold(word.normalize('NFC'));
    const id=word+tail+loose;
    if(!seen.has(id))seen.set(id,{word,tail,loose,concept});
  }
  const index=new Map();
  for(const e of [...seen.values()].sort((a,b)=>b.word.length-a.word.length)){
    if(!index.has(e.word[0]))index.set(e.word[0],[]);
    index.get(e.word[0]).push(e);
  }
  return lexicon[language]=index;
}
function label(concept,language){return WORDS[language][concept]?.split('|')[0].replace(/^[-=~]/,'')}
// Returns the engine prompt plus the user's own words, so nothing is dropped silently.
function understand(input,language){
  const text=input.normalize('NFC').replace(/\s+/g,' ').trim(),plain=fold(text),index=entries(language);
  const parts=[],own={},used=new Set();
  let raw='',i=0;
  const flush=()=>{if(raw.trim())parts.push({raw:raw.trim()});raw=''};
  while(i<text.length){
    let hit;
    for(const e of index.get(plain[i])||[]){
      if(!plain.startsWith(e.word,i))continue;
      let end=i+e.word.length;
      if(e.tail==='*')while(touches(plain[end]))end++;
      if(e.tail==='+')end+=plain.slice(end).match(/^(?:e[nmrs]?)(?![\p{L}\p{N}])/u)?.[0].length||0;
      if(!e.loose&&(touches(plain[i])&&touches(plain[i-1])||touches(plain[end-1])&&touches(plain[end])))continue;
      hit={concept:e.concept,end};break;
    }
    if(!hit){raw+=text[i++];continue}
    flush();
    const token=CONCEPTS[hit.concept];
    if(!used.has(hit.concept)){used.add(hit.concept);own[token]=text.slice(i,hit.end);parts.push({token})}
    i=hit.end;
  }
  flush();
  // Longer engine words must not push a valid description past the engine's 600 characters.
  const dropped=[],join=()=>parts.map(p=>p.token||p.raw).join(' ');
  while(join().length>600){
    const at=parts.findLastIndex(p=>p.raw);
    dropped.unshift(parts.splice(at<0?-1:at,1)[0]);
  }
  return {prompt:join(),text,own,used:[...used],dropped:dropped.map(p=>p.raw||own[p.token])};
}
// Turns the engine's fixed Korean notes into the interface language.
const NOTES={
'기본 골조는 요정 숲으로 가정했습니다.':'noteFairy',
'구름 왕국은 기존 산호형 골조에 흰 벽과 하늘색을 조합합니다. 구름 자체는 그리지 않습니다.':'noteCloud',
'세부 지정으로 맞춤 골조 사용 · 목조 기본형은 첨탑으로 변환':'noteFrame',
'전시형 창에는 별도 가구를 추가할 수 없습니다.':'noteDisplay',
'원작 세계관 고정 · 용도와 규모만 변경':'noteFixed'
};
const MATCHED='인식한 표현 · ',IGNORED='해석하지 않은 부분 · ';
function wording(value,language,read){
  const options=Object.keys(CONCEPTS).filter(c=>c.slice(c.indexOf('.')+1)===value);
  const concept=options.find(c=>read?.used.includes(c))||options[0];
  return concept?read?.own[CONCEPTS[concept]]||label(concept,language):value;
}
function leftovers(list,read,language){
  const filler=RegExp('^(?:'+FILLER[language]+')'+(CJK.test(FILLER[language])?'+':'')+'$','iu');
  const words=list.split(' ').flatMap(w=>{
    if(Object.hasOwn(read.own,w))return [read.own[w]];
    const at=read.text.toLowerCase().indexOf(w);
    return [at<0?w:read.text.slice(at,at+w.length)];
  });
  return [...words,...read.dropped].map(w=>w.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}'’]+$/gu,'')).filter(w=>w&&!filler.test(w));
}
function explain(notes,read,language,text){
  const out=[];let rest='';
  for(const note of notes){
    if(note.startsWith(IGNORED))rest=note.slice(IGNORED.length);
    else if(note.startsWith(MATCHED))out.push(text('matched',{list:note.slice(MATCHED.length).split(' / ').map(v=>wording(v,language,read)).join(' / ')}));
    else out.push(NOTES[note]?text(NOTES[note]):note);
  }
  const words=leftovers(rest,read,language);
  if(words.length)out.push(text('ignored',{list:words.join(language==='ja'||language.startsWith('zh')?'、':', ')}));
  return out;
}
