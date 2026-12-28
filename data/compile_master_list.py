# -*- coding: utf-8 -*-
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\yz\Desktop\FYP")
INV = json.loads((ROOT / "data" / "brand_inventory.json").read_text(encoding="utf-8"))
RESULT_DIR = ROOT / "data" / "brand_results"

STATUS_OK = "可用"
STATUS_NO = "不可用"
STATUS_REVIEW = "需要人工審查"


def load_batch_results():
    rows = []
    for name in [
        "batch_01.json",
        "batch_02.json",
        "batch_03.json",
        "batch_04.json",
        "batch_05.json",
        "batch_06.json",
        "batch_07_08.json",
        "batch_07.json",
        "batch_08.json",
        "batch_09.json",
        "batch_10.json",
        "batch_11.json",
        "batch_12.json",
    ]:
        path = RESULT_DIR / name
        if path.exists():
            rows.extend(json.loads(path.read_text(encoding="utf-8")))
    by_brand = {}
    for row in rows:
        by_brand[row["brand"]] = row
    return by_brand


# Holder-level official-site status used for long-tail brands and 無商標 products.
HOLDER_STATUS = {
    "順升實業有限公司": (STATUS_OK, "https://www.yeeontong.com.hk/", "怡安堂官方網店可打開，有產品頁。"),
    "香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)": (STATUS_OK, "https://hungwin.hk/", "鴻運／濟眾堂官網可打開，有產品頁。"),
    "星洲藥業": (STATUS_OK, "https://singaporemedicine.com.hk/", "星洲藥業官網可打開，有產品頁。"),
    "北京製藥廠 (聯益葯業有限公司經營)": (STATUS_OK, "https://lypmedicine.com/shop/", "聯益藥業商店可打開，有產品頁。"),
    "華星製藥有限公司": (STATUS_REVIEW, "https://zh.wahsing.hk/product", "華星官網可打開，但公開頁以類別介紹為主，未見完整產品詳情目錄。"),
    "農本方有限公司": (STATUS_OK, "https://eshop.purapharm.com/", "培力官方網店可打開，有農本方產品頁。"),
    "歐化藥業(香港)有限公司": (STATUS_REVIEW, "https://www.eaglemedicatedoil.com.hk/", "飛鷹／唐太宗品牌站可打開，但歐化名下大量其他商標未在官網列出。"),
    "美利加藥廠有限公司": (STATUS_OK, "http://shop.merika.com.hk/", "美利加商店可打開，有部分品牌目錄。"),
    "星加坡鴻威藥業公司": (STATUS_NO, "https://spheadway.com/", "候選官網本次無法穩定打開產品頁。"),
    "康溢醫藥有限公司": (STATUS_OK, "https://canhealth-pharm.com/products.html", "康溢官網可打開爾康堂產品頁。"),
    "漢方醫藥有限公司": (STATUS_OK, "https://www.hftcm.com/", "漢立方官網產品頁可讀到 HKC。"),
    "萃健貿易發展有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "永明公司 (永盛國際企業有限公司經營)": (STATUS_OK, "https://www.wmm.com.hk/products", "永明官網產品頁可讀到 HKC。"),
    "浦泰有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "香港海天濃縮中藥有限公司": (STATUS_OK, "https://www.hoitin2u.com/", "海天官網可打開，產品頁可讀到 HKC。"),
    "百健堂製藥(香港)有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "景豐香港貿易有限公司": (STATUS_REVIEW, "http://www.gainful.hk/", "公司簡介頁可打開，沒有中成藥產品目錄。"),
    "太和堂製藥(香港)有限公司": (STATUS_OK, "https://www.hinsang.com.hk/", "衍生官網可打開，有產品頁。"),
    "鴻運貿易(國際)有限公司": (STATUS_OK, "https://hungwin.hk/", "鴻運官網可打開，有產品頁。"),
    "香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)": (STATUS_OK, "https://www.hkcct.com.hk/", "千草堂官網可打開，有產品頁。"),
    "東方國際保健品有限公司": (STATUS_REVIEW, "https://www.oihpcl.com/", "公司網站可打開，品牌介紹多、產品詳情少。"),
    "香港回春堂中藥廠 (美國草藥研究有限公司經營)": (STATUS_OK, "https://www.hkhuichuntang.com/", "回春堂網店可打開，有產品頁。"),
    "百草堂(香港)中草藥製造商有限公司": (STATUS_NO, "", "未找到官方產品網站。勿與百草堂有限公司混淆。"),
    "泉昌有限公司": (STATUS_REVIEW, "https://www.chuanchiong.com.hk/", "代理商官網存在，本次產品頁讀取逾時。"),
    "陳日興制葯廠": (STATUS_NO, "", "未找到官方產品網站。"),
    "健力(股份)貿易有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營)": (STATUS_OK, "https://king-crown.com/", "皇冠官網可打開，有產品頁。"),
    "香港生物科技研究院有限公司": (STATUS_OK, "https://www.nutrigreen.com/", "綠養坊官網可打開，有產品頁。"),
    "位元堂藥廠有限公司": (STATUS_OK, "https://www.wyteshop.com/", "位元堂網店產品頁可讀到 HKC。"),
    "華順藥業有限公司": (STATUS_REVIEW, "http://www.wahshunhk.com/", "官網有產品目錄，與部分註冊樣本未能直接對上。"),
    "香港忠信製藥廠": (STATUS_NO, "https://www.hkchungshun.com/", "官網為代工／註冊服務介紹，沒有自有中成藥產品目錄。"),
    "歐美製藥廠有限公司": (STATUS_OK, "https://lamkamsang.com/", "林淦生官網可打開，有產品頁。"),
    "香港陳李濟藥廠有限公司": (STATUS_OK, "https://www.chanlichai.com.hk/", "香港陳李濟官網可打開，有產品頁。"),
    "北京同仁堂香港藥業管理有限公司": (STATUS_REVIEW, "http://tongrentang.com.hk/", "官網可打開，列出中成藥名稱，缺少逐條詳情頁。"),
    "培力(香港)健康產品有限公司": (STATUS_OK, "https://eshop.purapharm.com/", "培力官方網店可打開。"),
    "馬百良葯廠有限公司": (STATUS_OK, "https://www.mapakleung.com/", "馬百良官網可打開，有產品頁。"),
    "維特健靈大藥廠": (STATUS_OK, "https://www.vitagreen.com/", "維特健靈官網可打開，有產品頁。"),
    "星加坡魚尾獅(國際)藥油廠": (STATUS_OK, "https://singapore-merlion.com/", "魚尾獅官網可打開，有中成藥註冊產品目錄。"),
    "余仁生(香港)有限公司": (STATUS_OK, "https://shop.euyansang.com.hk/", "余仁生網店可打開，有產品頁。"),
    "瑞士綠寶大藥廠有限公司": (STATUS_REVIEW, "https://www.thshkshop.com/", "製造商官網為 OEM 介紹；目經產品頁在正神水網店，可讀到 HKC-12333。"),
    "濟生堂製藥廠有限公司": (STATUS_OK, "https://www.chaisentomg.com/", "濟生堂官網可打開，有產品頁。"),
    "海山堂藥業有限公司": (STATUS_OK, "http://www.hysan-pharm.com/", "海山堂官網可打開，有產品目錄。"),
    "嶺南藥廠(香港)有限公司": (STATUS_OK, "http://www.lingnam.hk/", "嶺南官網可打開，有產品頁。"),
    "康富藥業公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "良偉有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "星加坡南洋製藥廠有限公司": (STATUS_REVIEW, "https://www.sgnanyangmed.com/", "製造商官網有產品，與部分香港註冊樣本未能直接對上。"),
    "永康醫藥公司 (冠豐資源有限公司經營)": (STATUS_OK, "https://winghongmedicine.com/", "永康醫藥官網可打開，有產品目錄。"),
    "健臨製藥廠有限公司": (STATUS_REVIEW, "http://www.kinlam.com/", "健臨官網有產品頁，與部分註冊樣本未能直接對上。"),
    "仙然康寶發展有限公司": (STATUS_REVIEW, "https://www.naturalhk.com/shop/", "官網存在，樣本註冊產品未能在本次頁面核對。"),
    "佛慈葯廠有限公司": (STATUS_REVIEW, "https://www.kingworld.com.hk/zh-hant/products/foci/", "金活產品頁本次 403。"),
    "北京同仁堂國藥有限公司": (STATUS_OK, "https://eshop.tongrentangcm.com/", "同仁堂國藥網店可打開，有產品頁。"),
    "京都念慈菴總廠有限公司": (STATUS_OK, "https://www.ninjiom.com/", "念慈菴官網可打開，有產品系列頁。"),
    "科達藥業有限公司": (STATUS_REVIEW, "https://www.pharmtech.com.hk/", "科達官網為包裝／代工介紹，農本方商標產品未在該站列出。"),
    "滙信貿易公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "古林堂藥廠 (大宏貿易有限公司經營)": (STATUS_REVIEW, "https://www.fungwah.com.hk/", "豐華／古林堂網站有產品系列，公開頁未穩定對上全部註冊樣本。"),
    "關東百源堂(靈藥德興堂)聯合藥廠有限公司": (STATUS_OK, "https://www.pakyuentong.com/", "百源堂官網可打開，有產品頁。"),
    "艾爾奇有限公司": (STATUS_NO, "http://www.alagategroup.com/", "官網為註冊顧問服務，沒有青活產品目錄。"),
    "真龍藥業公司": (STATUS_OK, "https://www.chunlung.com/", "真龍官網可打開，有產品頁。"),
    "德泰堂中藥廠有限公司": (STATUS_OK, "https://www.takthaitong.com.hk/", "德泰堂官網產品頁可打開。"),
    "中國中藥有限公司": (STATUS_REVIEW, "https://www.tianjiang.com/", "內地天江網站不能直接當作香港註冊產品目錄。"),
    "香港長春堂藥圃製藥廠": (STATUS_NO, "", "未找到官方產品網站。"),
    "永安藥品貿易有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "養吾堂藥廠有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "永安葯業公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "香港國標檢驗檢測有限公司": (STATUS_NO, "", "持有人為檢測機構，沒有中成藥產品目錄。"),
    "宜利天然保健品有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "恒昌隆藥品有限公司": (STATUS_OK, "https://hk-hcl.com/", "恒昌隆網店可打開，有產品頁。"),
    "李衆勝堂(集團)有限公司": (STATUS_OK, "https://pochaipills.com/", "保濟丸官網品質保證頁可讀到 HKC-00232。"),
    "香港榮燊製藥廠 (長江貿易公司經營)": (STATUS_OK, "https://www.wingsundrugfty.com/", "馮榮太／榮燊官網可打開，有產品頁。"),
    "香港永康製藥有限公司": (STATUS_OK, "https://www.winghonghk.com/", "永康製藥官網可打開，有順心堂目錄。"),
    "佛教華夏中醫學院有限公司": (STATUS_NO, "https://vassarcmc.net/", "學院網站沒有產品頁。"),
    "聯益葯業有限公司": (STATUS_OK, "https://lypmedicine.com/shop/", "聯益商店可打開。"),
    "明華(香港)企業有限公司": (STATUS_OK, "https://www.mingwahshop.com/", "明華網店可打開，長城牌產品頁可讀到註冊編號。"),
    "寶和堂製藥廠有限公司": (STATUS_OK, "https://www.hkpowotong.com/", "寶和堂官網可打開，產品目錄有 HKC。"),
    "京都養生堂製藥廠有限公司": (STATUS_REVIEW, "http://www.hkjdyst.com/", "官網有產品中心，樣本未能全部對上。"),
    "香港陳老二藥廠有限公司": (STATUS_OK, "https://chanloyi.com/", "陳老二官網可打開，有產品頁。"),
    "何知我製藥廠 (鼎發貿易有限公司經營)": (STATUS_NO, "", "未找到官方產品網站。"),
    "偉信(香港)貿易有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "C．T．Y．中藥製藥廠": (STATUS_NO, "", "未找到官方產品網站。"),
    "百成堂藥廠有限公司": (STATUS_NO, "https://www.pakshingtong.com/", "官網本次 403／Cloudflare 擋住。"),
    "黃立光葯業有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "十明堂有限公司": (STATUS_NO, "http://www.solarplus.hk/", "網域為停放頁。"),
    "豐華(香港)公司 (大宏貿易有限公司經營)": (STATUS_REVIEW, "https://www.fungwah.com.hk/", "代理商網站有雲南白藥等產品系列，持有人與品牌關係需人工核對。"),
    "和興白花油藥廠有限公司": (STATUS_OK, "https://www.whiteflower.com/", "白花油官網與網店可打開，有產品頁。"),
    "彭壽堂(香港)有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "梁培基藥廠(澳門)有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "華達藥業有限公司": (STATUS_REVIEW, "https://www.wahtat-hk.com/", "華達網站有部分產品頁。"),
    "奧斯佳(國際)藥業有限公司": (STATUS_REVIEW, "https://oscar-medical.com/", "官網有產品展示，註冊中成藥樣本未能全部對上。"),
    "淮安田七有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "南洋藥廠有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "歐美藥業集團有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "黎昇中藥廠有限公司": (STATUS_OK, "https://laismedicine.com/", "黎氏藥業官網產品頁可讀到 HKC-00266。"),
    "萊特維健藥廠有限公司": (STATUS_REVIEW, "https://www.wrightlifeshop.com/", "網店以保健品為主，註冊中成藥樣本未對上。"),
    "自力製藥廠": (STATUS_NO, "", "未找到官方產品網站。"),
    "香港錦柏堂藥業有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "廣州康和藥業(香港)有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "仁泰葯業有限公司": (STATUS_REVIEW, "https://www.chinayulin.com/", "內地玉林產品頁可打開，香港持有人與包裝需人工核對。"),
    "中日飛達聯合有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "香港同康葯業有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "英吉利製葯廠有限公司": (STATUS_OK, "https://shimalong.hk/", "獅馬龍官網可打開，有產品頁。"),
    "華安藥行": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "天利藥業國際有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "華聲醫藥(香港)有限公司": (STATUS_REVIEW, "https://hk.baofuling.com/", "產品頁可打開，北京寶樹堂與香港持有人關係需人工確認。"),
    "國源國藥(香港)製藥集團有限公司": (STATUS_NO, "", "未找到可核對的香港官方產品目錄。"),
    "貝盛(香港)藥業有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "澳美製藥（中藥）有限公司": (STATUS_REVIEW, "", "需再核對官方產品頁。"),
    "健絡通藥業有限公司": (STATUS_OK, "https://herbalgy.com/", "健絡通官網可打開，有產品頁。"),
    "新加坡李氏科研有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "富華醫藥科技有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "建興隆葯業有限公司": (STATUS_OK, "https://kianhinleong.com.hk/", "建興隆官網可打開，有茶花牌產品頁。"),
    "潮發貿易有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "潮發貿易公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "香港聯華藥業有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "香港漢草堂中藥有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "百草堂有限公司": (STATUS_OK, "https://winsorhealth.com/", "百草堂有限公司官網可打開，有產品頁。"),
    "華寧國產葯品公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "萬山堂大健康有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "三江行": (STATUS_NO, "", "未找到官方產品網站。"),
    "新永安藥業有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "中國神威藥業(香港)有限公司": (STATUS_OK, "https://www.shineway.com.hk/", "神威香港網站可打開，有產品目錄。"),
    "榮昌行(香港)有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "傲然藥業(香港)有限公司": (STATUS_OK, "https://www.sinohk.com/", "中港醫藥／種福堂官網可打開，有產品頁。"),
    "惠華藥業": (STATUS_REVIEW, "https://feifah.com/", "新加坡惠華官網有產品，香港包裝需人工核對。"),
    "香港保和堂製藥有限公司": (STATUS_NO, "http://www.bht123.com/", "候選官網本次無法打開。"),
    "青松藥圃有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "保心安藥廠有限公司": (STATUS_NO, "https://www.posumon.com.hk/", "官網更新中，產品頁 404。"),
    "黃道益活絡油有限公司": (STATUS_OK, "https://www.wongtoyick.com.hk/", "官網可讀到 HKC-01668。"),
    "正官庄六年根商業(上海)有限公司": (STATUS_REVIEW, "https://www.jungkwanjanghk.com/", "香港網店可打開，持有人與網店經營者不完全一致。"),
    "順達行": (STATUS_NO, "", "未找到官方產品網站。"),
    "德盛行實業有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "揚子江(香港)有限公司": (STATUS_REVIEW, "https://www.yangzijiang.com/", "內地集團產品頁有胃蘇顆粒，香港商標護佑需人工確認。"),
    "香港同德堂有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "威斯蘭製藥(香港)有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "黃祥華流行堂藥廠": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "綠島中醫藥國際集團有限公司": (STATUS_NO, "https://www.greenisland.cn/", "網域待售。"),
    "馮滿記藥業有限公司": (STATUS_REVIEW, "https://fungmoonkee.com/", "官網只有介紹，沒有產品頁。"),
    "宜利製藥廠香港有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "李論博士製藥有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "無限極(香港)有限公司": (STATUS_REVIEW, "https://infinitus.com.hk/", "官網以保健品為主，註冊中成藥未在本次頁面逐條核對。"),
    "太和洞藥廠有限公司": (STATUS_OK, "https://www.taiwotung.com/", "太和洞官網可打開，有產品頁。"),
    "虎豹兄弟國際(香港)有限公司": (STATUS_OK, "https://www.tigerbalm.com/hk/", "虎標香港官網可打開，有產品頁。"),
    "香港馬世良堂製藥有限公司": (STATUS_REVIEW, "https://masaileungtong.hk/", "官網首頁可打開，產品概覽頁本次 404。"),
    "日本和漢藥研究社有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "吉星堂有限公司": (STATUS_OK, "https://www.keyspeutic.com/", "吉星堂官網可打開，產品頁可讀到 HKC。"),
    "東衍(香港)有限公司": (STATUS_OK, "http://tongune.com/", "東健牌官網可打開，有產品頁。"),
    "香港紫花油大藥廠有限公司": (STATUS_OK, "https://www.hkzihua.com/", "紫花油官網可打開。"),
    "九惠制葯國際股份有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "中國宏興藥品有限公司": (STATUS_NO, "", "未在本輪找到可核對的官方產品目錄。"),
    "WOMELIS COMPANY (德麗寶藥業有限公司經營)": (STATUS_REVIEW, "https://www.bioslim.com.hk/", "保秀麗產品頁可打開，網店經營者與持有人關係需人工確認。"),
    "富灝製藥廠有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "鳳凰藥業集團香港有限公司": (STATUS_REVIEW, "https://www.fohow.com/", "集團網站可打開，香港註冊樣本未對上。"),
    "平安膏有限公司": (STATUS_OK, "https://pingonointment.net/", "鄒健平安膏官網可讀到 HKC-00009。"),
    "香港正安堂藥廠有限公司": (STATUS_OK, "https://chingontong.com/", "正安堂官網產品頁可讀到 HKC-00011。"),
    "漳龍實業有限公司": (STATUS_REVIEW, "https://pzh.com.hk/", "片仔癀香港代理站可打開，持有人漳龍與代理關係需人工確認。"),
    "梁介福(斧標)藥業有限公司": (STATUS_REVIEW, "https://axebrand.com.sg/", "新加坡品牌站有斧標驅風油頁，香港持有人與包裝需人工核對。"),
    "二天堂有限公司": (STATUS_REVIEW, "http://www.yeetintong.com.hk/", "官網可打開，產品頁內容不完整。"),
    "香港李萬山葯廠有限公司": (STATUS_REVIEW, "https://leebuansoa.com/", "泰國製造商產品頁可打開，香港持有人與包裝需人工核對。"),
    "潘高壽": (STATUS_OK, "http://pgshk.com/", "潘高壽香港官網可打開，有產品頁。"),
    "東阿阿膠國際有限公司": (STATUS_REVIEW, "https://dongeejiaohk.store/", "香港授權網店可打開，持有人與網店經營者需人工確認。"),
    "海天堂製藥有限公司": (STATUS_REVIEW, "http://www.hoitintong.com.hk/", "官網以龜苓膏食品為主，中成藥感冒茶頁可讀到 HKC-17678。"),
    "源吉林有限公司": (STATUS_NO, "", "未找到官方產品網站。"),
    "捷成藥業(香港)有限公司": (STATUS_REVIEW, "https://www.tongtaichung.com.hk/", "唐太宗品牌站可打開。"),
    "華潤堂有限公司": (STATUS_NO, "", "華潤堂實體與網店已結束營業。"),
    "余仁生藥業有限公司": (STATUS_OK, "https://shop.euyansang.com.hk/", "余仁生網店可打開。"),
    "香港千草堂醫藥有限公司": (STATUS_OK, "https://www.hkcct.com.hk/", "千草堂官網可打開。"),
    "虎標萬金油(香港)有限公司": (STATUS_OK, "https://www.tigerbalm.com/hk/", "虎標香港官網可打開。"),
    "德麗寶藥業有限公司": (STATUS_REVIEW, "https://www.bioslim.com.hk/", "保秀麗產品頁可打開，經營者關係需人工確認。"),
}


