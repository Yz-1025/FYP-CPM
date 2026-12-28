# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

META = Path(r"C:\Users\yz\Desktop\FYP\data\brand_results\_holders_81_200_meta.json")
OUT = Path(r"C:\Users\yz\Desktop\FYP\data\brand_results\holders_81_200.json")

# rank -> (status, url, evidence, notes)
AUDIT = {
    81: ("不可用", "", "Searches returned company-registry, HKTDC, tcmhongkong.com and Mannings pages only. No official product website found.", "Retail pharmacy pages were not treated as official sources."),
    82: ("不可用", "http://www.solarplus.hk/", "Opened solarplus.hk. Page is an HKDNR domain-parking notice with no product catalog.", "Parked domain."),
    83: ("需要人工審查", "https://fungwah.com.hk/", "Opened fungwah.com.hk homepage listing 古林堂尿酸丸, 雲南白藥田七, 京萬紅. Opened 田七系列 catalog listing 【古林牌】生田七片 and related items.", "Holder is a distributor. Catalog uses 古林牌 rather than all registered sample names such as 云南白药散劑."),
    84: ("可用", "https://shop.whiteflower.com/products/hoe-hin-white-flower-embrocation-traditional-formula-20ml", "Opened whiteflower.com/zh-hant homepage and official shop product page for Hoe Hin White Flower Embrocation Traditional Formula 20ml.", "Fetched product body did not print an HKC number."),
    85: ("不可用", "https://pangsautong.com/", "Opened pangsautong.com; body showed only a 2015 copyright line. pangsautong.com.hk returned HTTP 500.", "No usable official product catalog."),
    86: ("不可用", "", "Searches returned company-registry pages and third-party retailers such as solsticemed.com. No official holder product website found.", "Retailer pages excluded."),
    87: ("可用", "https://www.wahtat-hk.com/collections/all", "Opened wahtat-hk.com homepage and collections/all catalog listing 百善堂保嬰丹, 百善堂活絡通脈行血止痛貼, 健栢蜂膠丸 and other items.", "Catalog is matchable to registered brands 百善堂 and 健栢. Fetched pages did not print HKC numbers."),
    88: ("需要人工審查", "https://oscar-medical.com/", "Opened oscar-medical.com homepage listing 五毒皇金裝活絡油, 毒蛇皇千里追風油 and ORCIKAR supplements.", "Registered samples such as 石斛夜光丸 and 特效骨寧片 were not listed on the fetched homepage."),
    89: ("可用", "https://wayonhk.com/", "Opened wayonhk.com homepage listing 淮安田七片(生)(濃縮) with 中成藥註冊編號 HKC-07361, plus 淮安靈芝片 and other holder products.", "HKC-07361 was read from the fetched homepage body."),
    90: ("不可用", "", "Searches returned YP, company-registry, tcmhongkong.com, Konway shop and Mannings pages. No official product website found.", "Retail pages excluded."),
    91: ("不可用", "", "Searches returned company-registry and third-party PCM listings only. No official product website found.", "Do not confuse with 澳美製藥 Bright Future."),
    92: ("可用", "https://laismedicine.com/bmhClass/%E7%94%A2%E5%93%81%E7%B0%A1%E4%BB%8B.htm", "Opened laismedicine.com homepage and 鼻敏皇 product page. Fetched body printed 中成藥註冊編號 HKC-00266.", "Official 黎氏藥業 site of 黎昇中藥廠有限公司."),
    93: ("需要人工審查", "https://www.wrightlifeshop.com/", "Opened wrightlifeshop.com homepage listing NMN, 阿膠氣血寶 and fish-oil supplements.", "Registered pCm samples such as 威得喜, 巢鳳安 and 舒膽靈 were not listed."),
    94: ("不可用", "", "Searches returned YP and tcmhongkong.com listings only. No official product website found.", ""),
    95: ("不可用", "", "Searches returned company-registry and tcmhongkong.com listings only. No official product website found.", ""),
    96: ("可用", "https://www.gkh.com.hk/?lang=tc", "Opened gkh.com.hk homepage listing 鹿茸膠囊 HKC-17988 and 鹿尾巴膠囊 HKC-17990.", "HKC numbers were read from the fetched homepage body."),
    97: ("需要人工審查", "https://www.chinayulin.com/Home/Index/goodsWorld.html", "Opened chinayulin.com product-world page listing 正骨水, 濕毒清膠囊 and 蛤蚧大補丸. Holder itself has only a Facebook page.", "Mainland manufacturer catalog. HK holder 仁泰葯業 is the distributor; HK pack and holder matching need review."),
    98: ("可用", "https://www.cjfu.com/", "Opened cjfu.com homepage for TXL天仙液. Page states products have Hong Kong pCm registration and identifies 香港中日飛達聯合有限公司.", "Fetched homepage did not print a specific HKC number."),
    99: ("需要人工審查", "https://www.bntk.com/", "Holder has no dedicated HK product site. Group site bntk.com returned empty static HTML requiring JavaScript.", "Company renamed 百年同康國藥號有限公司 on 2026-12-01. Catalog could not be verified from fetched body."),
    100: ("可用", "https://shimalong.hk/products", "Opened shimalong.hk homepage and products catalog listing 獅馬龍活絡油, 紅花油, 雙龍驅風油.", "Official site of 香港英吉利制藥廠. Fetched catalog did not print HKC numbers."),
    101: ("需要人工審查", "https://chopwahon.com/zh/product/pepo-embrocation-oil/", "Opened chopwahon.com homepage and 八寶百花油 product page.", "Site is Singapore Chop Wah On. Relationship to HK holder 華安藥行 is not stated on the fetched pages."),
    102: ("不可用", "https://tinleemedicine.com.hk/", "Live fetch of tinleemedicine.com.hk returned HTTP 500. Search snippets were not treated as verified catalog evidence.", "Candidate official site was down during this audit."),
    103: ("需要人工審查", "https://hk.baofuling.com/products/qianjin-zhidai-wan", "Opened baofuling product page for 千金止帶丸. Page names 北京寶樹堂 and prints 國藥准字Z11020389, not an HKC number.", "Beijing manufacturer shop vs HK holder 華聲醫藥 relationship is unclear."),
    104: ("需要人工審查", "http://www.chinagyyy.com/official", "Opened chinagyyy.com official page. Fetched body is a mainland group introduction without an HK product catalog.", "HK holder site not found. Mainland parent page is info-only for this audit."),
    105: ("不可用", "", "Searches returned company-registry, recruitment and tcmhongkong.com pages only. No official product website found.", ""),
    106: ("需要人工審查", "https://www.brightfuture.com.hk/html/product.php?lang=tc", "WebFetch of brightfuture.com.hk returned empty HTML requiring JavaScript. Browser snapshot of the product URL did not yield a readable catalog.", "Group site exists but catalog could not be verified from fetched body."),
    107: ("可用", "https://herbalgy.com/shop/", "Opened herbalgy.com shop listing 健絡通活絡貼, 健絡通草本活絡油 and related items. Footer names 健絡通藥業有限公司.", "Fetched shop pages did not print HKC numbers."),
    108: ("可用", "https://swan-mart.com/", "Opened swan-mart.com homepage listing 正牌活絡油, 正牌破痛油, 皇牌破痛油. About section names 新加坡李氏科研有限公司.", "Fetched homepage did not print HKC numbers."),
    109: ("不可用", "", "Searches returned company-registry, purchaser lists and tcmhongkong.com pages. Website field listed as N.A.", ""),
    110: ("可用", "https://kianhinleong.com.hk/products", "Opened kianhinleong.com.hk products catalog listing 茶花牌生田七片, 熟田七片, 生田七粉 and related items.", "Fetched catalog did not print HKC numbers."),
    111: ("可用", "https://chiufat.com/zh/products/five-pagodas-ya-hom-powder", "Opened chiufat.com product page for 五塔標行軍散. Page names 潮發貿易公司 and has a 中成藥註冊編號 field.", "Fetched body did not print the actual HKC digits. Same site used for both 潮發 holders."),
    112: ("可用", "https://chiufat.com/zh/products/five-pagodas-ya-hom-powder", "Opened chiufat.com product page for 五塔標行軍散 on the 潮發貿易公司 site.", "Same official shop as 潮發貿易有限公司. Fetched body did not print HKC digits."),
    113: ("可用", "http://www.imada.com.hk/", "Opened imada.com.hk homepage listing 依馬打金龍驅風油, 依馬打四季平安油 and related oils. Footer names LUEN WAH (H.K.) MEDICINE LTD.", "Fetched homepage did not print HKC numbers."),
    114: ("不可用", "", "Searches returned YP, HKTDC and tcmhongkong.com pages. Mainland 漢草堂 sites are different companies.", ""),
    115: ("可用", "https://winsorhealth.com/產品資訊/", "Opened winsorhealth.com product-info page listing 肺特靈, 心腦通(丹心III號) and 丹心. Footer names 百草堂有限公司.", "Fetched page did not print HKC numbers."),
    116: ("不可用", "", "Searches found no holder website. chinahuatuo.com is a mainland manufacturer and was not treated as the HK holder site.", "Distributor vs manufacturer relationship not established on an official holder page."),
    117: ("不可用", "https://mststore.com/", "Opened mststore.com. Page describes 中成藥註冊服務 and brand packaging, with no product catalog.", "Info/service site only."),
    118: ("不可用", "", "Searches returned tcmhongkong.com listings for 松鶴牌 medicinal wines only. No official product website found.", ""),
    119: ("不可用", "", "Searches returned directory pages stating website 暫無, plus company-registry records.", ""),
    120: ("可用", "https://www.shineway.com.hk/sc/products_dosage.aspx", "Opened shineway.com.hk dosage catalog listing 降脂通絡軟膠囊 and 解鬱安神顆粒.", "HK site of China Shineway. Fetched catalog did not print HKC numbers."),
    121: ("不可用", "", "Searches returned tcmhongkong.com, Mannings and company-registry pages. No official product website found.", "Retail pages excluded."),
    122: ("可用", "https://www.sinohk.com/shop/", "Opened sinohk.com shop listing 桂枝茯苓膠囊, 小兒清熱止咳祛痰口服液 and 頭痛靈膠囊.", "SINO-HK / 種福堂 shop. Fetched page did not print HKC numbers."),
    123: ("需要人工審查", "https://feifah.com/zh-cn/collections/medicated-oil", "Opened feifah.com medicated-oil collection listing 惠華千里追風油, 惠華活絡油 and related oils.", "Singapore manufacturer site. HK holder 惠華藥業 and HK pack matching need review."),
    124: ("不可用", "http://www.bht123.com/", "Live fetch of bht123.com returned HTTP 502 Bad Gateway.", "Candidate official site blocked/down."),
    125: ("不可用", "", "Searches returned tcmhongkong.com listings and a 2013 DH recall notice. No official product website found.", ""),
    126: ("不可用", "https://www.posumon.com.hk/", "Opened posumon.com.hk. Page text: 網站更新中，敬請期待～ / Website Upgrading.", "Under construction."),
    127: ("可用", "https://www.wongtoyick.com.hk/", "Opened wongtoyick.com.hk homepage. Fetched body printed 中成藥註冊編號 HKC-01668 for 黃道益活絡油.", "HKC-01668 was read from the fetched homepage body."),
    128: ("需要人工審查", "https://www.jungkwanjanghk.com/", "Opened jungkwanjanghk.com shop listing 高麗蔘精 and related items. Footer names 韓國高麗參(中國)有限公司.", "HK shop operator does not match holder name 正官庄六年根商業(上海)有限公司."),
    129: ("不可用", "", "Searches returned tcmhongkong.com, Watsons and Yue Hwa retail pages only. No official product website found.", "Retail pages excluded."),
    130: ("需要人工審查", "https://www.tsh.com.hk/", "WebFetch of tsh.com.hk timed out. Search results describe a distributor catalog, but live page body was not verified.", "Distributor site. Catalog not confirmed from a fetched body in this audit."),
    131: ("需要人工審查", "https://www.yangzijiang.com/Innovate/Product/Chinese_Medicine/p2.html", "Opened Yangtze River mainland product page listing 胃蘇顆粒.", "Mainland group site. HK holder 揚子江(香港) and trademark 護佑 are not identified on the fetched page."),
    132: ("不可用", "", "Searches returned company-registry and tcmhongkong.com pages only. No official product website found.", ""),
    133: ("不可用", "", "Searches returned company-registry and tcmhongkong.com pages only. No official product website found.", ""),
    134: ("可用", "http://www.wcwuioil.com/", "Opened wcwuioil.com homepage for 黃祥華帆船標如意油. Fetched body printed 中成藥註冊編號 HKC-03884 and named 黃祥華流行堂藥廠.", "HKC-03884 was read from the fetched homepage body."),
    135: ("不可用", "https://www.greenisland.cn/", "Live fetch of greenisland.cn returned HTTP 500.", "Candidate site dead/down."),
    136: ("不可用", "https://fungmoonkee.com/", "Opened fungmoonkee.com. Page is a brand introduction with no product list or detail pages.", "Info-only site."),
    137: ("不可用", "http://www.m-a.com.hk/product.htm", "Live fetch of m-a.com.hk timed out.", "Candidate site did not answer."),
    138: ("可用", "https://doctorlilun.com.hk/products/", "Opened doctorlilun.com.hk products page for 活舒靈搽劑. Fetched body printed HKC-15827.", "HKC-15827 was read from the fetched product page."),
    139: ("需要人工審查", "https://infinitus.com.hk/", "Opened infinitus.com.hk homepage describing Oriherb and Orisupp brand series.", "Registered samples 元泰片, 維康素 and 靈芝皇 were not listed on the fetched homepage."),
    140: ("可用", "https://www.taiwotung.com/products", "Opened taiwotung.com/products catalog listing 【太和洞】久咳丸, 腎虧丸 and 蓬萊軒仙方散.", "Fetched catalog did not print HKC numbers."),
    141: ("可用", "https://www.tigerbalm.com/hk/product/", "Opened tigerbalm.com/hk/product catalog listing 虎標萬金油, 虎標鎮痛藥布 and 虎油.", "Fetched catalog did not print HKC numbers."),
    142: ("可用", "https://masaileungtong.hk/", "Opened masaileungtong.hk homepage product overview listing 保胃丹, 強力活絡油 and 易筋活絡油. /products/ returned 404.", "Homepage product overview matches registered samples. Fetched body did not print HKC numbers."),
    143: ("不可用", "", "Searches returned company-registry and tcmhongkong.com pages only. No official product website found.", ""),
    144: ("可用", "https://www.keyspeutic.com/products/strengthening-pills-for-stomach", "Opened keyspeutic.com product page for 益胃固本丸. Footer names 吉星堂有限公司.", "Fetched product body did not print an HKC number."),
    145: ("可用", "http://tongune.com/index.php/deer-serious.html", "Opened tongune.com 鹿系列 page listing 東健牌鹿茸舒筋丸, 鹿全丸 and 鹿胎膏.", "Fetched catalog did not print HKC numbers."),
    146: ("需要人工審查", "https://www.hkzihua.com/", "Opened hkzihua.com homepage and /products. Fetched bodies were nearly empty apart from a close icon, consistent with a JavaScript catalog.", "Official site exists but product text/HKC could not be verified from fetched body."),
    147: ("需要人工審查", "http://www.jiuhui.com.cn/", "Opened jiuhui.com.cn homepage and 安胃疡胶囊 product preview. Page names 惠州市九惠制药股份有限公司 and 国药准字Z10970059.", "Mainland parent product name 安胃疡 vs HK 安胃陽. HK holder not named on fetched pages."),
    148: ("不可用", "https://www.cfhmed.com/", "Live fetch of cfhmed.com returned HTTP 500.", "Candidate official site down."),
    149: ("需要人工審查", "https://www.bioslim.com.hk/trad/products", "Opened bioslim.com.hk products page listing 保秀麗(丸) and 保秀麗窈窕茶葉. Footer names 新明藥行有限公司總代理.", "Distributor shop vs holder WOMELIS / 德麗寶 relationship needs review."),
    150: ("不可用", "", "Searches found no 富灝 official site. fohow.com is the FOHOW group site and was not treated as this holder's catalog.", ""),
    151: ("不可用", "", "Searches returned company-registry and tcmhongkong.com pages only. No official product website found.", ""),
    152: ("不可用", "", "Searches returned tcmhongkong.com listings only. No official product website found.", ""),
    153: ("需要人工審查", "https://www.fengliaoxing.com/product/detail/1", "Opened fengliaoxing.com product page for 冯了性风湿跌打药酒. No 樂漢有限公司 official site found.", "Mainland manufacturer page. HK holder 樂漢 relationship not established."),
    154: ("需要人工審查", "https://fohow.com/zh-Hant/", "Opened fohow.com homepage. Page shows group branding and eight wellness series, without HK sample names such as 宮寧康顆粒.", "Group site catalog does not match registered HK samples."),
    155: ("不可用", "", "Searches returned tcmhongkong.com listings and unrelated Taiwan 同元堂 pages. No official product website found.", ""),
    156: ("不可用", "https://www.luckybao.com.hk/", "Live fetch of luckybao.com.hk and /win-u-boost/ returned HTTP 500. Search snippets were not treated as verified catalog evidence.", "Candidate official site down during this audit."),
    157: ("不可用", "", "Searches returned trade-association directory and tcmhongkong.com pages only. No official product website found.", ""),
    158: ("不可用", "https://rolling.com.hk/tc/", "Opened rolling.com.hk/tc/. Fetched body showed homepage chrome and copyright only, with no product catalog.", "Info-only / empty catalog."),
    159: ("不可用", "https://www.zhanglong.com.hk/", "Live fetch of zhanglong.com.hk returned HTTP 500. pzh.com.hk is operated by 捷成藥業, not holder 漳龍.", "Do not treat Jebsen PZH site as 漳龍 official source."),
    160: ("可用", "https://axebrand.com.sg/zh-hans/%e4%ba%a7%e5%93%81/", "Opened axebrand.com.sg product page listing 斧标驱风油, 金牌风油精 and 斧标正红花油. Footer names 梁介福药业有限公司.", "Singapore brand site. Fetched page did not print HKC numbers."),
    161: ("不可用", "", "Searches returned company-registry and buyer-list pages. Website field N.A.", ""),
    162: ("不可用", "", "Searches returned company-registry pages only. No official product website found.", "Do not confuse with 濟生堂 chaisentomg.com."),
    163: ("需要人工審查", "https://www.tungbaotong.com/香雪口服液", "Opened tungbaotong.com homepage and 香雪口服液 page. Samples include 橘紅痰咳煎膏 and 橘紅痰咳液.", "Site exists; fetched pages did not list the registered 橘紅痰咳 samples."),
    164: ("需要人工審查", "https://herbalgy.com/shop/", "Opened herbalgy.com shop listing 藏紅寧藥貼 and 藏紅寧外用鎮痛劑. Clinic site ectouch.com.hk is about-us only.", "Shop operator is 健絡通藥業有限公司; registration holder is 中國醫館."),
    165: ("不可用", "", "Searches returned tcmhongkong.com listings only. No official product website found.", ""),
    166: ("需要人工審查", "https://shop.wellsoon.hk/products/靈芝精華", "Opened wellsoon.hk homepage and shop page for 靈芝精華.", "Fetched shop page lists 靈芝精華, not the registered sample names 純靈芝孢子粉 / 純靈芝孢子油. HKC not printed."),
    167: ("需要人工審查", "http://www.nationalpharma.com/product_list.php?tid=2", "Opened nationalpharma.com product list printing HKP-12408, HKP-12411 and related transitional numbers.", "Catalog exists but shows transitional HKP numbers rather than current HKC."),
    168: ("可用", "https://www.hanshengtang.com/", "Opened hanshengtang.com homepage listing 資癸女貞, 資癸元陽 and 滋陰榮顏.", "Fetched homepage did not print HKC numbers."),
    169: ("不可用", "", "Searches returned company-registry, YP and third-party PCM pages. No official product website found.", ""),
    170: ("需要人工審查", "https://www.hkyian.com/", "Opened hkyian.com homepage listing 益安宁丸 and 金凤丸. Footer names 同溢堂药业有限公司.", "Manufacturer site vs HK holder 益安有限公司 relationship needs review."),
    171: ("需要人工審查", "http://www.yeetintong.com.hk/", "Opened yeetintong.com.hk homepage describing 二天油 and 二天膏. product.html returned almost empty content.", "Site exists but product catalog page was incomplete."),
    172: ("可用", "https://www.teckaun.hk/", "Opened teckaun.hk homepage listing 德安風痧濟急丸 HKC-03014, 德安涼茶丸 HKC-03012 and related items. Page names 德翰貿易有限公司 as HK/Macau agent.", "HKC numbers were read from the fetched homepage body. Holder is the authorised HK agent."),
    173: ("需要人工審查", "http://www.ganopoly.com.cn/", "ganopoly.com.cn returned empty HTML requiring JavaScript.", "Mainland Ganopoly site. HK holder catalog not verified."),
    174: ("需要人工審查", "https://www.leehong-group.com/", "leehong-group.com returned empty HTML requiring JavaScript. Search describes a dispensary retail site.", "Retail dispensary pages are not treated as a verified official pCm catalog."),
    175: ("不可用", "https://www.crcare.com.hk/", "Live fetch of crcare.com.hk timed out. Prior project notes record 華潤堂 retail closure in November 2024.", "Dead/closed official retail site."),
    176: ("需要人工審查", "https://www.hairagain.com.hk/", "Opened hairagain.com.hk. Page is a hair-treatment clinic/salon site listing treatments and a shampoo, not pCm samples 平衡油脂液 / 清熱止癢液.", "Clinic site; registered pCm products not listed."),
    177: ("不可用", "", "Searches returned company-registry and tcmhongkong.com pages. poseidonpharmaceuticals.com is an unrelated company.", ""),
    178: ("需要人工審查", "http://hjt.cn/", "Opened hjt.cn homepage of 山东宏济堂制药集团. Page mentions 安宫牛黄丸 and 前列欣胶囊 among R&D items.", "Mainland manufacturer site. HK holder 宏濟堂(香港) not identified on fetched page."),
    179: ("不可用", "http://www.chaitinsow.com/", "Live fetch of chaitinsow.com and the Chinese index returned HTTP 502.", "Candidate official site down."),
    180: ("可用", "https://www.shingtaiginseng.com.hk/goldengourd.html", "Opened shingtaiginseng.com.hk GoldenGourd page listing 金葫蘆八寶清心散, 珠珀猴棗散 and 揮淨珍珠末.", "Site is 盛大參行有限公司, related to holder 盛大醫藥. Fetched page did not print HKC numbers."),
    181: ("不可用", "", "Searches returned company-registry pages only. No official product website found.", ""),
    182: ("不可用", "", "Searches returned Watsons, Lung Fung and tcmhongkong.com pages only. No official product website found.", "Retail pages excluded."),
    183: ("不可用", "", "Searches returned historical-shop, YP and Watsons pages. No official product website found.", "Retail pages excluded."),
    184: ("不可用", "", "Searches returned company-registry, YP and HKTDC pages. No official product website found.", ""),
    185: ("需要人工審查", "https://jebsen-med.com.hk/", "Opened jebsen-med.com.hk homepage. Page describes agency services and lists 元力漢方 among partner brands, without sample pages for 血塞通軟膠囊 or 腦心通膠囊.", "Distributor/agency site; registered sample catalog incomplete."),
    186: ("不可用", "", "Searches returned clinic-directory pages for 國華參茸藥行. No official product website found.", ""),
    187: ("不可用", "", "Searches returned company-registry and tcmhongkong.com pages only. No official product website found.", ""),
    188: ("不可用", "", "Searches returned company-registry pages. Korean kmspharm.com is a different chemical-pharma company and was not treated as this holder's pCm site.", ""),
    189: ("不可用", "https://www.dongshin.com.hk/", "Opened dongshin.com.hk homepage. Page is a trading-company introduction without a pCm product catalog matching 安宮牛黃丸 or 克癀膠囊.", "Info-only trading site."),
    190: ("可用", "https://www.wongs.com.cn/", "Opened wongs.com.cn homepage listing 健络通草本活络油 50ml and related Wong family products. About section names 黄氏国际药业有限公司.", "Fetched homepage did not print HKC numbers."),
    191: ("不可用", "", "Searches found no holder website. xingqun.com.cn is the mainland 星群药业 site and was not treated as 星羣貿易公司 official source.", ""),
    192: ("可用", "https://pcpwt.store/shop/", "Opened pcpwt.store shop listing 救急華陀油 25ml/50ml. Footer names 班中八和堂（香港）有限公司.", "Fetched shop page did not print HKC numbers."),
    193: ("不可用", "http://www.wingyeungtong.com/", "Live fetch of wingyeungtong.com returned HTTP 403.", "Candidate site blocked."),
    194: ("不可用", "", "Searches returned company-registry, chamber directory and tcmhongkong.com pages. grandpharm.com is an unrelated Wuhan group.", ""),
    195: ("不可用", "", "Searches returned tcmhongkong.com and directory pages only. No official product website found.", ""),
    196: ("不可用", "", "Searches returned tcmhongkong.com listings only. No official product website found.", ""),
    197: ("可用", "https://www.namshantong.com.hk/", "Opened namshantong.com.hk homepage listing 南山堂三寶: 防炎解毒茶, 仙翁油 and 藥浸靈. Page printed HKP *07954 for the tea.", "Fetched body showed transitional HKP, not HKC. Product names match registered samples."),
    198: ("需要人工審查", "http://www.gpchk.com.hk/tc/doc1.asp", "Opened gpchk.com.hk company page. Fetched body is an investment/trading introduction without a pCm catalog.", "No matchable pages for 鼻咽靈片, 板藍根顆粒 or 靈芝口服液."),
    199: ("需要人工審查", "http://cjh.com.hk/", "Opened cjh.com.hk homepage for 草晶華. Product-category page was empty. Contact page names 中智藥業香港有限公司.", "Site exists but registered samples 石岐外感顆粒 / 小兒七星茶口服液 were not listed on fetched pages."),
    200: ("不可用", "https://www.naturalhealthcare.hk/", "Live fetch of naturalhealthcare.hk and naturalhealthcare.cn returned HTTP 500.", "Candidate official site down."),
}


