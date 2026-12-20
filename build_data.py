"""Rebuild the hand-transcribed research dataset. No scraping or network needed."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DATE='2026-12-20'
L='https://tpml.gov.taipei/cp.aspx?n=1F9AED300D314011'
H='https://tpml.gov.taipei/cp.aspx?n=141EFA8D46038957&s=839324A30786DF77'
RULE='https://tpml.gov.taipei/cp.aspx?n=107BEFF4F9BA20D4&s=25CDEF581F472F13'
POWER='https://tpml.gov.taipei/News_toggle.aspx?n=B64082F5678B94B1&sms=D0034AF4F8239B65'
WIFI='https://tpml.gov.taipei/News_Content.aspx?n=2F48EF4A3CE5E062&s=9DF8A89E4C077D44'
BOOKING='https://tpml.gov.taipei/News_Content.aspx?n=CD4793DE89132E89&s=9C9863C2224D9B5A&sms=71AD87982060791E'
rows=[]
cols='id name area type address cost_weekday cost_weekend cost_note wifi outlet cat dog limit_weekday limit_weekend limit_note mon tue wed thu fri sat sun hours_note quiet bright cozy discussion vibe_note source_kind source_urls checked_date'.split()
def add(name,area,typ,addr,cost,price_note,wifi,outlet,cat,dog,limits,limit_note,hours,hours_note,features,vibe_note,kind,urls):
    if isinstance(cost,(int,float,str)): cost=(cost,cost)
    if isinstance(limits,str): limits=(limits,limits)
    if isinstance(hours,str): hours=[hours]*7
    assert len(hours)==7 and len(features)==4
    row=[f'S{len(rows)+1:02d}',name,area,typ,'臺北市'+area+addr,*cost,price_note,wifi,outlet,cat,dog,*limits,limit_note,*hours,hours_note,*features,vibe_note,kind,' | '.join(urls),DATE]
    assert len(row)==len(cols)
    rows.append(dict(zip(cols,row)))
# 30 publicly listed branches with dedicated self-study rooms.
# Laptop areas are recorded from the official location table. Public-power rule applies in designated laptop areas.
libs=[
('民生分館','松山區','敦化北路199巷5號4、5樓',1),
('三民分館','松山區','民生東路五段163-1號5、6樓',0),
('永春分館','信義區','松山路294號3-4樓',1),
('六合分館','信義區','松仁路240巷19號3-5樓',1),
('總館','大安區','建國南路二段125號',1),
('延吉民眾閱覽室','大安區','延吉街236巷17號3、4樓',1),
('中山分館','中山區','松江路367號8樓',1),
('長安分館','中山區','長安西路3號4樓',1),
('王貫英先生紀念圖書館','中正區','汀州路二段265號',1),
('城中分館','中正區','濟南路二段46號3樓',1),
('大同分館','大同區','重慶北路三段318號',1),
('建成分館','大同區','民生西路198-20號4樓',1),
('龍山分館','萬華區','桂林路65巷6號',0),
('西園分館','萬華區','興寧街6號3-6樓',0),
('景美分館','文山區','羅斯福路五段176巷50號2-4樓',0),
('木柵分館','文山區','保儀路13巷3號3、4樓',1),
('萬興分館','文山區','萬壽路27號4-5樓',1),
('文山分館','文山區','興隆路二段160號7-9樓',1),
('南港分館','南港區','南港路一段350號',1),
('舊莊分館','南港區','舊莊街一段91巷11號2-5樓',1),
('內湖分館','內湖區','民權東路六段99號6樓',1),
('東湖分館','內湖區','五分街6號',1),
('西湖分館','內湖區','內湖路一段594號',0),
('葫蘆堵分館','士林區','延平北路五段136巷1號3-9樓',1),
('天母分館','士林區','中山北路七段154巷6號3、4樓',0),
('士林分館','士林區','華聲街17號3、4樓',0),
('稻香分館','北投區','稻香路81號7-9樓',1),
('石牌分館','北投區','明德路208巷5號3-10樓',0),
('清江分館','北投區','公館路198號3樓',1),
('吉利分館','北投區','立農街一段366號5-8樓',1),
]
for name,area,addr,laptop in libs:
    add('北市圖・'+name,area,'公共圖書館',addr,0,'一般館內閱覽免費；不含影印、租借等其他費用。','是' if laptop else '未知','是' if laptop else '未知','未知','未知','依館規','自修席可能需登記或預約；非咖啡廳不限時。',['09:00-17:00']+['08:30-21:00']*5+['09:00-17:00'],'國定假日及每月首個週四休館；整修、預約及特殊公告以館方為準。',(1,'','',0),'館方要求保持安靜，且據點表列有自修室；採光與舒適度未實測，不評分；一般閱覽座不適合交談。'+('據點表列筆電區；依館規在指定區供電，資訊服務含無線網路，實際訊號需確認。' if laptop else '未從據點表確認筆電區設備。'),'官方館方資料',[L,H,RULE,POWER,WIFI,BOOKING])
# Cafes: prices are a documented feasible drink/entry reference, not claimed cheapest.
def cafe(name,area,addr,cost,price,wifi,outlet,cat,dog,lim,limnote,hours,hn,feat,vn,urls,kind='訪客／媒體資料',typ='咖啡廳'):
    add(name,area,typ,addr,cost,price,wifi,outlet,cat,dog,lim,limnote,hours,hn,feat,vn,kind,urls)
cafe('浮光書店','大同區','赤峰街47巷16號2樓',200,'2024 食記手沖200元；一杯飲品低消，非最低價。','是','是','未知','未知','不限時','一杯飲品；部分座位可充電。','12:00-22:00','店家官網常態時間。',(1,1,1,0),'安靜、明亮、書店老宅閱讀氛圍；低聲閱讀為主。',['https://athenabooks.com.tw/contact/','https://catcha-cafes.com/place/illuminationbooks/','https://tw.trip.com/moments/detail/taipei-360-120188970/'],'官方地址時間＋訪客資料','書店咖啡')
cafe('羊毛與花・永康','大安區','永康街37巷12號',150,'2025 食記咖啡約150–190元，低消一飲；以150作參考。','是','是','未知','未知','不限時','平假日不限時，部分靠牆座有插座。','11:00-22:00','2025 食記；商圈網站另列12:00開門，出發前確認。',(1,1,1,1),'日式木質、明亮寬敞；有訪客閱讀及聊天經驗。',['https://ladymoko.com/youmoutoohanacoffee-yongkang/','https://jjtravel.tw/youmoutoohana-coffee/','https://biz.ipickup.com.tw/bizlion/Store/Detail?storeId=5162'])
cafe('貓圖咖啡 CAT.jpg Cafe','大安區','潮州街154號',75,'2025 食記飲品75–150元。','是','是','是','未知','不限時','多個座位可充電。','08:30-17:00','媒體列常態時間；公休另確認。',(1,1,1,''),'食記描述音量較低，有窗邊閱讀區、書籍及店貓。',['https://tenjo.tw/cat-jpgcafe/','https://woman.tvbs.com.tw/lifestyle/59274'])
cafe('雪咖啡 Yuki Coffee','中山區','松江路204巷11號',150,'訪客回報蜂蜜檸檬薄荷150元，低消一杯飲品。','是','是','是','是',('不限時','150'),'平日不限時；假日2.5小時，少量插座。',['休','休','休','16:00-00:00','16:00-00:00','13:00-00:00','13:00-00:00'],'依Fooday時刻，週一至三休；店家公告優先。',('', '',1,''),'訪客描述溫馨、有店貓與店狗；未有足夠採光、安靜或討論證據。',['https://mymarcy.tw/yuki-coffee/','https://fooday.app/zh-TW/spots/Hkt8QRXW3giZGpr2D7rbtJ/menu','https://fooday.app/zh-TW/spots/Hkt8QRXW3giZGpr2D7rbtJ'])
cafe('極簡咖啡館','大安區','泰順街2巷42號','','低消一杯飲品，確切可用價格未取得。','是','是','是','未知',('不限時','180'),'平日不限時，假日3小時；續杯半價。',['休']+['12:00-21:00']*6,'週一休；參考訪客2025更新。',(1,'',1,1),'訪客提及安靜、溫馨，可與朋友聊天；店貓。',['https://vocus.cc/article/6596ba90fd897800013bdc24','https://www.catcafemap.com/zh-tw/cat-cafe/minimal-cafe'])
cafe('CE’ & LIB-RARY 天母店','士林區','中山北路六段217號',(150,250),'工作／閱讀區平日150、假日250元。','是','是','未知','未知','不限時','工作／閱讀區票價，不適用一般餐飲區。','11:00-20:00','2026/12食記；另有時段版本，依店家公告。',(1,1,1,0),'本筆指工作／閱讀區，安靜與採光有支持；聊天需至不同社交區，方案可能不同。',['https://shotfunlady.com/ce-lib-rary/','https://kkmurmur.com/ce-lib-rary-tianmu/'])
cafe('SCOOP LAB. Coffee & Desserts','南港區','南港路一段55號',120,'2026 食記咖啡茶飲120–200元，低消一杯飲料。','是','是','未知','未知','不限時','內用不限時；寵物友善不代表有店貓狗。','10:30-18:30','2026/08食記。',('',1,1,''),'老宅木質風格、二樓自然光；訪客見多人辦公。',['https://hamibobo.tw/scoop-lab/'])
cafe('陋巷咖啡廳 Lost Alley Cafe','南港區','忠孝東路七段487巷5號',140,'2026訪客整理拿鐵130–140元，保守以140參考。','是','是','是','未知','不限時','一杯飲品，部分插座。','13:00-22:00','有不定期公休，出發前看店家公告。',(1,0,1,0),'偏安靜、光線適中，植物與老宅風格；有橘貓。',['https://catcha-cafes.com/place/lost-alley-cafe/','https://evavin.com/shop/lost-alley-cafe-nangang'])
cafe('金福咖啡 JinfuCoffee','文山區','萬隆街13巷14號',150,'2024 訪客點髒髒咖啡150元。','是','是','未知','未知','有限時','來源列有限時，未查到分鐘數。',['11:30-19:30']*5+['13:00-20:30']*2,'平台所列時刻。',(1,0,1,0),'訪客描述安靜、光線中等、空間寬敞；以單人工作為主。',['https://catcha-cafes.com/place/jinfucoffee/'])
cafe('CBC SPACE 景美咖啡圖書館','文山區','景興路193號',150,'媒體曾列150元含飲品，3小時；再次消費另計。','是','是','未知','未知','180','來源為二樓閱讀／辦公方案舊資訊，規則與一樓可能不同。','09:00-20:00','官網二樓雜誌圖書館時間；最晚18:00入場。',(1,1,1,1),'共享工作區可閱讀但可能有線上會議，並非絕對安靜。',['https://cbcspace.com/zh-tw/service/display/52','https://soler.com.tw/coffeeshop_taipei/','https://catcha-cafes.com/place/cbc-space/'],'官方時間＋訪客資料','共享閱讀空間')
cafe('聞山咖啡・景美','文山區','景中街19號',200,'2024 訪客拿鐵200元，已知品項非最低。','是','是','未知','未知','未知','平台標籤有限時但正文稱不限時，2025食記稱不限時；保留未知。','12:00-20:00','平台常態時刻。',(1,0,1,0),'柔和黃光、安靜，偏單人閱讀。',['https://catcha-cafes.com/place/wenshan-cafe/','https://mymarcy.tw/wenshanroasting/'])
cafe('Arthere Café 上樓看看','信義區','忠孝東路五段165巷3弄6號',150,'2026訪客卡布奇諾150元，另有果醋100元；保守以咖啡參考。','是','是','未知','未知','不限時','低消一杯飲品或主餐。','11:30-22:30','2026訪客資料。',('',1,1,1),'工作桌與聊天座位分區，採光良好，音量視客況。',['https://chillpotato.com/taipei-arthere-cafe/','https://dailycheska.com/food/arthere-cafe/'])
cafe('MA CAFE','大安區','敦化南路二段11巷1號',130,'2024 訪客燕麥奶130元，低消一飲。','是','是','未知','未知','不限時','來源列不限時。','09:00-19:30','2025更新之店家資訊欄，文章內舊時間不同。',('',1,1,1),'窗邊座位、寬敞；多人聊天時較吵。',['https://wunweistories.com/food-ma-cafe-20241019/'])
cafe('Hi Hi Coffee','萬華區','西寧南路88-1號',150,'2024訪客拿鐵150元。','是','是','未知','是','不限時','一杯飲料低消；店狗曾被平台記錄。',['11:00-21:00']*4+['11:00-00:00','12:00-00:00','12:00-21:00'],'平台所列時刻。',(0,1,1,1),'平台描述略嘈雜、照明充足、音樂較有活力。',['https://catcha-cafes.com/place/hi-hi-coffee/','https://catcha-cafes.com/contributor/steven%20yang/','https://vocus.cc/article/6976260efd897800014d3f15'])
cafe('漫時生活咖啡館','內湖區','內湖路一段372號',180,'2026食記精品拿鐵180元，低消一飲或餐點。','是','是','未知','未知',('不限時','180'),'平日不限時、假日3小時。','11:00-21:00','2026食記。',('','',1,1),'有工作、聚餐與多人交流空間；未確認安靜程度及採光。',['https://gzifood.com/leisure-time/','https://evanchiny.com/2026101984eat/'])
cafe('Congrats Café','大安區','文昌街49號',210,'2025訪客奶油冰滴210元，非最低價。','是','是','未知','未知',('不限時','150'),'平日不限時，假日2.5小時。',['09:00-20:00']*5+['11:00-20:00']*2,'2026媒體盤點時間。',(1,1,1,''),'老宅沉靜風格，一樓採光明亮。',['https://hamibobo.tw/congrats-cafe/','https://chihling.tw/congratscafe/','https://www.marieclaire.com.tw/lifestyle/taste/94907'])
cafe('靈感咖啡 Vegan Coffee Shop','大安區','新生南路三段84-6號3樓',150,'2026訪客整理美式屬101–150元區間，保守取150。','是','是','未知','未知','150','客滿時2.5小時；視現場可加點延長。',['休','休']+['11:00-19:00']*5,'週一週二休。',(1,1,1,0),'低聲交談要求，大片窗景與安靜閱讀環境。',['https://www.marieclaire.com.tw/lifestyle/taste/94907','https://catcha-cafes.com/place/mydesy-cafe/','https://georgeleelife.com/recommended-cafes-in-taipei-for-digital-nomads-daan-district'])
cafe('Picnic Cafe 野餐咖啡','大安區','溫州街75號',160,'2026食記伯爵紅茶160元，符合飲品低消。','是','是','未知','未知',('不限時','150'),'假日客滿2.5–3小時，採保守150分鐘。','12:00-22:20','2026媒體盤點時間。',('','',1,1),'溫馨鄉村風、桌椅適合久坐，可聊天。',['https://www.marieclaire.com.tw/lifestyle/taste/94907','https://ddnews.com.tw/37662/','https://www.fonfood.com/store/772835'])
cafe('Milk Bar by BKA','松山區','南京東路三段269巷6-1號',170,'2026食記西西里檸檬氣泡咖啡170元。','是','是','是','未知','不限時','有店貓回報，實際在店不保證。',['09:00-21:00']*5+['10:00-18:00']*2,'2026媒體及訪客資料。',('',1,1,1),'淺色木質、多人桌，安靜程度視同時段客人。',['https://roo.cash/blog/taipei-cafe/','https://mibaoma.tw/milkbar-bybka/','https://web-test.kakapengpeng.com/cafe/03980f41-4487-4fd2-b4fe-d3115760126b'])
cafe('Sugar Man Cafe','大安區','和平東路一段87-1號',170,'2022訪客檸檬美式170元；舊價，需重查。','是','是','未知','未知','不限時','低消一飲品；可久坐。','14:00-04:00','跨午夜；不定休，出發前查店家。',(1,0,1,''),'深夜、復古、黃光、書籍與單人座。',['https://www.tatlerasia.com/dining/food/taipei-cafes-romantic-zh-hant','https://www.ptt.cc/bbs/Food/M.1702739878.A.0CE.html'])
assert len(rows)==50 and len({r['area'] for r in rows})==12
with (ROOT/'data/study_spots.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader();w.writerows(rows)
print('Wrote',len(rows),'locations')