def load_holder_overlays():
    overlay = {}
    paths = [RESULT_DIR / "holder_audit_manual.json", RESULT_DIR / "holder_audit_manual_2.json"]
    paths.extend(sorted(RESULT_DIR.glob("holder_audit_unsearched_*.json")))
    for path in paths:
        if not path.exists():
            continue
        rows = json.loads(path.read_text(encoding="utf-8"))
        for row in rows:
            holder = row.get("holder")
            status = row.get("status")
            if holder and status in {STATUS_OK, STATUS_NO, STATUS_REVIEW}:
                overlay[holder] = (
                    status,
                    row.get("url") or "",
                    row.get("evidence") or row.get("notes") or "",
                )
    return overlay


HOLDER_STATUS.update(load_holder_overlays())


EXTRA_BRANDS = {
    "唐太宗": {"status": STATUS_OK, "url": "https://www.tongtaichung.com.hk/", "evidence": "唐太宗官網可打開，有活絡油產品介紹。上一輪詳情頁未印號碼。", "notes": "註冊持有人為歐化藥業。"},
    "和興白花油": {"status": STATUS_REVIEW, "url": "https://shop.whiteflower.com/products/hoe-hin-white-flower-embrocation-traditional-formula-20ml", "evidence": "白花油網店產品頁可打開，有成分與用法。官方有多條和興白花油記錄。", "notes": "同名註冊多條，需人工確認。"},
    "和興": {"status": STATUS_REVIEW, "url": "https://www.whiteflower.com/", "evidence": "和興官網可打開。", "notes": "需按具體產品對照。"},
    "白花油": {"status": STATUS_REVIEW, "url": "https://www.whiteflower.com/", "evidence": "和興白花油官網可打開。", "notes": "需按具體產品對照。"},
    "斧標": {"status": STATUS_REVIEW, "url": "https://axebrand.com.sg/zh-hans/%e6%96%a7%e6%a0%87%e9%a9%b1%e9%a3%8e%e6%b2%b9/", "evidence": "新加坡梁介福斧標驅風油產品頁可打開。", "notes": "香港持有人為梁介福(斧標)藥業有限公司，包裝與註冊需人工核對。"},
    "片仔癀": {"status": STATUS_REVIEW, "url": "https://pzh.com.hk/", "evidence": "香港片仔癀代理站可打開。持有人為漳龍實業有限公司。", "notes": "代理站與註冊持有人關係需人工確認。"},
    "云南白药": {"status": STATUS_REVIEW, "url": "https://www.fungwah.com.hk/", "evidence": "豐華網站有雲南白藥系列產品頁。", "notes": "代理商網站，需與香港註冊記錄核對。"},
    "正安堂": {"status": STATUS_OK, "url": "https://chingontong.com/product1.html", "evidence": "正安堂產品頁寫小兒健胃寶中成藥註冊編號 HKC-00011。", "notes": ""},
    "鄒健平安膏": {"status": STATUS_OK, "url": "https://pingonointment.net/", "evidence": "官網寫鄒健平安膏 Reg. No. HKC-00009。", "notes": "資料庫此產品商標為無商標，持有人平安膏有限公司。"},
    "紫花油": {"status": STATUS_OK, "url": "https://www.hkzihua.com/", "evidence": "紫花油官網可打開。", "notes": ""},
    "健絡通": {"status": STATUS_OK, "url": "https://herbalgy.com/", "evidence": "健絡通官網可打開，有活絡油產品頁。", "notes": ""},
    "潘高壽": {"status": STATUS_OK, "url": "http://pgshk.com/tc/product.php", "evidence": "潘高壽香港官網有川貝枇杷露產品頁。", "notes": "本次頁面未讀到 HKC。"},
    "二天   佛嘜": {"status": STATUS_REVIEW, "url": "http://www.yeetintong.com.hk/", "evidence": "二天堂官網可打開。", "notes": "產品頁內容不完整。"},
    "二天 佛嘜": {"status": STATUS_REVIEW, "url": "http://www.yeetintong.com.hk/", "evidence": "二天堂官網可打開。", "notes": "產品頁內容不完整。"},
    "二天  佛嘜": {"status": STATUS_REVIEW, "url": "http://www.yeetintong.com.hk/", "evidence": "二天堂官網可打開。", "notes": "產品頁內容不完整。"},
    "目經": {"status": STATUS_OK, "url": "https://www.thshkshop.com/%E7%9B%AE%E7%B6%93%E7%9C%BC%E8%97%A5%E6%B0%B4", "evidence": "正神水網店目經眼藥水頁寫 HK REGISTRATION NUMBER OF PCM HKC-12333，製造商瑞士綠寶。", "notes": "網店經營者與註冊持有人不同，但產品頁可對上編號。"},
    "飛鷹": {"status": STATUS_OK, "url": "https://www.eaglemedicatedoil.com.hk/", "evidence": "飛鷹活絡油官網寫香港中成藥註冊編號 HKC-00369。", "notes": ""},
    "大佛水": {"status": STATUS_OK, "url": "https://megahong.com.hk/products.php", "evidence": "美加康產品頁寫大佛水香港衛生署中成藥註冊編號 HKC-07184。", "notes": ""},
    "大佛喉露": {"status": STATUS_OK, "url": "https://megahong.com.hk/products.php", "evidence": "美加康產品頁寫大佛喉露香港衛生署中成藥註冊編號 HKC-07183。", "notes": ""},
    "漢生堂": {"status": STATUS_OK, "url": "https://www.hanshengtang.com/%E7%94%A2%E5%93%81", "evidence": "漢生堂官網中成藥目錄列出資癸元陽、資癸女貞、滋陰榮顏。", "notes": "本次目錄正文未印 HKC。"},
    "學者靈芝": {"status": STATUS_OK, "url": "https://shop.wellsoon.hk/collections/學者靈芝", "evidence": "和順堂網店列出純靈芝孢子粉、純靈芝孢子油、紫雲赤芝精華。", "notes": "本次產品頁未印 HKC。"},
    "班中八和堂": {"status": STATUS_OK, "url": "https://pcpwt.store/shop/", "evidence": "班中八和堂網店列出救急華陀油。", "notes": "其餘樣本未在本次目錄全部見到。"},
    "南山堂": {"status": STATUS_OK, "url": "https://www.namshantong.com.hk/medicines", "evidence": "南山堂註冊中成藥頁列出仙翁油、防炎解毒茶、藥浸靈。", "notes": "頁面仍印過渡編號 HKP。"},
    "金葫蘆": {"status": STATUS_REVIEW, "url": "https://shingtaiginseng.com.hk/goldengourd.html", "evidence": "盛大參行網站列出金葫蘆珠珀猴棗散、八寶清心散、揮淨珍珠末。", "notes": "網站經營者為盛大參行，持有人為盛大醫藥。"},
    "草姬": {"status": STATUS_REVIEW, "url": "https://herbs.hk/herbs-cordyceps-mycelia-cs-4", "evidence": "草姬官網有第4代蟲草CS4產品頁。", "notes": "頁面未印 HKC，成分多了卵磷脂。"},
    "髮再生": {"status": STATUS_REVIEW, "url": "https://www.hairagain.com.hk/", "evidence": "髮再生官網以療程服務為主。", "notes": "中成藥產品頁本次未核到。"},
    "八寶珠珀保嬰丹": {"status": STATUS_REVIEW, "url": "https://www.pochetong.com/", "evidence": "保滋堂官網列出八寶珠珀保嬰丹。", "notes": "產品詳情頁本次 500。"},
}