def brand_names(raw_list):
    out = []
    for item in raw_list or []:
        name = re.sub(r"\(\d+\)$", "", item).strip()
        if name and name not in out:
            out.append(name)
    return out


def main():
    meta = json.loads(META.read_text(encoding="utf-8"))
    rows = []
    missing = []
    for rec in meta:
        i = rec["i"]
        if i not in AUDIT:
            missing.append(i)
            continue
        status, url, evidence, notes = AUDIT[i]
        brands = brand_names(rec.get("brands"))
        if not brands:
            brands = [s for s in rec.get("samples") or [] if s]
        rows.append({
            "holder": rec["holder"],
            "count": rec["count"],
            "status": status,
            "url": url,
            "evidence": evidence,
            "notes": notes,
            "sample_brands": brands,
        })
    if missing:
        raise SystemExit(f"missing ranks: {missing}")
    if len(rows) != 120:
        raise SystemExit(f"expected 120 rows, got {len(rows)}")
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    from collections import Counter
    c = Counter(r["status"] for r in rows)
    print("wrote", OUT)
    print("total", len(rows))
    print(dict(c))
    blocked = [r["holder"] + " | " + r["url"] for r in rows if r["status"] == "不可用" and r["url"]]
    print("blocked_or_dead_with_url", len(blocked))
    for line in blocked:
        print(line)


if __name__ == "__main__":
    main()