def holder_info(holder):
    if holder in HOLDER_STATUS:
        return HOLDER_STATUS[holder]
    return (STATUS_REVIEW, "", "本輪未找到可核對的官方產品網站，長尾品牌先列入人工審查。")


def classify_unlisted_brand(brand_row):
    brand = brand_row["brand"]
    if brand in EXTRA_BRANDS:
        extra = EXTRA_BRANDS[brand]
        return {
            "brand": brand,
            "count": brand_row["count"],
            "holders": brand_row["holders"],
            "status": extra["status"],
            "url": extra["url"],
            "evidence": extra["evidence"],
            "notes": extra["notes"],
            "source": "extra",
        }
    holders = brand_row.get("holders") or []
    primary = holders[0][0] if holders else ""
    status, url, evidence = holder_info(primary)
    if status == STATUS_OK:
        # Holder site exists, but this long-tail trademark was not individually opened.
        status = STATUS_REVIEW
        evidence = f"持有人官網可作為來源：{evidence} 本商標未逐頁核對。"
        notes = "長尾品牌，按持有人官網列入人工審查。"
    elif status == STATUS_NO:
        notes = "持有人無可用官方產品網站，長尾品牌列不可用。"
    else:
        notes = "持有人網站或品牌關係未完全核清，列入人工審查。"
    if len(holders) > 1:
        status = STATUS_REVIEW
        notes = "多個持有人，需人工核對。"
    return {
        "brand": brand,
        "count": brand_row["count"],
        "holders": holders,
        "status": status,
        "url": url,
        "evidence": evidence,
        "notes": notes,
        "source": "holder-inherit",
    }


def main():
    audited = load_batch_results()
    brands_out = []
    for row in INV["brands"]:
        brand = row["brand"]
        if brand == "(無商標)":
            continue
        if brand in audited:
            item = dict(audited[brand])
            item["source"] = "audited"
            brands_out.append(item)
        else:
            brands_out.append(classify_unlisted_brand(row))

    holders_out = []
    for h in INV["holders"]:
        status, url, evidence = holder_info(h["holder"])
        holders_out.append({
            "holder": h["holder"],
            "count": h["count"],
            "status": status,
            "url": url,
            "evidence": evidence,
        })

    no_tm = next(b for b in INV["brands"] if b["brand"] == "(無商標)")
    no_tm_path = RESULT_DIR / "no_trademark_holders.json"
    if no_tm_path.exists():
        no_tm_source = [
            (row["holder"], row["count"])
            for row in json.loads(no_tm_path.read_text(encoding="utf-8"))
        ]
    else:
        no_tm_source = no_tm["holders"]
    no_tm_holders = []
    for holder, count in no_tm_source:
        status, url, evidence = holder_info(holder)
        no_tm_holders.append({
            "holder": holder,
            "count": count,
            "status": status,
            "url": url,
            "evidence": evidence,
        })

    out = {
        "brands": brands_out,
        "holders": holders_out,
        "no_trademark": {
            "count": no_tm["count"],
            "holders": no_tm_holders,
        },
    }
    (RESULT_DIR / "master_classification.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    def tally(rows, key="status"):
        c = Counter(r[key] for r in rows)
        return c

    bc = tally(brands_out)
    hc = tally(holders_out)
    audited_n = sum(1 for r in brands_out if r.get("source") == "audited")
    print("brands", len(brands_out), dict(bc), "audited", audited_n)
    print("holders", len(holders_out), dict(hc))
    print("no_tm", no_tm["count"], "holders", len(no_tm_holders))
    print("brand products", sum(r["count"] for r in brands_out))


if __name__ == "__main__":
    main()
