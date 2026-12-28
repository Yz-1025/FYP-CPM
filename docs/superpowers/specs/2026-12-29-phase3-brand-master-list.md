# Phase 3 來源甄別總名單：資料庫品牌與持有人

日期：2026-12-29

對照庫：Azure Cosmos DB `cpm_products`，只讀，共 8,407 條。未寫入資料庫，未下載圖片，未做每月爬蟲。

本輪把資料庫裡全部商標與註冊持有人跑完，最後只交三類名單：可用、不可用、需要人工審查。

## 覆蓋範圍

| 項目 | 數量 |
|------|------|
| 註冊產品 | 8,407 |
| 有商標的品牌 | 2,107 |
| 無商標產品 | 1,435 |
| 註冊持有人 | 365 |
| 產品數 ≥ 5 的品牌（逐個搜官網並抽頁） | 282 |
| 產品數 < 5 的長尾品牌（按持有人官網歸類，顯眼品牌另核） | 1,825 |

核對規則：

1. 官方品牌／公司網站或授權直營網店能打開，並且有可對上資料庫記錄的產品目錄或詳情頁：可用。
2. 找不到官網、網站失效、403／500、建置中、只有公司介紹沒有產品目錄：不可用。
3. 有目錄但對不上樣本、沒印 HKC、多持有人、代理與持有人關係不清、同名註冊衝突：需要人工審查。

萬寧、屈臣氏、HKTVmall、惠康、百佳只作零售渠道，不當作品牌官方來源。第三方資料庫如 tcmhongkong.com 不作官方來源。

## 總數

| 類別 | 可用 | 不可用 | 需要人工審查 | 合計 |
|------|------|--------|--------------|------|
| 全部品牌 | 122 | 501 | 1484 | 2107 |
| 其中產品數 ≥ 5（逐個核對） | 110 | 85 | 247 | 442 |
| 註冊持有人 | 95 | 164 | 106 | 365 |

產品數 ≥ 5 的 282 個品牌已逐個搜尋官方網站，並盡量打開產品或目錄頁。長尾品牌若持有人官網可用，先列入需要人工審查，因為該商標本身未逐頁核對。

## 可用來源（精簡）

目前標為 **可用** 的品牌 **122** 個、持有人 **95** 個。完整表見同目錄 **`2026-12-29-phase3-usable-only.md`**，JSON 見 `data/brand_results/usable_sources.json`。

### 可用品牌一覽

| 品牌 | 產品數 | 網址 |
|------|--------|------|
| 農本方 | 385 | https://www.purapharm.com/zh-hant/product/nongs-flu-formula-yin-qiao-san/ |
| 漢立方 | 209 | https://www.hftcm.com/product_compound.php |
| 海天 | 91 | https://www.hoitin2u.com/ht_zh_hk/h0003 |
| 海天牌 | 74 | https://www.hoitin2u.com/ht_zh_hk/concentrated-chinese-medicine/brands-hoitin |
| 位元堂 | 68 | https://www.wyteshop.com/SalePage/Index/517500 |
| 林淦生 | 65 | https://lamkamsang.com/product/ovarin/ |
| 華順 | 64 | http://www.wahshunhk.com/Product.aspx |
| 馬百良 | 55 | https://www.mapakleung.com/index.php?product_id=140&route=product%2Fproduct |
| 余仁生 | 49 | https://shop.euyansang.com.hk/SalePage/Index/2781 |
| 陳李濟 杏和堂 | 48 | https://www.chanlichai.com.hk/index.php?product_id=23&route=product%2Fproduct |
| 濟眾堂 | 38 | https://hungwin.hk/%E6%BF%9F%E7%9C%BE%E5%A0%82%E7%89%B9%E6%95%88%E8%BF%BD%E9%A2%A8%E9%80%8F%E9%AA%A8%E4%B8%B8-1x60%E7%B2%92%E8%A3%9D |
| 金鷗牌 | 36 | https://winghongmedicine.com/product/%e9%b1%b7%e9%ad%9a%e5%95%86%e6%a8%99%e9%a0%86%e6%b0%a3%e4%b8%b8100%e7%89%87/ |
| 百痛敵 | 35 | https://king-crown.com/product/hkc-10496/ |
| 衍生 | 32 | https://www.hinsang.com.hk/products/hin-sang-deluxe-appetizing-tea-granules |
| 濟生堂 | 31 | https://www.chaisentomg.com/zh-hant/products/chaisentomg-medicated-chanle-chiu-fung-oil-38ml |
| 京都念慈菴 | 30 | https://www.ninjiom.com/products/pei-pa-koa-series |
| 仁濟堂 | 26 | https://lypmedicine.com/product/hkp-01946%ef%bc%bb%e4%bb%81%e6%bf%9f%e5%a0%82%ef%bc%bd%e7%b2%be%e8%a3%bd%e5%bc%b7%e5%8a%9b%e5%a4%a9%e5%96%9c%e4%b8%b8/ |
| 寶生堂 | 26 | https://www.hungwin.hk/%E5%AF%B6%E7%94%9F%E5%A0%82%E5%89%8D%E5%88%97%E9%9D%88-280-%E7%B2%92%E8%A3%9D |
| 千草堂 | 25 | https://www.hkcct.com.hk/products/cct-zhengchangwan |
| 德泰堂 | 25 | https://www.takthaitong.com.hk/product_01.html |
| 永春堂 | 24 | https://lypmedicine.com/product/hkp-14525%ef%bc%bb%e6%b0%b8%e6%98%a5%e5%a0%82%ef%bc%bd%e5%a4%a9%e9%ba%bb%e4%b8%b8/ |
| 鴻運 | 24 | https://www.hungwin.hk/%E9%B4%BB%E9%81%8B%E7%89%8C%E7%99%BE%E8%8D%89%E6%B2%B9-1x40ml |
| 香港永明製藥 | 21 | https://www.wmm.com.hk/products/info.html?id=214 |
| 珊瑚牌 | 20 | http://www.hysan-pharm.com/product.php?CategoryID=9&Language=chi&ProductID=50 |
| 海山牌 | 19 | http://www.hysan-pharm.com/product.php?CategoryID=1&Language=chi&ProductID=7 |
| 爾康堂 | 19 | https://canhealth-pharm.com/3wlpj7JBo1KO?product_id=930&id=84347 |
| 金蝠牌 | 19 | https://king-crown.com/product-category/brand/golden-bat/ |
| 嶺南 | 18 | http://lingnam.hk/index.php/tc/products/lingnam/item/lingnam-5 |
| 怡安堂 | 18 | https://www.yeeontong.com.hk/07465 |
| 恒昌隆 | 18 | https://hk-hcl.com/product/燕窩蟲草養陰寶200克裝 |
| 永明製藥 | 18 | https://www.wmm.com.hk/products |
| 東大 | 17 | https://www.chaisentomg.com/products/east-great-cazebo |
| 寶和堂 | 16 | https://www.hkpowotong.com/產品目錄 |
| 金城牌 | 16 | https://lypmedicine.com/product/hkp-10556［金城牌］抗骨增生丸 |
| 長城牌 | 16 | https://www.mingwahshop.com/product/長城牌養陰清肺糖漿/ |
| 馮榮太 | 16 | https://www.wingsundrugfty.com/product/馮榮太萬應骨刺膏 |
| 同興隆 | 15 | https://hungwin.hk/同興隆 |
| 永濟堂 | 15 | https://lypmedicine.com/product-category/永濟堂/ |
| 陳老二 | 15 | https://chanloyi.com/product/birds-nest-liver-care-capsule/ |
| 德國皇 | 14 | https://king-crown.com/product/hkc-04314 |
| 怡安堂星加坡大力猴 | 14 | https://www.yeeontong.com.hk/yeeontong-pingonoil |
| 真龍 | 14 | https://www.chunlung.com/products/真龍骨刺靈油 |
| 陳李濟  杏和堂 | 14 | https://www.chanlichai.com.hk/index.php?product_id=12&route=product%2Fproduct |
| 龍德牌 | 14 | https://lypmedicine.com/product/hkp-10559［龍德牌］六味地黃丸 |
| 公牛牌 | 13 | https://hungwin.hk/%E5%85%AC%E7%89%9B%E7%89%8C%E9%A2%A8%E7%97%9B%E6%B4%BB%E7%B5%A1%E6%AD%A2%E7%97%9B%E8%86%8F-1x10%E7%89%87%E8%A3%9D-2%E7%9B%92 |
| 怡樂堂 | 13 | https://www.yeeontong.com.hk/%E6%80%A1%E6%A8%82%E5%A0%82 |
| 星洲 | 12 | https://singaporemedicine.com.hk/product/hkc-01934/ |
| 百源堂 | 12 | https://www.pakyuentong.com/pills/yeunggonyuen |
| 蜈蚣王標蜈蚣王 | 12 | https://www.yeeontong.com.hk/ru-wosokoil |
| 京壇牌 | 11 | https://lypmedicine.com/product/hkp-14553%ef%bc%bb%e4%ba%ac%e5%a3%87%e7%89%8c%ef%bc%bd%e8%8a%b1%e8%9b%87%e8%a7%a3%e7%99%a2%e4%b8%b8/ |
| 杏明堂 | 11 | https://www.hkcct.com.hk/products/hmt-agastachis-pill |
| 真威龍 | 11 | http://waifat.com.hk/product_details.php-45.html |
| 笑佛牌 | 11 | http://shop.merika.com.hk/index.php?manufacturer_id=10&route=product%2Fmanufacturer%2Finfo |
| 黎氏藥業 | 11 | https://laismedicine.com/bmhClass/%E7%94%A2%E5%93%81%E7%B0%A1%E4%BB%8B.htm |
| 何濟公 | 10 | https://hochaikung.com.hk/%e4%bd%95%e6%bf%9f%e5%85%ac%e6%9d%9c%e9%b5%91%e6%ad%a2%e5%92%b3%e9%9c%b2/ |
| 公益 | 10 | http://www.lingnam.hk/index.php/tc/products/koong-yick/item/koungyick-4 |
| 順心堂 | 10 | https://www.winghonghk.com/index.php?c=category&id=27 |
| 南洋星加坡怡樂堂 | 9 | https://www.yeeontong.com.hk/yeelok-redoil |
| 回春堂 | 9 | https://www.hkhuichuntang.com/products/12s-%E5%9B%9E%E6%98%A5%E5%A0%82%E4%BA%94%E5%AF%B6%E6%95%A3 |
| 培力 | 9 | https://eshop.purapharm.com/zh-hans/products/liver-formula |
| 壽康堂 | 9 | https://lypmedicine.com/product/hkp-01740%ef%bc%bb%e5%a3%bd%e5%ba%b7%e5%a0%82%ef%bc%bd%e7%b2%be%e8%a3%bd%e5%bc%ba%e5%8a%9b%e5%a4%a9%e5%96%9c%e4%b8%b8/ |
| 德國草藥 | 9 | https://www.hkcct.com.hk/products/ghp-potenzagy |
| 龍虎豹 | 9 | https://singaporemedicine.com.hk/product/hkc-01264/ |
| 寶珠牌 | 8 | https://www.hungwin.hk/%E5%AF%B6%E7%8F%A0%E7%89%8C%E6%8E%92%E6%AF%92%E7%BE%8E%E9%A1%8F%E5%AF%B6-60%E7%B2%92 |
| 百草堂有限公司 | 8 | https://winsorhealth.com/%E7%94%A2%E5%93%81%E8%B3%87%E8%A8%8A/ |
| 神威藥業 | 8 | https://www.shineway.com.hk/sc/products_dosage.aspx |
| 種福堂 | 8 | https://www.sinohk.com/product/%e6%a1%82%e6%9e%9d%e8%8c%af%e8%8b%93%e8%86%a0%e5%9b%8a/ |
| 維特健靈 | 8 | https://www.vitagreen.com/products/30-21 |
| 華觀堂正宗張真人 | 8 | https://www.yeeontong.com.hk/index.php?product_id=307&route=product%2Fproduct |
| 靈芝堂 | 8 | http://shop.merika.com.hk/index.php?product_id=82&route=product%2Fproduct |
| 茶花牌 | 7 | https://kianhinleong.com.hk/product_details?id=hkc00116-40g |
| 金杯牌 | 7 | https://www.hungwin.hk/%E9%87%91%E6%9D%AF%E7%89%8C%E7%B4%94%E6%AD%A3%E7%B4%94%E6%AD%A3%E7%8F%8D%E7%8F%A0%E6%9C%AB-6%E5%B0%8F%E7%93%B61%E7%9B%92 |
| 吉星堂 | 6 | https://www.keyspeutic.com/products/strengthening-pills-for-stomach |
| 太和洞 | 6 | https://www.taiwotung.com/products/%E3%80%90%E5%A4%AA%E5%92%8C%E6%B4%9E%E3%80%91%E8%85%8E%E8%99%A7%E4%B8%B83%E6%A8%BD%E8%A3%9D |
| 星加坡白虎標青龍白虎十三蛇 | 6 | https://singapore-merlion.com/products/white-tiger-label-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E7%99%BD%E8%99%8E%E6%A8%99%E9%9D%92%E9%BE%8D%E7%99%BD%E8%99%8E%E5%8D%81%E4%B8%89%E8%9B%87%E6%B4%BB%E7%B5%A1%E6%B2%B9 |
| 星加坡魚尾獅 | 6 | https://singapore-merlion.com/products/merlion-label-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E9%AD%9A%E5%B0%BE%E7%8D%85%E6%B4%BB%E7%B5%A1%E6%B2%B9 |
| 星加坡龍王標 | 6 | https://singapore-merlion.com/products/dragon-king-label-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E9%BE%8D%E7%8E%8B%E6%A8%99%E6%B4%BB%E7%B5%A1%E6%B2%B9 |
| 東健牌 | 6 | http://tongune.com/index.php/r-202.html |
| 綠養坊 | 6 | https://www.nutrigreen.com/products/liver |
| 美國寶 | 6 | https://king-crown.com/product-category/brand/usa-pool/ |
| 虎 | 6 | https://www.tigerbalm.com/hk/product/tiger-balm-white-ointment/ |
| 南聯 | 5 | https://www.hungwin.hk/%E5%8D%97%E8%81%AF%E8%BF%BD%E9%A2%A8%E9%80%8F%E9%AA%A8%E4%B8%B8-1x60%E7%B2%92%E8%A3%9D |
| 星加坡星標龍吟十八虎 | 5 | https://singapore-merlion.com/collections/star-%E6%98%9F%E6%A8%99-%E9%BE%8D%E5%90%9F%E5%8D%81%E5%85%AB%E8%99%8E |
| 星加坡虎王標龍騰虎躍十三蛇 | 5 | https://singapore-merlion.com/collections/%E8%99%8E%E7%8E%8B%E6%A8%99 |
| 星加坡追風虎標 | 5 | https://singapore-merlion.com/products/wind-chasing-tiger-label-thousand-mile-wind-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E8%BF%BD%E9%A2%A8%E8%99%8E%E6%A8%99%E5%8D%83%E9%87%8C%E8%BF%BD%E9%A2%A8%E6%B2%B9 |
| 永明 | 5 | https://wmm.com.hk/products?id=108 |
| 獅馬龍 | 5 | https://shimalong.hk/portfolio/smlslqfy |
| 白猴牌 | 5 | https://www.chunlung.com/products/%E7%99%BD%E7%8C%B4%E7%89%8C%E8%A1%80%E7%AB%AD%E7%B3%BB%E5%88%97%E6%B4%BB%E7%B5%A1%E6%B2%B9 |
| 萬壽商標 | 5 | https://www.hkhuichuntang.com/products/10s-wan-shou-bo-ying-dan |
| 金虎頭 | 5 | https://singaporemedicine.com.hk/product/hkc-04461/ |
| 馬世良堂 | 5 | https://masaileungtong.hk/ |
| 馬克博士 | 5 | https://hungwin.hk/%E5%BE%B7%E5%9C%8B%E5%88%A9%E8%86%BD%E7%B4%A0-1x60%E7%B2%92%E8%A3%9D |
| 黃道益 | 5 | https://www.wongtoyick.com.hk/ |
| 黃飛鴻 | 5 | http://shop.merika.com.hk/index.php?manufacturer_id=15&route=product%2Fmanufacturer%2Finfo |
| 克療痰 | 4 | https://www.chaisentomg.com/zh-hant/products/hak-liu-tam-convenient-30-packs |
| 學者靈芝 | 4 | https://shop.wellsoon.hk/collections/學者靈芝 |
| 漢生堂 | 4 | https://www.hanshengtang.com/%E7%94%A2%E5%93%81 |
| 雷春堂 | 4 | https://www.yeeontong.com.hk/yeeontong-product |
| 南山堂 | 3 | https://www.namshantong.com.hk/medicines |
| 南洋星加坡誠濟堂 | 3 | https://singapore-merlion.com/products/shing-chai-tong-label-hua-tuo-medicated-oil-%E5%8D%97%E6%B4%8B%E6%98%9F%E5%8A%A0%E5%9D%A1%E8%AA%A0%E6%BF%9F%E5%A0%82%E6%95%91%E6%80%A5%E5%8D%83%E9%87%8C%E8%8F%AF%E9%99%80%E6%B2%B9 |
| 天字牌 | 3 | https://www.pakyuentong.com/liniment/hungfayau |
| 班中八和堂 | 3 | https://pcpwt.store/shop/ |
| 羚羊牌 | 3 | https://www.hkhuichuntang.com/products/10s-%E7%BE%9A%E7%BE%8A%E7%89%8C%E6%A5%B5%E5%93%81%E7%8F%8D%E7%8F%A0%E6%9C%AB |
| 茂隆 | 3 | http://www.lingnam.hk/index.php/tc/products/mau-lung/item/ml-1 |
| 協通事業 | 2 | https://kyotsujigyo.net/products/vitalifex |
| 南洋星加坡雙虎標 | 2 | https://singapore-merlion.com/search?q=%E9%9B%99%E8%99%8E%E6%A8%99 |
| 唐太宗 | 2 | https://www.tongtaichung.com.hk/ |
| 姑嫂牌 | 2 | http://www.tstmc.com.hk/product.php?ID=4 |
| 平安 | 2 | https://pingonointment.net/ |
| 日本威力 | 2 | https://www.yeeontong.com.hk/Medicine |
| 星加坡千里虎標 | 2 | https://singapore-merlion.com/search?q=千里虎 |
| 星加坡江師父 | 2 | https://singapore-merlion.com/search?q=江師父 |
| 林利源 | 2 | https://www.pakyuentong.com/powder/boyingdan |
| 正安堂 | 2 | https://chingontong.com/product1.html |
| 百源堂/葉天士 | 2 | https://www.pakyuentong.com/liniment/gampaiyau |
| 虎標 | 2 | https://www.tigerbalm.com/hk/product/ |
| 健絡通 | 1 | https://herbalgy.com/ |
| 大佛喉露 | 1 | https://megahong.com.hk/products.php |
| 大佛水 | 1 | https://megahong.com.hk/products.php |
| 潘高壽 | 1 | http://pgshk.com/tc/product.php |
| 目經 | 1 | https://www.thshkshop.com/%E7%9B%AE%E7%B6%93%E7%9C%BC%E8%97%A5%E6%B0%B4 |
| 飛鷹 | 1 | https://www.eaglemedicatedoil.com.hk/ |

## 零售渠道（上一輪）

| 渠道 | 結論 |
|------|------|
| 萬寧 | 部分完成。多數抽樣頁有 HKC，但審計瀏覽器 403。 |
| 屈臣氏 | 部分完成。部分商品頁可讀，訪問與 robots 有限制。 |
| HKTVmall | 部分完成。商品頁常有編號，但不一定在標題。 |
| 惠康 | 完成抽樣。商品頁幾乎沒有註冊編號。 |
| 百佳 / PNS | 部分完成。抽樣頁未見註冊編號。 |
| 華潤堂 | 不可用。2024 年 11 月已結束實體與網店。 |

## 可用品牌

共 122 個。其中產品數 ≥ 5 的 94 個，長尾 28 個。

### 產品數 ≥ 5

| 品牌 | 產品數 | 主要持有人 | 網址 | 備註 |
|------|--------|------------|------|------|
| 農本方 | 385 | 農本方有限公司(308)；培力(香港)健康產品有限公司(35)；香港生物科技研究院有限公司(30) | https://www.purapharm.com/zh-hant/product/nongs-flu-formula-yin-qiao-san/ | Holders include 培力 and related companies; brand pages are under PuraPharm/農本方. |
| 漢立方 | 209 | 漢方醫藥有限公司(209) | https://www.hftcm.com/product_compound.php | Also found brand site hanstcm.com; holder matches 漢方醫藥有限公司. |
| 海天 | 91 | 香港海天濃縮中藥有限公司(91) | https://www.hoitin2u.com/ht_zh_hk/h0003 | Official site of 香港海天濃縮中藥有限公司. |
| 海天牌 | 74 | 香港海天濃縮中藥有限公司(74) | https://www.hoitin2u.com/ht_zh_hk/concentrated-chinese-medicine/brands-hoitin | Same official manufacturer site as brand 海天. |
| 位元堂 | 68 | 位元堂藥廠有限公司(68) | https://www.wyteshop.com/SalePage/Index/517500 | Sample 十全大補丸 URL from search returned 404 this round; another PCM product pag... |
| 林淦生 | 65 | 歐美製藥廠有限公司(65) | https://lamkamsang.com/product/ovarin/ | Brand site is Lam Kam Sang Medical Research Institute; holder is the manufact... |
| 華順 | 64 | 華順藥業有限公司(64) | http://www.wahshunhk.com/Product.aspx | Catalog lists company products; sample 板藍根片 was not seen on the opened catalo... |
| 馬百良 | 55 | 馬百良葯廠有限公司(55) | https://www.mapakleung.com/index.php?product_id=140&route=product%2Fproduct | Official manufacturer/brand shop. |
| 余仁生 | 49 | 余仁生(香港)有限公司(48)；余仁生藥業有限公司(1) | https://shop.euyansang.com.hk/SalePage/Index/2781 | Official Hong Kong shop of 余仁生(香港)有限公司. |
| 陳李濟 杏和堂 | 48 | 香港陳李濟藥廠有限公司(48) | https://www.chanlichai.com.hk/index.php?product_id=23&route=product%2Fproduct | Hong Kong factory site; trademark 杏和堂 is documented on the About page. |
| 濟眾堂 | 38 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(36)；鴻運貿易(國際)有限公司(2) | https://hungwin.hk/%E6%BF%9F%E7%9C%BE%E5%A0%82%E7%89%B9%E6%95%88%E8%BF%BD%E9%A2%A8%E9%80%8F%E9%AA%A8%E4%B8%B8-1x60%E7%B2%92%E8%A3%9D | Official site of 鴻運貿易（國際）集團 / 香港濟眾堂中藥廠. |
| 金鷗牌 | 36 | 永康醫藥公司 (冠豐資源有限公司經營)(35)；香港忠信製藥廠(1) | https://winghongmedicine.com/product/%e9%b1%b7%e9%ad%9a%e5%95%86%e6%a8%99%e9%a0%86%e6%b0%a3%e4%b8%b8100%e7%89%87/ | One registration is under 香港忠信製藥廠. |
| 百痛敵 | 35 | 皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營)(34)；星加坡南洋製藥廠有限公司(1) | https://king-crown.com/product/hkc-10496/ | Official site of 皇冠(國際)醫藥保健公司. |
| 衍生 | 32 | 太和堂製藥(香港)有限公司(32) | https://www.hinsang.com.hk/products/hin-sang-deluxe-appetizing-tea-granules | Holder is 太和堂製藥(香港)有限公司, a Hin Sang group company; retail brand site is 衍生. |
| 濟生堂 | 31 | 濟生堂製藥廠有限公司(31) | https://www.chaisentomg.com/zh-hant/products/chaisentomg-medicated-chanle-chiu-fung-oil-38ml | Sample 正獅子油/正白樹油 not confirmed on opened pages; catalog/product pages exist. |
| 京都念慈菴 | 30 | 京都念慈菴總廠有限公司(30) | https://www.ninjiom.com/products/pei-pa-koa-series | Official Hong Kong brand site of 京都念慈菴總廠有限公司. |
| 仁濟堂 | 26 | 北京製藥廠 (聯益葯業有限公司經營)(25)；聯益葯業有限公司(1) | https://lypmedicine.com/product/hkp-01946%ef%bc%bb%e4%bb%81%e6%bf%9f%e5%a0%82%ef%bc%bd%e7%b2%be%e8%a3%bd%e5%bc%b7%e5%8a%9b%e5%a4%a9%e5%96%9c%e4%b8%b8/ | Site lists HKP numbers; holder is 聯益藥業 / 香港北京製藥廠. |
| 寶生堂 | 26 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(25)；鴻運貿易(國際)有限公司(1) | https://www.hungwin.hk/%E5%AF%B6%E7%94%9F%E5%A0%82%E5%89%8D%E5%88%97%E9%9D%88-280-%E7%B2%92%E8%A3%9D | Brand is sold on the holder group site. |
| 千草堂 | 25 | 香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(25) | https://www.hkcct.com.hk/products/cct-zhengchangwan | Official site of 香港千草堂醫藥有限公司. |
| 德泰堂 | 25 | 德泰堂中藥廠有限公司(25) | https://www.takthaitong.com.hk/product_01.html | Official manufacturer site; also has takthaitongeshop.com. |
| 永春堂 | 24 | 北京製藥廠 (聯益葯業有限公司經營)(23)；聯益葯業有限公司(1) | https://lypmedicine.com/product/hkp-14525%ef%bc%bb%e6%b0%b8%e6%98%a5%e5%a0%82%ef%bc%bd%e5%a4%a9%e9%ba%bb%e4%b8%b8/ | Official holder site. |
| 鴻運 | 24 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(23)；鴻運貿易(國際)有限公司(1) | https://www.hungwin.hk/%E9%B4%BB%E9%81%8B%E7%89%8C%E7%99%BE%E8%8D%89%E6%B2%B9-1x40ml | Official group site with 鴻運 product pages. |
| 香港永明製藥 | 21 | 永明公司 (永盛國際企業有限公司經營)(21) | https://www.wmm.com.hk/products/info.html?id=214 | Sample 速去痰 and 虔修六神丸 were not confirmed on opened pages; official product pag... |
| 珊瑚牌 | 20 | 海山堂藥業有限公司(20) | http://www.hysan-pharm.com/product.php?CategoryID=9&Language=chi&ProductID=50 | Official manufacturer site of 海山堂藥業有限公司. Sample 七0一跌打鎮痛膏 not seen on opened p... |
| 海山牌 | 19 | 海山堂藥業有限公司(17)；何知我製藥廠 (鼎發貿易有限公司經營)(1)；香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(1) | http://www.hysan-pharm.com/product.php?CategoryID=1&Language=chi&ProductID=7 | 主體持有人海山堂藥業官網有海山牌目錄與產品頁。另有何知我、千草堂各 1 條少數持有記錄。 |
| 爾康堂 | 19 | 康溢醫藥有限公司(19) | https://canhealth-pharm.com/3wlpj7JBo1KO?product_id=930&id=84347 | 持有人官方網店可打開爾康堂目錄與產品頁。樣本田七千斤拔跌打酒 HKC-09222 與已打開的正骨水 HKC-09221 為相近系列；強力傷痛油、滴珠正紅花... |
| 金蝠牌 | 19 | 皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營)(19) | https://king-crown.com/product-category/brand/golden-bat/ | 單一持有人。官網有金蝠牌目錄與產品頁。樣本疳積散未在該藥油膏布目錄出現。 |
| 嶺南 | 18 | 嶺南藥廠(香港)有限公司(18) | http://lingnam.hk/index.php/tc/products/lingnam/item/lingnam-5 | 單一持有人。官網有嶺南品牌目錄與產品頁。 |
| 怡安堂 | 18 | 順升實業有限公司(18) | https://www.yeeontong.com.hk/07465 | 官方購物網站有怡安堂目錄與樣本產品頁。 |
| 恒昌隆 | 18 | 恒昌隆藥品有限公司(18) | https://hk-hcl.com/product/燕窩蟲草養陰寶200克裝 | 公開網店品牌為恆昌隆燕窩參茸行；註冊持有人為恒昌隆藥品有限公司，舊站把兩者並列。 |
| 永明製藥 | 18 | 永明公司 (永盛國際企業有限公司經營)(17)；華達藥業有限公司(1) | https://www.wmm.com.hk/products | 持有人官網有永明產品目錄及 HKC 編號。本批樣本藥油未在目前公開目錄列出。另有 1 條華達持有。 |
| 東大 | 17 | 濟生堂製藥廠有限公司(14)；東大藥業公司(2)；東方國際保健品有限公司(1) | https://www.chaisentomg.com/products/east-great-cazebo | 主體持有人官網可對上東大樣本。另有東大藥業公司及東方國際少數持有記錄。 |
| 寶和堂 | 16 | 寶和堂製藥廠有限公司(15)；香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(1) | https://www.hkpowotong.com/產品目錄 | 主體持有人官網目錄印有樣本 HKC 編號。另有 1 條千草堂持有記錄。 |
| 金城牌 | 16 | 北京製藥廠 (聯益葯業有限公司經營)(14)；聯益葯業有限公司(1)；關東百源堂(靈藥德興堂)聯合藥廠有限公司(1) | https://lypmedicine.com/product/hkp-10556［金城牌］抗骨增生丸 | 持有人官網有金城牌目錄與產品頁，頁面印有 HKP-10556。另有百源堂 1 條持有記錄。 |
| 長城牌 | 16 | 明華(香港)企業有限公司(13)；美利加藥廠有限公司(1)；國源國藥(香港)製藥集團有限公司(1) | https://www.mingwahshop.com/product/長城牌養陰清肺糖漿/ | 主體持有人官方網店有長城牌目錄與樣本產品頁。明華自述為經銷商。另有三個少數持有人未在此站出現。 |
| 馮榮太 | 16 | 香港榮燊製藥廠 (長江貿易公司經營)(16) | https://www.wingsundrugfty.com/product/馮榮太萬應骨刺膏 | 單一持有人。官網有馮榮太產品目錄與樣本產品頁。 |
| 同興隆 | 15 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(14)；鴻運貿易(國際)有限公司(1) | https://hungwin.hk/同興隆 | 持有人官方網店有同興隆目錄。樣本追風降濕萬應膏未在該目錄出現。 |
| 永濟堂 | 15 | 北京製藥廠 (聯益葯業有限公司經營)(14)；聯益葯業有限公司(1) | https://lypmedicine.com/product-category/永濟堂/ | 持有人官網有永濟堂目錄與產品頁。樣本未在目前商店頁出現。 |
| 陳老二 | 15 | 香港陳老二藥廠有限公司(15) | https://chanloyi.com/product/birds-nest-liver-care-capsule/ | 單一持有人。官網有產品目錄與樣本產品頁。 |
| 德國皇 | 14 | 皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營)(14) | https://king-crown.com/product/hkc-04314 | 單一持有人。官網有德國皇目錄與樣本產品頁。 |
| 怡安堂星加坡大力猴 | 14 | 順升實業有限公司(14) | https://www.yeeontong.com.hk/yeeontong-pingonoil | 官方網店以怡安堂大力猴／星加坡大力猴名稱出售，持有人與註冊一致。 |
| 真龍 | 14 | 真龍藥業公司(14) | https://www.chunlung.com/products/真龍骨刺靈油 | 註冊持有人為真龍藥業公司；公開網店署名真龍藥業(香港)有限公司。 |
| 陳李濟  杏和堂 | 14 | 香港陳李濟藥廠有限公司(14) | https://www.chanlichai.com.hk/index.php?product_id=12&route=product%2Fproduct | 官網以英文品名為主，產品頁 Model 欄印有註冊編號。 |
| 龍德牌 | 14 | 北京製藥廠 (聯益葯業有限公司經營)(13)；聯益葯業有限公司(1) | https://lypmedicine.com/product/hkp-10559［龍德牌］六味地黃丸 | 持有人官網有龍德牌目錄與產品頁。樣本未在目前商店頁出現。 |
| 公牛牌 | 13 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(10)；鴻運貿易(國際)有限公司(3) | https://hungwin.hk/%E5%85%AC%E7%89%9B%E7%89%8C%E9%A2%A8%E7%97%9B%E6%B4%BB%E7%B5%A1%E6%AD%A2%E7%97%9B%E8%86%8F-1x10%E7%89%87%E8%A3%9D-2%E7%9B%92 | 持有人鴻運貿易官網有公牛牌產品頁。 |
| 怡樂堂 | 13 | 順升實業有限公司(13) | https://www.yeeontong.com.hk/%E6%80%A1%E6%A8%82%E5%A0%82 | 官方購物網站可打開品牌目錄與產品頁。樣本中的姑嫂調經丸等未在該目錄核對。 |
| 星洲 | 12 | 星洲藥業(11)；浦泰有限公司(1) | https://singaporemedicine.com.hk/product/hkc-01934/ | 另有 1 條持有人為浦泰有限公司，主體產品可在星洲藥業官網核對。 |
| 百源堂 | 12 | 關東百源堂(靈藥德興堂)聯合藥廠有限公司(12) | https://www.pakyuentong.com/pills/yeunggonyuen | 官網產品頁可打開。本次正文未讀到 HKC-03591，搜尋摘要曾寫 HKP-03591。 |
| 蜈蚣王標蜈蚣王 | 12 | 順升實業有限公司(12) | https://www.yeeontong.com.hk/ru-wosokoil | 官方購物網站有該品牌目錄與產品頁。 |
| 京壇牌 | 11 | 北京製藥廠 (聯益葯業有限公司經營)(11) | https://lypmedicine.com/product/hkp-14553%ef%bc%bb%e4%ba%ac%e5%a3%87%e7%89%8c%ef%bc%bd%e8%8a%b1%e8%9b%87%e8%a7%a3%e7%99%a2%e4%b8%b8/ | 官網同時使用京檀牌與京壇牌寫法。樣本珠珀燕窩類未在商店列出。 |
| 杏明堂 | 11 | 香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(11) | https://www.hkcct.com.hk/products/hmt-agastachis-pill | 持有人官網有杏明堂產品頁。 |
| 真威龍 | 11 | 華星製藥有限公司(11) | http://waifat.com.hk/product_details.php-45.html | 產品頁在集團姊妹公司威發網站。樣本風痛靈油、骨痛靈油、千里追風油未逐一打開。 |
| 笑佛牌 | 11 | 美利加藥廠有限公司(8)；香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(2)；華達藥業有限公司(1) | http://shop.merika.com.hk/index.php?manufacturer_id=10&route=product%2Fmanufacturer%2Finfo | 主體持有人官網商店有笑佛牌目錄。另有千草堂、華達少量持有記錄。 |
| 黎氏藥業 | 11 | 黎昇中藥廠有限公司(11) | https://laismedicine.com/bmhClass/%E7%94%A2%E5%93%81%E7%B0%A1%E4%BB%8B.htm | 官網產品頁可打開並對上樣本註冊編號。 |
| 何濟公 | 10 | 康溢醫藥有限公司(7)；歐化藥業(香港)有限公司(3) | https://hochaikung.com.hk/%e4%bd%95%e6%bf%9f%e5%85%ac%e6%9d%9c%e9%b5%91%e6%ad%a2%e5%92%b3%e9%9c%b2/ | 品牌官網可打開樣本產品頁。註冊持有人為康溢/歐化，與何濟公藥廠關係宜在後續核對時一併記錄。 |
| 公益 | 10 | 嶺南藥廠(香港)有限公司(10) | http://www.lingnam.hk/index.php/tc/products/koong-yick/item/koungyick-4 | 持有人官網有公益品牌目錄與產品頁。 |
| 順心堂 | 10 | 香港永康製藥有限公司(10) | https://www.winghonghk.com/index.php?c=category&id=27 | 官網有順心堂產品目錄。樣本中國天然靈芝 HKC-01309、健腎王未在該目錄出現。 |
| 南洋星加坡怡樂堂 | 9 | 順升實業有限公司(9) | https://www.yeeontong.com.hk/yeelok-redoil | 網店品牌寫怡樂堂，註冊商標為南洋星加坡怡樂堂。 |
| 回春堂 | 9 | 香港回春堂中藥廠 (美國草藥研究有限公司經營)(6)；東方國際保健品有限公司(2)；歐化藥業(香港)有限公司(1) | https://www.hkhuichuntang.com/products/12s-%E5%9B%9E%E6%98%A5%E5%A0%82%E4%BA%94%E5%AF%B6%E6%95%A3 | 網店同時售賣其他保健品牌；樣本骨痛油持有人為歐化，與回春堂廠關係需另核。 |
| 培力 | 9 | 香港生物科技研究院有限公司(6)；科達藥業有限公司(2)；培力(香港)健康產品有限公司(1) | https://eshop.purapharm.com/zh-hans/products/liver-formula | 樣本培力清醇配方 HKC-09380 本次未在網店找到對應頁；多數註冊持有人為香港生物科技研究院，與培力品牌關係需後續對照。 |
| 壽康堂 | 9 | 北京製藥廠 (聯益葯業有限公司經營)(8)；聯益葯業有限公司(1) | https://lypmedicine.com/product/hkp-01740%ef%bc%bb%e5%a3%bd%e5%ba%b7%e5%a0%82%ef%bc%bd%e7%b2%be%e8%a3%bd%e5%bc%ba%e5%8a%9b%e5%a4%a9%e5%96%9c%e4%b8%b8/ | 目錄目前只列一款壽康堂產品，樣本宮中寶、消腫活絡膏、白鳳丸未在本次目錄見到。 |
| 德國草藥 | 9 | 香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(9) | https://www.hkcct.com.hk/products/ghp-potenzagy | 官網目前只列兩款德國草藥產品，樣本中的肝寶樂、抗骨靈、漢斯堡腦活素未在本次打開的目錄見到。 |
| 龍虎豹 | 9 | 星洲藥業(8)；華星製藥有限公司(1) | https://singaporemedicine.com.hk/product/hkc-01264/ | 樣本三蛇虎標青竹油、山打根止痛膏本次未逐頁核對。 |
| 寶珠牌 | 8 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(8) | https://www.hungwin.hk/%E5%AF%B6%E7%8F%A0%E7%89%8C%E6%8E%92%E6%AF%92%E7%BE%8E%E9%A1%8F%E5%AF%B6-60%E7%B2%92 | 樣本烏雞白鳳丸、七厘散、猴棗散本次未在官網以寶珠牌名稱逐頁核對。 |
| 百草堂有限公司 | 8 | 百草堂有限公司(8) | https://winsorhealth.com/%E7%94%A2%E5%93%81%E8%B3%87%E8%A8%8A/ | 此百草堂有限公司與百草堂(香港)中草藥製造商有限公司不是同一間。 |
| 神威藥業 | 8 | 中國神威藥業(香港)有限公司(8) | https://www.shineway.com.hk/sc/products_dosage.aspx | 目錄為集團產品名單，個別產品詳情頁本次未再深入。 |
| 種福堂 | 8 | 傲然藥業(香港)有限公司(8) | https://www.sinohk.com/product/%e6%a1%82%e6%9e%9d%e8%8c%af%e8%8b%93%e8%86%a0%e5%9b%8a/ | 產品頁本次正文未讀到 HKC 編號。 |
| 維特健靈 | 8 | 維特健靈大藥廠(8) | https://www.vitagreen.com/products/30-21 | 官網產品頁可打開；註冊編號本次產品正文未逐條讀出。 |
| 華觀堂正宗張真人 | 8 | 順升實業有限公司(8) | https://www.yeeontong.com.hk/index.php?product_id=307&route=product%2Fproduct | 網店品牌寫華觀堂，註冊商標為華觀堂正宗張真人。 |
| 靈芝堂 | 8 | 美利加藥廠有限公司(5)；香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(1)；百健堂製藥(香港)有限公司(1) | http://shop.merika.com.hk/index.php?product_id=82&route=product%2Fproduct | 商城標價為人民幣，頁面未完整顯示美利加藥廠名稱；其餘持有人的靈芝堂產品未在此站核對。 |
| 茶花牌 | 7 | 建興隆葯業有限公司(7) | https://kianhinleong.com.hk/product_details?id=hkc00116-40g | 本次打開的產品頁正文未完整顯示註冊編號，目錄與樣本名稱一致。 |
| 金杯牌 | 7 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(7) | https://www.hungwin.hk/%E9%87%91%E6%9D%AF%E7%89%8C%E7%B4%94%E6%AD%A3%E7%B4%94%E6%AD%A3%E7%8F%8D%E7%8F%A0%E6%9C%AB-6%E5%B0%8F%E7%93%B61%E7%9B%92 | 持有人官方網店可打開，樣本珍珠末、猴棗散能以頁面 HKC 對上。樣本烏雞白鳳丸 HKC-06640 本輪未在網店找到獨立產品頁。 |
| 吉星堂 | 6 | 吉星堂有限公司(6) | https://www.keyspeutic.com/products/strengthening-pills-for-stomach | Official 吉星堂有限公司 site with matching 固本丸 product pages. |
| 太和洞 | 6 | 太和洞藥廠有限公司(6) | https://www.taiwotung.com/products/%E3%80%90%E5%A4%AA%E5%92%8C%E6%B4%9E%E3%80%91%E8%85%8E%E8%99%A7%E4%B8%B83%E6%A8%BD%E8%A3%9D | Official 太和洞藥廠 site with matching 腎虧丸 and 久咳丸 product pages. Older /home/prod... |
| 星加坡白虎標青龍白虎十三蛇 | 6 | 星加坡魚尾獅(國際)藥油廠(6) | https://singapore-merlion.com/products/white-tiger-label-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E7%99%BD%E8%99%8E%E6%A8%99%E9%9D%92%E9%BE%8D%E7%99%BD%E8%99%8E%E5%8D%81%E4%B8%89%E8%9B%87%E6%B4%BB%E7%B5%A1%E6%B2%B9 | Same official manufacturer site as 星加坡魚尾獅. |
| 星加坡魚尾獅 | 6 | 星加坡魚尾獅(國際)藥油廠(6) | https://singapore-merlion.com/products/merlion-label-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E9%AD%9A%E5%B0%BE%E7%8D%85%E6%B4%BB%E7%B5%A1%E6%B2%B9 | Official manufacturer site. Product names and holder match the batch samples. |
| 星加坡龍王標 | 6 | 星加坡魚尾獅(國際)藥油廠(6) | https://singapore-merlion.com/products/dragon-king-label-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E9%BE%8D%E7%8E%8B%E6%A8%99%E6%B4%BB%E7%B5%A1%E6%B2%B9 | Same official manufacturer site as 星加坡魚尾獅. |
| 東健牌 | 6 | 東衍(香港)有限公司(6) | http://tongune.com/index.php/r-202.html | Official brand site tongune.com. Catalog and product page match the three sam... |
| 綠養坊 | 6 | 香港生物科技研究院有限公司(6) | https://www.nutrigreen.com/products/liver | Official brand shop. 養肝專方 can be matched. Holder on the register is 香港生物科技研究院... |
| 美國寶 | 6 | 皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營)(6) | https://king-crown.com/product-category/brand/usa-pool/ | 官方持有人網站可打開，樣本三條均有產品頁。編號出現在網址，正文以品名與包裝對照。 |
| 虎 | 6 | 虎豹兄弟國際(香港)有限公司(4)；虎標萬金油(香港)有限公司(2) | https://www.tigerbalm.com/hk/product/tiger-balm-white-ointment/ | Trademark in the register is 虎; official site uses 虎標. Samples 萬金油軟膏、虎標萬金油、虎油... |
| 南聯 | 5 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(5) | https://www.hungwin.hk/%E5%8D%97%E8%81%AF%E8%BF%BD%E9%A2%A8%E9%80%8F%E9%AA%A8%E4%B8%B8-1x60%E7%B2%92%E8%A3%9D | Official holder shop. Unique brand/name/holder match. Search snippet had show... |
| 星加坡星標龍吟十八虎 | 5 | 星加坡魚尾獅(國際)藥油廠(5) | https://singapore-merlion.com/collections/star-%E6%98%9F%E6%A8%99-%E9%BE%8D%E5%90%9F%E5%8D%81%E5%85%AB%E8%99%8E | Official manufacturer site. Unique trademark/name match to samples 正黑鬼油 HKC-1... |
| 星加坡虎王標龍騰虎躍十三蛇 | 5 | 星加坡魚尾獅(國際)藥油廠(5) | https://singapore-merlion.com/collections/%E8%99%8E%E7%8E%8B%E6%A8%99 | Official manufacturer site. Unique trademark/name match. Search snippet had s... |
| 星加坡追風虎標 | 5 | 星加坡魚尾獅(國際)藥油廠(5) | https://singapore-merlion.com/products/wind-chasing-tiger-label-thousand-mile-wind-medicated-oil-%E6%98%9F%E5%8A%A0%E5%9D%A1%E8%BF%BD%E9%A2%A8%E8%99%8E%E6%A8%99%E5%8D%83%E9%87%8C%E8%BF%BD%E9%A2%A8%E6%B2%B9 | Official manufacturer site. Unique trademark/name match. Search snippet had s... |
| 永明 | 5 | 永明公司 (永盛國際企業有限公司經營)(5) | https://wmm.com.hk/products?id=108 | Official manufacturer catalog. Contact page names 永明公司（永盛國際企業公司經營）. Sample 疳積... |
| 獅馬龍 | 5 | 英吉利製葯廠有限公司(5) | https://shimalong.hk/portfolio/smlslqfy | Official brand/manufacturer site. Pages still print transitional HKP numbers ... |
| 白猴牌 | 5 | 真龍藥業公司(5) | https://www.chunlung.com/products/%E7%99%BD%E7%8C%B4%E7%89%8C%E8%A1%80%E7%AB%AD%E7%B3%BB%E5%88%97%E6%B4%BB%E7%B5%A1%E6%B2%B9 | Official brand/manufacturer shop. Unique 白猴牌 + 活絡油 / 千里追風油 match to batch sam... |
| 萬壽商標 | 5 | 香港回春堂中藥廠 (美國草藥研究有限公司經營)(5) | https://www.hkhuichuntang.com/products/10s-wan-shou-bo-ying-dan | Official holder shop. Unique trademark/name match to samples 保嬰丹 HKC-05692、回春... |
| 金虎頭 | 5 | 星洲藥業(5) | https://singaporemedicine.com.hk/product/hkc-04461/ | Official 星洲藥業 site with 金虎頭 catalog. One sample name is a 星洲 product rather t... |
| 馬世良堂 | 5 | 香港馬世良堂製藥有限公司(5) | https://masaileungtong.hk/ | Official manufacturer homepage is public and names the batch sample products ... |
| 馬克博士 | 5 | 鴻運貿易(國際)有限公司(5) | https://hungwin.hk/%E5%BE%B7%E5%9C%8B%E5%88%A9%E8%86%BD%E7%B4%A0-1x60%E7%B2%92%E8%A3%9D | Official holder shop. Unique brand/name/holder match. Samples 德國強力活腦素膠囊 HKC-1... |
| 黃道益 | 5 | 黃道益活絡油有限公司(5) | https://www.wongtoyick.com.hk/ | Homepage reconfirmed HKC-01668. Batch samples are 活絡油(配方 III) HKC-16751、活絡油(配... |
| 黃飛鴻 | 5 | 美利加藥廠有限公司(5) | http://shop.merika.com.hk/index.php?manufacturer_id=15&route=product%2Fmanufacturer%2Finfo | Holder 美利加藥廠 official shop lists 黃飛鴻 products that can be matched by unique b... |

### 長尾品牌（產品數 < 5）

長尾品牌按主要持有人歸組。每個品牌名稱後面括號是產品數。

- **星加坡魚尾獅(國際)藥油廠**（4 個品牌）：南洋星加坡誠濟堂(3)、南洋星加坡雙虎標(2)、星加坡千里虎標(2)、星加坡江師父(2)
- **關東百源堂(靈藥德興堂)聯合藥廠有限公司**（3 個品牌）：天字牌(3)、林利源(2)、百源堂/葉天士(2)
- **順升實業有限公司**（2 個品牌）：雷春堂(4)、日本威力(2)
- **濟生堂製藥廠有限公司**（1 個品牌）：克療痰(4)
- **和順堂(國際)醫藥有限公司**（1 個品牌）：學者靈芝(4)
- **漢生堂藥業有限公司**（1 個品牌）：漢生堂(4)
- **南山堂中醫跌打**（1 個品牌）：南山堂(3)
- **班中八和堂(香港)有限公司**（1 個品牌）：班中八和堂(3)
- **香港回春堂中藥廠 (美國草藥研究有限公司經營)**（1 個品牌）：羚羊牌(3)
- **嶺南藥廠(香港)有限公司**（1 個品牌）：茂隆(3)
- **協通事業有限公司**（1 個品牌）：協通事業(2)
- **歐化藥業(香港)有限公司**（1 個品牌）：唐太宗(2)
- **香港天壽堂藥行有限公司**（1 個品牌）：姑嫂牌(2)
- **平安膏有限公司**（1 個品牌）：平安(2)
- **香港正安堂藥廠有限公司**（1 個品牌）：正安堂(2)
- **虎豹兄弟國際(香港)有限公司**（1 個品牌）：虎標(2)
- **美加康醫藥保健公司**（2 個品牌）：大佛喉露(1)、大佛水(1)
- **黃氏國際藥業有限公司**（1 個品牌）：健絡通(1)
- **潘高壽**（1 個品牌）：潘高壽(1)
- **瑞士綠寶大藥廠有限公司**（1 個品牌）：目經(1)
- **景豐香港貿易有限公司**（1 個品牌）：飛鷹(1)


## 不可用品牌

共 501 個。其中產品數 ≥ 5 的 68 個，長尾 433 個。

### 產品數 ≥ 5

| 品牌 | 產品數 | 主要持有人 | 網址 | 備註 |
|------|--------|------------|------|------|
| 萃健 | 190 | 萃健貿易發展有限公司(190) | — | Do not use tcmhongkong.com as an official brand site. |
| 金波士 星加坡鴻威藥業公司 | 72 | 星加坡鴻威藥業公司(72) | https://spheadway.com/ | Site blocked or unavailable during this check. Sample names 雙童標千里追風油 and 獅子油 ... |
| 宜利 | 22 | 宜利天然保健品有限公司(18)；宜利製藥廠香港有限公司(4) | http://www.m-a.com.hk/ | Site blocked or offline during this check. |
| 香港百健園 | 17 | 百健堂製藥(香港)有限公司(15)；健力(股份)貿易有限公司(2) | — | 無官方品牌或製造商產品網站。兩個持有人共用百健園商標。 |
| 星加坡鴻威藥業公司 瑪時打 | 15 | 星加坡鴻威藥業公司(15) | https://www.spheadway.com/ | 候選官網目前無法打開。萬寧／屈臣氏頁面不作官方來源。 |
| 十明堂 | 14 | 十明堂有限公司(14) | http://www.solarplus.hk/ | 候選域名只有停放頁。 |
| 古林牌 | 14 | 古林堂藥廠 (大宏貿易有限公司經營)(14) | — | 零售藥房頁不作官方來源。 |
| 梅花牌 | 14 | C．T．Y．中藥製藥廠(14) | — | 新加坡梅花牌與香港持有人 C.T.Y.中藥製藥廠不是同一來源。 |
| 金波士  星加坡鴻威藥業公司 | 13 | 星加坡鴻威藥業公司(13) | https://spheadway.com/ | 官網目前無法打開。萬寧/屈臣氏頁面不作官方來源。 |
| 康富 | 12 | 康富藥業公司(12) | — | 無官方品牌或製造商產品網站。 |
| 星加坡鴻威藥業公司 降龍十八虎蛇 | 12 | 星加坡鴻威藥業公司(12) | https://www.spheadway.com/index.php/product3 | 與金波士同一官網，目前無法打開產品頁。 |
| 錦柏堂 | 12 | 香港錦柏堂藥業有限公司(11)；香港千草堂醫藥有限公司(1) | — | 無官方產品網站。 |
| 香港萬育園 | 12 | 百健堂製藥(香港)有限公司(10)；健力(股份)貿易有限公司(2) | — | 無官方品牌或製造商產品網站。 |
| 鴛江 | 12 | 永安葯業公司(12) | — | 無官方產品網站。裕華網店不作官方來源。 |
| 星加坡鴻威藥業公司 思祖瑪 | 10 | 星加坡鴻威藥業公司(10) | https://spheadway.com/ | 與金波士、降龍十八虎蛇同一官網，目前無法打開。 |
| 百成堂 | 10 | 百成堂藥廠有限公司(10) | https://www.pakshingtong.com/ | 官網被訪問限制擋住，未能核對產品頁。 |
| 金雞嘜 | 10 | 百草堂(香港)中草藥製造商有限公司(9)；永明公司 (永盛國際企業有限公司經營)(1) | — | 主要持有人百草堂(香港)中草藥製造商未找到官方產品網站。 |
| 仁孝堂 | 9 | 健力(股份)貿易有限公司(3)；香港回春堂中藥廠 (美國草藥研究有限公司經營)(3)；百健堂製藥(香港)有限公司(2) | — | 多持有人，未找到仁孝堂官方產品網站。 |
| 健康寶 | 9 | 東方國際保健品有限公司(8)；艾爾奇有限公司(1) | https://www.oihpcl.com/ | 持有人公司網站存在，但沒有健康寶產品頁。 |
| 和康堂 | 9 | 健力(股份)貿易有限公司(5)；東方國際保健品有限公司(2)；百健堂製藥(香港)有限公司(2) | — | 三個持有人均未找到可打開的和康堂產品官網。 |
| 富爾康 | 9 | 富華醫藥科技有限公司(9) | — | 未找到官方產品網站。 |
| 拿督牌 | 9 | 歐化藥業(香港)有限公司(9) | https://www.eaglemedicatedoil.com.hk/ | 持有人有飛鷹品牌站，但沒有拿督牌產品頁。 |
| 星加坡鴻威藥業公司 萬嘉力 | 9 | 星加坡鴻威藥業公司(9) | https://www.spheadway.com/ | 候選官網現時無法打開產品頁，且公開產品以金波士為主，萬嘉力對應未核實。 |
| 松鶴牌 | 9 | 三江行(8)；良偉有限公司(1) | — | 無官方品牌或製造商產品網站。 |
| 青活 | 9 | 艾爾奇有限公司(8)；北京製藥廠 (聯益葯業有限公司經營)(1) | http://www.alagategroup.com/zh-index.html | 未找到青活官方產品網站。 |
| 新永安 | 8 | 新永安藥業有限公司(8) | — | 無官方產品網站。 |
| 欣泽霏 | 8 | 香港國標檢驗檢測有限公司(7)；美利加藥廠有限公司(1) | — | 未找到可打開的欣泽霏產品網站。 |
| 永誥堂 | 8 | 百草堂(香港)中草藥製造商有限公司(6)；永明公司 (永盛國際企業有限公司經營)(2) | — | 未找到永誥堂官方產品網站。 |
| 源興堂 | 8 | 百草堂(香港)中草藥製造商有限公司(8) | — | 勿與百草堂有限公司官網混淆。 |
| 華佗 | 8 | 華寧國產葯品公司(8) | — | 未找到香港持有人官方產品網站。 |
| 香港萬杏園 | 8 | 百健堂製藥(香港)有限公司(7)；健力(股份)貿易有限公司(1) | — | 無官方產品網站。 |
| 京 | 7 | 健力(股份)貿易有限公司(7) | — | 商標名稱過於簡短，未找到持有人或品牌官方產品網站。 |
| 保心安 | 7 | 保心安藥廠有限公司(7) | https://www.posumon.com.hk/ | 官網仍在更新中，產品頁打不開。本輪維持不可用。 |
| 合興堂 | 7 | 百草堂(香港)中草藥製造商有限公司(7) | — | 無官方產品網站。 |
| 昌盛堂 | 7 | 百草堂(香港)中草藥製造商有限公司(7) | — | 無官方產品網站。 |
| 星加坡鴻威藥業公司 天馬牌 | 7 | 星加坡鴻威藥業公司(7) | https://www.spheadway.com/ | 候選官網現時無法打開產品頁。 |
| 星加坡鴻威藥業公司 銀龍標 | 7 | 星加坡鴻威藥業公司(7) | https://spheadway.com/ | 候選官網本輪無法打開。零售頁不作官方來源。 |
| 樂壽堂 | 7 | 百草堂(香港)中草藥製造商有限公司(7) | — | 主要持有人未找到官方產品網站。 |
| 金杏商標 | 7 | 香港保和堂製藥有限公司(7) | http://www.bht123.com/ | 候選官網無法打開。勿把寶和堂 hkpowotong.com 當作金杏商標來源。 |
| 五福商標 | 6 | 康富藥業公司(6) | — | 零售藥房頁不作官方來源。 |
| 仁福堂 | 6 | 百健堂製藥(香港)有限公司(5)；東方國際保健品有限公司(1) | — | No official product website found after search. Two holders. |
| 信德堂 | 6 | 百草堂(香港)中草藥製造商有限公司(6) | — | No official product website found for this holder/brand. |
| 偉信 | 6 | 偉信(香港)貿易有限公司(5)；東方國際保健品有限公司(1) | — | 主要持有人未找到官方產品網站。偉信行 wilsonhk.com 是另一間公司，不能當作偉信(香港)貿易官網。 |
| 威斯蘭 | 6 | 威斯蘭製藥(香港)有限公司(6) | — | 無官方產品網站。 |
| 星加坡鴻威藥業公司 | 6 | 星加坡鴻威藥業公司(6) | https://spheadway.com/ | 候選官網本輪無法打開。 |
| 星加坡鴻威藥業公司 獅城 | 6 | 星加坡鴻威藥業公司(6) | https://spheadway.com/ | Candidate official site was unreachable during this audit (404/timeout). Reta... |
| 星加坡鴻威藥業公司 金波士 | 6 | 星加坡鴻威藥業公司(6) | https://spheadway.com/ | 候選官網本輪無法打開。 |
| 祖廟 | 6 | 健力(股份)貿易有限公司(6) | — | No official product website found after search. |
| 綠島 | 6 | 綠島中醫藥國際集團有限公司(6) | https://www.greenisland.cn/ | 舊官網域名已轉為出售頁，不再提供公司產品目錄。 |
| 贝盛 | 6 | 貝盛(香港)藥業有限公司(6) | — | 無官方產品網站。零售頁不作官方來源。 |
| 香港名寶堂 | 6 | 百健堂製藥(香港)有限公司(6) | — | No official product website found after search. |
| 香港萬園豐 | 6 | 百健堂製藥(香港)有限公司(6) | — | 無官方產品網站。 |
| 何熙明 | 5 | 養吾堂藥廠有限公司(5) | https://www.careumed.com/ | Distributor site is not an official brand/manufacturer catalog for these samp... |
| 同仁堂   泉昌 | 5 | 泉昌有限公司(5) | https://www.chuanchiong.com.hk/ | Candidate official agent site exists, but this audit could not open it (timeo... |
| 同元堂 | 5 | 國華參茸葯行(3)；新興制葯廠(2) | — | Two holders. Taiwan 同元堂蔘藥行 is unrelated. |
| 布朗醫生 | 5 | 梁培基藥廠(澳門)有限公司(4)；萬山堂大健康有限公司(1) | https://mststore.com/ | Two holders. Opened 萬山堂 page is informational, not a matching pCm catalog. Re... |
| 廣藥 | 5 | 健力(股份)貿易有限公司(3)；百健堂製藥(香港)有限公司(2) | — | No official Hong Kong brand/manufacturer product website found. Two holders. |
| 星加坡鴻威藥業公司 如意龍 | 5 | 星加坡鴻威藥業公司(5) | https://www.spheadway.com/ | Candidate official site is blocked/unreachable this round. Public brand on se... |
| 榮德堂 | 5 | 佛教華夏中醫學院有限公司(5) | https://vassarcmc.net/ | Holder site exists but is informational only, with no 榮德堂 product catalog. |
| 歐美藥業 | 5 | 歐美藥業集團有限公司(5) | — | Batch samples include 保嬰丹 HKC-17954、天黃猴棗散 HKC-17946、救心金丸 HKC-17955. 余仁生 保嬰丹 i... |
| 象嘜 | 5 | 康富藥業公司(4)；國源國藥(香港)製藥集團有限公司(1) | — | No official product website found after search. Two holders. |
| 造济堂 | 5 | 香港國標檢驗檢測有限公司(5) | — | Brand/holder relationship is unclear and no official product pages were opened. |
| 金波士 | 5 | 星加坡鴻威藥業公司(5) | https://spheadway.com/ | Candidate official site was unreachable during this audit (404/timeout). |
| 陳日興 | 5 | 陳日興制葯廠(5) | — | No official product website found after search. |
| 香港健康園 | 5 | 百健堂製藥(香港)有限公司(5) | — | Same holder as 香港鄭富堂 and 香港和康堂. |
| 香港和康堂 | 5 | 百健堂製藥(香港)有限公司(4)；健力(股份)貿易有限公司(1) | — | Two holders, same pattern as 香港鄭富堂 / 香港健康園. |
| 香港鄭富堂 | 5 | 百健堂製藥(香港)有限公司(4)；健力(股份)貿易有限公司(1) | — | Two holders. Registry pages were not treated as official brand sites. |
| 黃立光 | 5 | 黃立光葯業有限公司(5) | — | Retailer product pages were not treated as official brand sites. |

### 長尾品牌（產品數 < 5）

長尾品牌按主要持有人歸組。每個品牌名稱後面括號是產品數。

- **星加坡鴻威藥業公司**（61 個品牌）：星加坡鴻威藥業公司 金滿堂(4)、星加坡鴻威藥業公司  金波士(3)、星加坡鴻威藥業公司  降龍十八虎蛇(3)、星加坡鴻威藥業公司 寶鼎(3)、星加坡鴻威藥業公司 雙童標(3)、星加坡鴻威藥業公司 龍虎標(3)、金波士 星加坡鴻威藥業公司 老鼠仔標(3)、金波士 星加坡鴻威藥業公司 降龍十八虎蛇(3)、龍虎標  星加坡鴻威藥業公司(3)、龍虎標 星加坡鴻威藥業公司(3)、星加坡鴻威藥業公司  思祖瑪(2)、星加坡鴻威藥業公司 四隆堂(2)、星加坡鴻威藥業公司 孖魚標(2)、星加坡鴻威藥業公司 萬龍堂(2)、金波士   星加坡鴻威藥業公司(2)、金波士 星加坡鴻威藥業公司 三蛇虎標(2)、金波士 星加坡鴻威藥業公司 下山虎(2)、金波士 降龍十八虎蛇(2)、北京城(1)、同德堂(1)、天山牌(1)、星加坡金波士(1)、星加坡鴻威藥業 銀龍標(1)、星加坡鴻威藥業公司   銀龍標(1)、星加坡鴻威藥業公司  如意龍(1)、星加坡鴻威藥業公司  孖魚標(1)、星加坡鴻威藥業公司  獅城(1)、星加坡鴻威藥業公司  長春(1)、星加坡鴻威藥業公司 七星堂(1)、星加坡鴻威藥業公司 公雞牌(1)、星加坡鴻威藥業公司 冠隆號(1)、星加坡鴻威藥業公司 同德堂(1)、星加坡鴻威藥業公司 彩雀標(1)、星加坡鴻威藥業公司 思袓瑪(1)、星加坡鴻威藥業公司 星加坡鴻威(1)、星加坡鴻威藥業公司 茂隆怡保(1)、星加坡鴻威藥業公司 金波士 天隆號怡保(1)、星加坡鴻威藥業公司 金波士 芬隆(1)、星加坡鴻威藥業公司 金波士 龍虎標(1)、星加坡鴻威藥業公司 鴻威(1)、星加坡鴻威藥業公司 黃大仙(1)、紅駿生堂天馬牌(1)、綠駿生堂天馬牌(1)、金坡士 星加坡鴻威藥業公司 老鼠仔標(1)、金波囉 星加坡鴻威藥業公司 寶鼎(1)、金波士  星加坡鴻威藥業公司  慈恩大師(1)、金波士  星加坡鴻威藥業公司 降龍十八虎蛇(1)、金波士 星加坡鴻威藥業公司  老鼠仔標(1)、金波士 星加坡鴻威藥業公司  降龍十八虎蛇(1)、金波士 星加坡鴻威藥業公司 思羅安(1)、金波士 星加坡鴻威藥業公司 木枳(1)、金波士 星加坡鴻威藥業公司 神木一條根(1)、金波士 星加坡鴻威藥業公司 羅浮山(1)、金波士 星加坡鴻威藥業公司 老人牌(1)、金波士 星加坡鴻威藥業公司 萬能精(1)、金波士 星加坡鴻威藥業公司 萬龍堂(1)、金波士 星加坡鴻威藥業公司 黃仲興(1)、金波士 老鼠仔標(1)、金波士 蜈蚣蠍子蛇王標(1)、金波士 鷹嘜(1)、金滿堂(1)
- **百健堂製藥(香港)有限公司**（46 個品牌）：大鵬振發堂(4)、香港華昌堂(4)、香港萬福堂(4)、古松園(3)、香港保濟堂(3)、香港合生堂(3)、榮昌行(2)、百強堂(2)、香港利百德老藥堂(2)、香港和昌堂(2)、香港百和堂(2)、香港萬芝園(2)、香港金蠍子金獎(2)、三環(1)、三葉牌(1)、上海牌(1)、佛聯(1)、健康園(1)、北山(1)、和漢坊(1)、孔雀(1)、寶塔(1)、康而潤(1)、日本北海道(1)、梧城(1)、梧州(1)、梧藥(1)、梧藥(WGDM)牌香港利永合藥堂(1)、滬  上海浦東牌(1)、百强堂(1)、粵東萬春堂(1)、羚羊(1)、金峯(1)、韓國濟州島(1)、香港利永合藥堂(1)、香港利百德藥堂(1)、香港名寳堂(1)、香港百健園老藥局(1)、香港萬合順藥堂(1)、香港萬園豐老藥堂(1)、香港萬園豐老藥局(1)、香港萬杏園老藥舖(1)、香港萬育園老藥舖(1)、香港金蠍子(1)、香港鍾藥堂(1)、麒麟商標香港萬合順藥堂(1)
- **健力(股份)貿易有限公司**（27 個品牌）：京牌(4)、海棠花(3)、百健園牌(3)、冰川(2)、北京華藥(2)、海棠花牌(2)、祖廟牌(2)、北京牌海棠花(1)、北京駿馬(1)、北山牌(1)、南北劉大夫(1)、南海(1)、名寶堂牌(1)、大鵬灣(1)、康亦潤牌(1)、康藥牌(1)、廣德堂(1)、廣藥牌(1)、甜嗓子(1)、白雪牌(1)、百健堂(1)、萬育園(1)、萬育園牌(1)、藥油坊(1)、金錢樹牌(1)、關師父(1)、香港百強堂牌(1)
- **香港忠信製藥廠**（32 個品牌）：萬茂堂(3)、五星(2)、王老爺(2)、五星 千里追風(1)、五星金裝千里追風(1)、余安堂(1)、古漢萬搥堂(1)、壹根堂(1)、山龍標(1)、常安堂林榮泉(1)、康和(1)、張子麟(1)、張氏(1)、惠心堂(1)、洪佛堂(1)、港藥集團(1)、特慕仙(1)、獅子(1)、白虎堂(1)、皇龍霸(1)、立痛靈(1)、筋骨力(1)、老虎王(1)、萬茂堂 金裝(1)、萬茂堂 降龍十八虎蛇(1)、詠春堂(1)、貓頭鷹嘜(1)、陳國良商標(1)、陳國良真像呃牙仔(1)、骨即靈(1)、黑鬼牌(1)、龍獅虎(1)
- **美利加藥廠有限公司**（10 個品牌）：健生堂(4)、御峰堂(4)、恆威龍永旺(4)、興寧(4)、雙龍嘜(4)、五羊牌(3)、保康(3)、天元堂(3)、康補健(3)、仁里堂(2)
- **良偉有限公司**（32 個品牌）：健朗寧(1)、健樂為先(1)、健骼康寶(1)、優骨康(1)、勞即貼(1)、去通王(1)、善貼靈(1)、善骨康(1)、善骨靈(1)、喜貼健水性(1)、士林樂妥靈(1)、康之田新竹(1)、康立妥(1)、康絡靈(1)、得各保(1)、愛可寧(1)、樂理妥(1)、活力健(1)、溫泉(1)、的確妥(1)、福剛(1)、筋絡寧(1)、維骼健(1)、萬壽牌(1)、萬樂通(1)、貼可消(1)、貼易健(1)、貼易康(1)、貼樂寧(1)、賜立健(1)、金絲萬應(1)、霸通清(1)
- **北京製藥廠 (聯益葯業有限公司經營)**（6 個品牌）：千壽堂(4)、寶如剛(4)、康力(4)、斑馬牌(4)、萬春堂(4)、龍囍(4)
- **康富藥業公司**（12 個品牌）：茅山蠍子商標(4)、五福(3)、三蛇商標(1)、三鱷為記(1)、仙花(1)、仙花商標(1)、刀標(1)、回力(1)、康富商標(1)、茅山．蠍子(1)、蜂花(1)、鐵打(1)
- **永安藥品貿易有限公司**（13 個品牌）：力士(1)、囍(1)、大字(1)、心(1)、心喜(1)、日(1)、正(1)、正道(1)、皇(1)、金(1)、金粒(1)、金門牌(1)、雙燈(1)
- **百草堂(香港)中草藥製造商有限公司**（6 個品牌）：余仁堂(4)、佛善堂(2)、百草廳(2)、金鹿(2)、真本(1)、誠濟堂(1)
- **南洋藥廠有限公司**（8 個品牌）：王牌商標(3)、獅球商標(2)、獅球為記註冊商標(2)、天慈堂商標(1)、王牌為記註冊商標(1)、王牌祥隆註冊商標(1)、白象商標(1)、觀音為記(1)
- **艾爾奇有限公司**（4 個品牌）：青活御典(3)、青活御壹(3)、青活漢方(3)、青活牌(3)
- **陳日興制葯廠**（12 個品牌）：中亞(1)、勞添青竹油(1)、毛雞蛇標(1)、百獸皇熊虎牌(1)、百獸龍標(1)、皇龍標(1)、萬易通(1)、萬獸千里牌(1)、萬獸王標(1)、萬能精皇．標(1)、蜂皇商標(1)、龍皇．虎牌(1)
- **滙信貿易公司**（9 個品牌）：安之寧(1)、康之寧(1)、戰功牌(1)、旋風牌(1)、正字牌(1)、爵士牌(1)、紅花牌(1)、荷花牌(1)、蓮花牌(1)
- **偉信(香港)貿易有限公司**（5 個品牌）：鼎峰牌(3)、泰华堂(2)、偉信牌(1)、威門(1)、金鴻(1)
- **新加坡李氏科研有限公司**（4 個品牌）：康寧祥(3)、正牌(2)、百利高正牌(1)、百利高皇牌(1)
- **德盛行實業有限公司**（4 個品牌）：玉林(3)、德盛行(2)、仙草牌(1)、龍江牌(1)
- **歐美藥業集團有限公司**（6 個品牌）：萬聖華佗(2)、怡合堂(1)、怡合．安宮(1)、歐美．金裝(1)、歐美．金裝安宮(1)、萬聖華佗 ‧ 金裝(1)
- **黃祥華流行堂藥廠**（3 個品牌）：帆船標(4)、榴槤標(1)、黃祥華 帆船標(1)
- **永安葯業公司**（2 個品牌）：鴛江 瑞福祥(4)、致雅(2)
- **順達行**（3 個品牌）：順達五行(2)、順達牌(2)、順達行(2)
- **日本和漢藥研究社有限公司**（6 個品牌）：三囍牌(1)、強力龍牌(1)、日本和漢藥(1)、獅頭商標(1)、紅雙囍(1)、華仁堂(1)
- **香港長春堂藥圃製藥廠**（6 個品牌）：北極熊牌(1)、安本(1)、峨嵋山(1)、心日堂(1)、萊花牌(1)、金喜牌(1)
- **萬山堂大健康有限公司**（2 個品牌）：康佳寶(4)、萬山堂 鑰匙牌(1)
- **自力製藥廠**（2 個品牌）：萬林堂(4)、大和(1)
- **中國宏興藥品有限公司**（4 個品牌）：中亞牌(2)、宏濟堂牌    海瓶牌(1)、敬修堂  海瓶牌(1)、海瓶牌(1)
- **九惠制葯國際股份有限公司**（1 個品牌）：九惠药业(4)
- **康溢醫藥有限公司**（1 個品牌）：梁財信五像牌(4)
- **香港濟修堂大藥廠有限公司**（2 個品牌）：濟修堂(3)、愛博士(1)
- **聯星藥品有限公司**（2 個品牌）：聯星(3)、達康(1)
- **源豐行**（2 個品牌）：賽霉安(2)、鼎爐(2)
- **星輝實業公司**（4 個品牌）：德國博士(1)、德國紅山(1)、德國萬獸皇(1)、德國農夫之寶(1)
- **仙芝藥廠**（1 個品牌）：仙芝藥廠出品(3)
- **兩儀軒藥廠有限公司**（1 個品牌）：兩儀軒 朱特珍(3)
- **香港康茂信藥業國際有限公司**（1 個品牌）：康茂信(3)
- **中生科大生物科技(香港)有限公司**（1 個品牌）：甯余堂(3)
- **貝盛(香港)藥業有限公司**（1 個品牌）：貝盛(3)
- **遠大製葯廠有限公司**（1 個品牌）：鳳寶牌(3)
- **獅子油公司**（2 個品牌）：便治文獅子油(2)、獅子油(1)
- **樂漢有限公司**（2 個品牌）：廣州(2)、馮了性(1)
- **養吾堂藥廠有限公司**（2 個品牌）：廣羊藥業   廣羊牌(2)、宏興(1)
- **青松藥圃有限公司**（2 個品牌）：德國武士牌(2)、黃樹榮(1)
- **潮發貿易公司**（2 個品牌）：沈天河(五蜈蚣標)(2)、拳賽標(1)
- **何知我製藥廠 (鼎發貿易有限公司經營)**（3 個品牌）：何知我(1)、德國永達商標(1)、鑫龍牌(1)
- **香港聯華藥業有限公司**（3 個品牌）：依馬打(1)、蛇標(1)、金龍商標(1)
- **星羣貿易公司**（3 個品牌）：前列康(1)、剑门牌(1)、双富牌(1)
- **元生堂有限公司**（1 個品牌）：元生堂(2)
- **香港南山藥廠有限公司**（1 個品牌）：南山牌(2)
- **啟泰藥業(集團)有限公司**（1 個品牌）：啟華(2)
- **祥泰參茸幼藥行有限公司**（1 個品牌）：寶光牌(2)
- **聯合製藥公司**（1 個品牌）：岳陽樓(2)
- **弘本藥業有限公司**（1 個品牌）：弘本(2)
- **恒豐泰參茸行有限公司**（1 個品牌）：恒豐泰(2)
- **立寧有限公司**（1 個品牌）：新一代(2)
- **新興制葯廠**（1 個品牌）：新興(2)
- **曼卿堂集團控股有限公司**（1 個品牌）：曼卿堂(2)
- **東方紅藥業有限公司**（1 個品牌）：東方紅(2)
- **靳永福藥廠有限公司**（1 個品牌）：椰樹牌(2)
- **榮陽堂製藥廠**（1 個品牌）：榮陽堂(2)
- **博義醫藥科技有限公司**（1 個品牌）：漢禧院(2)
- **香港濟歲堂中藥廠有限公司**（1 個品牌）：濟歲堂(2)
- **燮和堂五寶散藥廠有限公司**（1 個品牌）：燮和堂(2)
- **國際傳統醫藥養生研究院責任有限公司**（1 個品牌）：璇玑堂(2)
- **百昌堂**（1 個品牌）：百昌堂(2)
- **佛教華夏中醫學院有限公司**（1 個品牌）：華夏(2)
- **黃體超製藥廠**（1 個品牌）：黃體超(2)
- **華安藥行**（2 個品牌）：克鬼(1)、八寶百花油(1)
- **華潤堂有限公司**（2 個品牌）：北大維信(1)、禾穗牌(1)
- **國源國藥(香港)製藥集團有限公司**（2 個品牌）：國源國藥(1)、飛馬(1)
- **富灝製藥廠有限公司**（2 個品牌）：孖多寶(1)、鶴舞(1)
- **梁培基藥廠(澳門)有限公司**（2 個品牌）：將軍牌(1)、梁培基 健絡靈(1)
- **新和環球有限公司**（2 個品牌）：新和(1)、柯菲平(1)
- **香港國標檢驗檢測有限公司**（2 個品牌）：法必妥(1)、玖豐(1)
- **榮昌行(香港)有限公司**（2 個品牌）：超力寶(1)、金蠍子牌香港華昌堂(1)
- **永佳藥業有限公司**（2 個品牌）：邦妮(1)、麥氏醫生(1)
- **三耳氏葯廠**（1 個品牌）：三耳氏(1)
- **潮發貿易有限公司**（1 個品牌）：五塔標(1)
- **何明性堂製葯廠**（1 個品牌）：何明性堂(1)
- **九龍健林堂有限公司**（1 個品牌）：健林堂(1)
- **東信貿易公司**（1 個品牌）：同安堂(1)
- **香港同和堂藥業有限公司**（1 個品牌）：同序堂(1)
- **彤福(國際)有限公司**（1 個品牌）：向日葵(1)
- **雙霖有限公司**（1 個品牌）：大員堂(1)
- **吉祥舘─鄭荃龍醫局藥廠**（1 個品牌）：常安堂(1)
- **新台貿易有限公司**（1 個品牌）：康之田(1)
- **中遠威藥業(香港)有限公司**（1 個品牌）：康壹(1)
- **晉良藥材有限公司**（1 個品牌）：晉傑大藥堂(1)
- **香港福泰藥業有限公司**（1 個品牌）：有時力(1)
- **杏林資訊**（1 個品牌）：杏林資訊(1)
- **德勝行有限公司**（1 個品牌）：東阿 龍標(1)
- **源吉林有限公司**（1 個品牌）：源吉林 萬應(1)
- **維和(香港)私人有限公司**（1 個品牌）：狮诚(1)
- **金星藥行**（1 個品牌）：猛獅王(1)
- **益朗堂醫藥有限公司**（1 個品牌）：益朗堂(1)
- **浙江天皇藥業(香港)有限公司**（1 個品牌）：立鑽(1)
- **翔龍藥業(遠東)有限公司**（1 個品牌）：翔龍(1)
- **朝鮮萬景石岩藥制**（1 個品牌）：耀華氏(1)
- **東領實業股份有限公司**（1 個品牌）：育如   燒燙寧(1)
- **邦澤醫藥（香港）有限公司**（1 個品牌）：苗元堂(1)
- **茶藝樂園有限公司**（1 個品牌）：茶藝樂園(香港)(1)
- **滿貫環球有限公司**（1 個品牌）：药信(1)
- **惠輝貿易公司**（1 個品牌）：華賽士(1)
- **香港仁芬藥行**（1 個品牌）：許仁潘芳芬真像(1)
- **鄭傳勳跌打醫舘**（1 個品牌）：詠春跌打藥酒(1)
- **宜利製藥廠香港有限公司**（1 個品牌）：金曉堂(1)
- **興利貿易發展有限公司**（1 個品牌）：青草商標(1)
- **齊天壽藥廠有限公司**（1 個品牌）：鳴鶴樓商標(1)
- **香港威靈仙製藥廠有限公司**（1 個品牌）：鷄公蛇(1)


## 需要人工審查品牌

共 1484 個。其中產品數 ≥ 5 的 120 個，長尾 1364 個。

### 產品數 ≥ 5

| 品牌 | 產品數 | 主要持有人 | 網址 | 備註 |
|------|--------|------------|------|------|
| 同仁堂 | 144 | 北京同仁堂香港藥業管理有限公司(58)；泉昌有限公司(51)；北京同仁堂國藥有限公司(32) | https://eshop.tongrentangcm.com/index/mshop/detail.html?id=02 | Five registration holders. Official pages belong to different Tong Ren Tang e... |
| 百草堂 | 43 | 百草堂(香港)中草藥製造商有限公司(41)；新台貿易有限公司(1)；順升實業有限公司(1) | https://winsorhealth.com/ | Company name, address, and HKC numbers do not clearly match the main registra... |
| 同仁堂 泉昌 | 38 | 泉昌有限公司(38) | https://www.chuanchiong.com.hk/ | Official distributor/holder site identified, but product pages could not be o... |
| 御藥方 | 38 | 培力(香港)健康產品有限公司(20)；香港生物科技研究院有限公司(18) | https://www.purapharm.com/zh-hant/ | Holder relationship to 培力 is plausible, but brand pages for 御藥方 were not found. |
| 盈養草 | 36 | 維特健靈大藥廠(36) | https://www.vitagreen.com/collections/best-seller/products/water-reduction | Manufacturer site exists; product-to-brand matching needs human review. |
| 岷山 | 33 | 佛慈葯廠有限公司(32)；良偉有限公司(1) | http://fczy.com/col_zcy/202010/A8DC6CD0F5C39A5EBC47B14BDB2EE36B.htm | HK holder is 佛慈葯廠有限公司; opened pages are mainland manufacturer or blocked dist... |
| 榮昌堂 | 31 | 順升實業有限公司(18)；百健堂製藥(香港)有限公司(9)；榮昌行(香港)有限公司(3) | https://www.yeeontong.com.hk/ | Multiple holders; no opened official page listing 榮昌堂 products such as 鎮痛膏. |
| 太和堂 | 28 | 太和堂製藥(香港)有限公司(27)；北京製藥廠 (聯益葯業有限公司經營)(1) | https://www.hinsang.com.hk/ | Holder-brand relationship is documented at group level; 太和堂 product pages wer... |
| 百寶園 | 27 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(27) | https://www.hungwin.hk/about-us | Holder site exists; 百寶園 product matching is uncertain. |
| 天江 | 24 | 中國中藥有限公司(24) | https://www.tianjiangpharma.com/p-Herbal-Extract-Granules/6.html | Manufacturer site found, but HK registered product matching is uncertain. |
| 永勝堂 | 24 | 北京製藥廠 (聯益葯業有限公司經營)(23)；香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(1) | https://lypmedicine.com/ | Registration holder matches 聯益, but 永勝堂 products are not listed on the opened... |
| 延生 | 21 | 太和堂製藥(香港)有限公司(21) | https://www.hinsang.com.hk/ | No dedicated 延生 brand site or product page found. |
| 仙然康寶 | 20 | 仙然康寶發展有限公司(20) | https://www.naturalhk.com/product/%e5%bc%b7%e5%8a%9b%e7%82%8e%e5%bf%85%e6%b7%b8%e8%86%a0%e5%9b%8a/ | Official site exists, but sample product matching is uncertain. Homepage also... |
| 同濟堂 | 19 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(18)；鴻運貿易(國際)有限公司(1) | https://hungwin.hk/manufacturer/all | 持有人官網有產品目錄，但同濟堂品牌未列出。 |
| 普濟堂 | 19 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(17)；鴻運貿易(國際)有限公司(1)；康溢醫藥有限公司(1) | https://hungwin.hk/manufacturer/all | 兩個主要持有人官網均可打開，但普濟堂產品未列出。 |
| 百善堂 | 19 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(8)；美利加藥廠有限公司(7)；北京製藥廠 (聯益葯業有限公司經營)(3) | https://www.wahtat-hk.com/products/百善堂-純正白樹油 | 四個持有人。華達僅持有 1 條，但其網店有百善堂產品；主體樣本屬美利加，美利加官網商店未列百善堂。品牌與持有人對應需人工核對。 |
| 保芝堂 | 18 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(17)；鴻運貿易(國際)有限公司(1) | https://hungwin.hk/about-us | 持有人官網可打開，但保芝堂未列出。寶生堂與保芝堂名稱相近，不能直接當作同一品牌。 |
| 益寶園 | 18 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(17)；鴻運貿易(國際)有限公司(1) | https://hungwin.hk/about-us | 持有人官網可打開，但益寶園未列出。百寶園與益寶園名稱相近，不能直接當作同一品牌。 |
| 永昌堂 | 17 | 康溢醫藥有限公司(9)；北京製藥廠 (聯益葯業有限公司經營)(8) | https://canhealth-pharm.com/products.html | 兩個持有人官網均可打開，但永昌堂產品未在任一官方目錄列出。 |
| 清宮御藥房 | 17 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(16)；鴻運貿易(國際)有限公司(1) | https://hungwin.hk/manufacturer/all | 持有人官網有產品目錄，但清宮御藥房品牌未列出。 |
| 聯益 | 17 | 北京製藥廠 (聯益葯業有限公司經營)(16)；聯益葯業有限公司(1) | https://lypmedicine.com/shop/ | 持有人官網有產品目錄，但註冊商標聯益未作為商店品牌列出，樣本未能對上。 |
| 本草堂 | 16 | 北京製藥廠 (聯益葯業有限公司經營)(14)；順升實業有限公司(1)；華星製藥有限公司(1) | https://lypmedicine.com/shop/ | 主體持有人官網可打開，但本草堂未列出，且另有順升、華星少數持有記錄。 |
| 德豐堂 | 14 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(14) | https://hungwin.hk/ | 持有人官網可打開，但德豐堂品牌未列出。 |
| 星加坡華昌堂 | 14 | 順升實業有限公司(14) | https://www.yeeontong.com.hk/ | 持有人官網可打開，但該商標未上架，產品對應需人工審查。 |
| 正德堂 | 14 | 東方國際保健品有限公司(9)；北京製藥廠 (聯益葯業有限公司經營)(5) | https://www.oihpcl.com/chingtaktong | 持有人網站有正德堂介紹頁，但沒有可對上樣本的產品目錄。兩個持有人。 |
| 神之傳 | 14 | 太和堂製藥(香港)有限公司(14) | https://www.hinsang.com.hk/categories/yabune | 集團官方網店有神之傳目錄，但上架商品與本批註冊中成藥樣本未能對上。獨立品牌站本次無法打開。 |
| 華昌堂 | 14 | 順升實業有限公司(11)；榮昌行(香港)有限公司(2)；百健堂製藥(香港)有限公司(1) | https://www.yeeontong.com.hk/ | 主體持有人官網可打開，但華昌堂未列出。華觀堂與華昌堂名稱相近，需人工核對。三個持有人。 |
| 龍子牌 | 14 | 太和堂製藥(香港)有限公司(14) | https://www.hinsang.com.hk/ | 持有人屬衍生集團，集團網店可打開，但龍子牌未列出。 |
| 古寶 | 13 | 永明公司 (永盛國際企業有限公司經營)(7)；華星製藥有限公司(6) | http://waifat.com.hk/products.php-3.html | 古寶同時見於威發/華星與永明註冊，品牌與持有人關係需人工核對。 |
| 固本堂 | 13 | 北京製藥廠 (聯益葯業有限公司經營)(11)；香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(2) | https://lypmedicine.com/shop/ | 持有人官網可打開，但未見固本堂產品，且有兩個持有人。 |
| 德國 | 13 | 香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)(10)；永明公司 (永盛國際企業有限公司經營)(2)；香港回春堂中藥廠 (美國草藥研究有限公司經營)(1) | https://www.hkcct.com.hk/products/biostoneil | 商標「德國」對應多個持有人。官網產品名相近，但成分與註冊資料不一致，未能確認是否同一產品。 |
| 德康寶 | 13 | 鴻運貿易(國際)有限公司(11)；香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(2) | https://hungwin.hk/manufacturer/all | 持有人官網存在，但德康寶品牌與樣本產品未能在官網對上。 |
| 寶柏基 | 12 | 鴻運貿易(國際)有限公司(12) | https://hungwin.hk/%E5%BE%B7%E5%9C%8B%E8%8D%89%E8%97%A5 | 持有人官網有相近德國/康活產品，但寶柏基品牌未能在官網確認。 |
| 德健堂 | 12 | 永明公司 (永盛國際企業有限公司經營)(12) | https://www.wmm.com.hk/products | 持有人官網可打開，但德健堂品牌產品未列出。 |
| 星加坡鯤鵬堂金裝萬應 | 12 | 星加坡南洋製藥廠有限公司(12) | https://www.sgnanyangmed.com/product/802.html | 製造商官網有鯤鵬堂產品，但與本批樣本藥油未能直接對上。 |
| 集古方 | 12 | 美利加藥廠有限公司(8)；北京製藥廠 (聯益葯業有限公司經營)(4) | http://shop.merika.com.hk/ | 持有人之一有官網，但集古方產品未上架，且另有聯益持有記錄。 |
| 保豐堂 | 11 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(11) | https://hungwin.hk/chichuntang | 持有人官網可打開，但保豐堂品牌未列出。 |
| 卓興隆 | 11 | 永明公司 (永盛國際企業有限公司經營)(11) | https://www.wmm.com.hk/products | 持有人官網可打開，但卓興隆品牌產品未列出。 |
| 永康堂 | 11 | 北京製藥廠 (聯益葯業有限公司經營)(9)；聯益葯業有限公司(1)；歐化藥業(香港)有限公司(1) | https://lypmedicine.com/shop/ | 持有人官網可打開，但永康堂產品未列出，且有多個持有人。 |
| 萊特維健 | 11 | 萊特維健藥廠有限公司(11) | https://www.wrightlifeshop.com/ | 品牌官網/網店存在，但本批註冊中成藥未能在官網對上。 |
| 銀翔 | 11 | 永明公司 (永盛國際企業有限公司經營)(11) | https://www.wmm.com.hk/products | 持有人官網可打開，但銀翔品牌產品未列出。 |
| 奧斯佳 | 10 | 奧斯佳(國際)藥業有限公司(9)；華星製藥有限公司(1) | https://oscar-medical.com/ | 只核對到首頁產品展示，註冊中成藥樣本未能對上。另有 1 條華星持有。 |
| 山草堂 | 10 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(9)；鴻運貿易(國際)有限公司(1) | https://hungwin.hk/manufacturer/all | 持有人官網可打開，但山草堂品牌未列出。 |
| 星加坡健和堂雙子龍 | 10 | 順升實業有限公司(10) | https://www.yeeontong.com.hk/ | 持有人官方網店可打開，但該品牌產品未列出。屈臣氏頁面不作官方來源。 |
| 百家適 | 10 | 華星製藥有限公司(10) | https://zh.wahsing.hk/product | 持有人官網可打開，但百家適產品未列出。 |
| 盛兴隆 | 10 | 京都養生堂製藥廠有限公司(10) | http://www.hkjdyst.com/Content/366100.html | 製造商官網有產品目錄，但盛兴隆樣本膠囊未能對上。 |
| 鳳凰牌 | 10 | 北京製藥廠 (聯益葯業有限公司經營)(6)；美利加藥廠有限公司(4) | http://shop.merika.com.hk/ | 兩個持有人官網均未列出鳳凰牌產品。 |
| 同正堂 | 9 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(9) | https://www.hungwin.hk/chichuntang | 持有人官網有產品頁，但同正堂品牌產品未列出。 |
| 寶樹堂 | 9 | 華聲醫藥(香港)有限公司(9) | https://hk.baofuling.com/products/qianjin-zhidai-wan | 產品名可對上樣本千金止帶丸，但北京寶樹堂與香港持有人華聲的關係不清楚。 |
| 寶淳 | 9 | 永明公司 (永盛國際企業有限公司經營)(9) | https://www.wmm.com.hk/products | 持有人官網有產品頁，但未列出寶淳品牌產品。 |
| 謝太公 | 9 | 歐化藥業(香港)有限公司(5)；康溢醫藥有限公司(2)；東方國際保健品有限公司(2) | https://tsetaikung.com/product/%e8%ac%9d%e5%a4%aa%e5%85%ac%e9%87%91%e8%a3%9d%e9%9b%99%e6%96%99%e6%ad%a3%e7%b4%85%e8%8a%b1%e6%b2%b9/ | 品牌產品頁可打開，但網站經營者與註冊持有人關係不清楚。 |
| 車水牛金裝萬應 | 9 | 順升實業有限公司(9) | https://www.yeeontong.com.hk/ | 持有人官網存在，但車水牛金裝萬應產品未能對上。 |
| 京藥 | 8 | 東方國際保健品有限公司(4)；北京製藥廠 (聯益葯業有限公司經營)(3)；健力(股份)貿易有限公司(1) | https://lypmedicine.com/product-category/%e4%ba%ac%e6%aa%80%e7%89%8c/ | 京藥與京檀牌是否同一品牌未能確認。 |
| 護佑 | 8 | 揚子江(香港)有限公司(7)；盟邦藥業有限公司(1) | https://www.yangzijiang.com/Innovate/Product/Chinese_Medicine/p2.html | 內地集團產品頁有胃蘇顆粒，與香港商標護佑的對應需人工確認。 |
| 金雀牌 | 8 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(8) | https://hungwin.hk/manufacturer/all | 持有人官網有產品頁，金雀牌與金杯牌是否同一系列未能確認。 |
| 馮滿記 | 8 | 馮滿記藥業有限公司(6)；健臨製藥廠有限公司(1)；萬山堂大健康有限公司(1) | https://fungmoonkee.com/ | 只打開首頁，未見產品頁。 |
| 麒麟 | 8 | 健力(股份)貿易有限公司(4)；美利加藥廠有限公司(3)；順升實業有限公司(1) | https://www.merika.com.hk/ | 持有人網站存在，麒麟產品未能對上。 |
| 乖寶貝 | 7 | 太和堂製藥(香港)有限公司(7) | https://www.hinsang.com.hk/products/hin-sang-chut-lee-san | 集團網店可打開，但產品標衍生而非乖寶貝，且同持有人有多條同名定驚七厘散／開奶茶註冊，需人工審查。 |
| 健和堂 | 7 | 順升實業有限公司(7) | https://www.yeeontong.com.hk/ | 持有人網店可打開，但公開目錄是怡安堂等品牌，健和堂樣本未能對上。 |
| 全鹿牌 | 7 | 北京製藥廠 (聯益葯業有限公司經營)(6)；聯益葯業有限公司(1) | https://lypmedicine.com/shop/ | 持有人官網有目錄，但全鹿牌產品未列出。 |
| 名寶堂 | 7 | 健力(股份)貿易有限公司(4)；美利加藥廠有限公司(2)；百健堂製藥(香港)有限公司(1) | http://shop.merika.com.hk/ | 三個持有人。僅美利加有可打開網店，但名寶堂樣本未列出，品牌與持有人邊界需人工核對。 |
| 善和堂 | 7 | 北京製藥廠 (聯益葯業有限公司經營)(5)；東方國際保健品有限公司(2) | https://www.oihpcl.com/about | 兩個持有人。東方國際僅有品牌名稱介紹，沒有可對上樣本的產品頁。 |
| 天壇 | 7 | 東方國際保健品有限公司(4)；北京製藥廠 (聯益葯業有限公司經營)(3) | https://www.oihpcl.com/ | 兩個持有人。持有人網站可打開，但未見天壇產品頁，無法對上樣本。 |
| 天寶堂 | 7 | 北京製藥廠 (聯益葯業有限公司經營)(7) | https://lypmedicine.com/shop/ | 持有人官網存在，但只列出其他商標。 |
| 太極牌 | 7 | 香港回春堂中藥廠 (美國草藥研究有限公司經營)(4)；華潤堂有限公司(2)；滿貫環球有限公司(1) | https://www.hkhuichuntang.com/ | 三個持有人。回春堂網店可打開但未列太極牌樣本。勿把其他回春堂或內地太極集團網站直接當作本商標來源。 |
| 安世堂 | 7 | 美利加藥廠有限公司(7) | http://shop.merika.com.hk/ | 持有人官網與網店可打開，但本批安世堂樣本產品未在網店列出。 |
| 悅和堂金裝萬應 | 7 | 順升實業有限公司(7) | https://www.yeeontong.com.hk/ | 同一持有人網店可打開，但本商標未出現在已打開頁面。 |
| 惠華 | 7 | 惠華藥業(7) | https://feifah.com/zh/collections/electric-balm-series | 品牌官網可打開且有產品目錄，但屬新加坡營運；香港註冊樣本萬應止痛膏 HKC-00528 為 19克，與官網包裝不一致，未能直接對上香港紀錄。 |
| 星嘉坡標 | 7 | 歐化藥業(香港)有限公司(7) | https://www.eaglemedicatedoil.com.hk/ | 持有人公開網站是飛鷹品牌站，不是星嘉坡標目錄。樣本正紅花油 HKC-02078、活絡油 HKC-01536 未能在已打開頁面對上。 |
| 智叻寶貝 | 7 | 永明公司 (永盛國際企業有限公司經營)(7) | https://wmm.com.hk/products?id=109 | 可能是同一持有人、不同商標的產品，需人工對照註冊紀錄，不能直接當智叻寶貝已核實。 |
| 梁培基 | 7 | 梁培基藥廠(澳門)有限公司(6)；健臨製藥廠有限公司(1) | http://www.kinlam.com/showroom/model/T013701/templateProductTypeList.do?editCurrentLanguage=1135496870984&module=SpecialProduct&webId=1135496870952 | 主要持有人澳門梁培基無官網。次要持有人健臨有梁培基產品頁，但與本批樣本不一致，且兩個持有人關係需人工審查。 |
| 正官庄 | 7 | 正官庄六年根商業(上海)有限公司(7) | https://www.jungkwanjanghk.com/categories/krg-powder | 香港官方網店可打開且有高麗蔘粉等產品頁，但註冊持有人是上海公司，網店經營者是另一間高麗參公司；樣本錠劑／精丸未能按品名對上。 |
| 毒蛇皇 | 7 | 永明公司 (永盛國際企業有限公司經營)(6)；奧斯佳(國際)藥業有限公司(1) | https://oscar-medical.com/products/%E6%AF%92%E8%9B%87%E7%9A%87-%E5%9E%83%E5%9C%BE%E8%8D%89%E6%B2%B9 | 7條中6條持有人為永明，僅1條為奧斯佳。奧斯佳有毒蛇皇產品頁，但與主要持有人永明目錄對不上，品牌與持有人關係需人工審查。 |
| 貝兒 | 7 | 永明公司 (永盛國際企業有限公司經營)(7) | https://www.wmm.com.hk/products/info.html?id=216 | 持有人官網可用於永明品牌；貝兒對應需人工審查。 |
| 金牛 | 7 | 美利加藥廠有限公司(7) | http://shop.merika.com.hk/ | 與安世堂同一持有人。官方網店可打開，但金牛樣本產品未列出。 |
| 陞隆 | 7 | 永明公司 (永盛國際企業有限公司經營)(7) | https://wmm.com.hk/products?id=109 | 持有人官網有產品目錄，但本批樣本是陞隆商標下的悅和堂品名，官網未標該商標。 |
| 保康堂 | 6 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(5)；鴻運貿易(國際)有限公司(1) | https://www.hungwin.hk/ | 持有人網店可打開其他商標，保康堂樣本未能對上。 |
| 保秀麗 | 6 | WOMELIS COMPANY (德麗寶藥業有限公司經營)(5)；德麗寶藥業有限公司(1) | https://www.bioslim.com.hk/trad/products | 品牌網店可打開且產品能對上樣本，但網站經營者是新明藥行，註冊持有人是 WOMELIS／德麗寶，授權與持有人關係需人工審查。 |
| 怡健堂 | 6 | 順升實業有限公司(6) | https://www.yeeontong.com.hk/06927-300 | 同一持有人、不同商標。不能把怡安堂川貝枇杷膏頁自動對到怡健堂樣本。 |
| 昊仁堂三龍標金裝萬應 | 6 | 順升實業有限公司(6) | https://www.yeeontong.com.hk/yeeontong-product | Holder site found; this trademark is not on the published catalog. |
| 春生厚萬應 | 6 | 順升實業有限公司(6) | https://www.yeeontong.com.hk/yeeontong-product | Holder site found; this trademark is not on the published catalog. |
| 理補療 | 6 | 北京製藥廠 (聯益葯業有限公司經營)(5)；聯益葯業有限公司(1) | https://lypmedicine.com/shop/ | Same holder site as 金冠牌. Brand/product pages for 理補療 were not found on the of... |
| 生春堂 | 6 | 北京製藥廠 (聯益葯業有限公司經營)(3)；東方國際保健品有限公司(2)；香港忠信製藥廠(1) | https://www.oihpcl.com/about | Three holders. 東方國際 生春堂 appears to be 一條根 products, while batch samples are 燕... |
| 福信堂 | 6 | 北京製藥廠 (聯益葯業有限公司經營)(5)；聯益葯業有限公司(1) | https://lypmedicine.com/shop/ | 持有人官網有目錄，但福信堂商標未列出。 |
| 虎皇拳霸標金裝萬應 | 6 | 順升實業有限公司(6) | https://www.yeeontong.com.hk/yeeontong-product | Holder official sites exist, but this trademark is not listed. Matching to 活絡... |
| 金冠牌 | 6 | 北京製藥廠 (聯益葯業有限公司經營)(5)；聯益葯業有限公司(1) | https://lypmedicine.com/shop/ | Holder shop is public, but 金冠牌 is absent from the published catalog, so produ... |
| 飛虎堂金裝萬應 | 6 | 順升實業有限公司(6) | https://www.yeeontong.com.hk/yeeontong-product | Holder site found; this trademark is not on the published catalog. |
| 仁龍堂 | 5 | 歐化藥業(香港)有限公司(5) | https://www.eaglemedicatedoil.com.hk/ | Holder site found, but it covers 飛鷹 only. This trademark has no product pages... |
| 余三虎金裝萬應 | 5 | 順升實業有限公司(5) | https://www.yeeontong.com.hk/ | Holder site found; this trademark was not located on the shop. |
| 保安堂 | 5 | 北京製藥廠 (聯益葯業有限公司經營)(2)；香港回春堂中藥廠 (美國草藥研究有限公司經營)(2)；美利加藥廠有限公司(1) | http://shop.merika.com.hk/index.php?path=77&route=product%2Fcategory | Three holders. Merika shop has 保安堂 oils, but product type and holder boundary... |
| 南洋寶 | 5 | 歐化藥業(香港)有限公司(5) | https://www.eaglemedicatedoil.com.hk/ | Holder site found; this trademark is not on the official product pages. |
| 吉隆坡金標 | 5 | 歐化藥業(香港)有限公司(5) | https://www.eaglemedicatedoil.com.hk/ | Holder site found; this trademark is not on the official product pages. |
| 天壇牌 | 5 | 美利加藥廠有限公司(3)；香港安納聯合制葯有限公司(1)；北京製藥廠 (聯益葯業有限公司經營)(1) | https://www.zhpharm-sh.com/About/Brand/ | Three HK holders. No official page found for the 跌打/正骨水 天壇牌 records. Shanghai... |
| 天生堂虎威金裝萬應 | 5 | 順升實業有限公司(5) | https://www.yeeontong.com.hk/ | Holder site found; this trademark was not located on the shop. |
| 天皇牌仁里堂金裝萬應 | 5 | 順升實業有限公司(5) | https://www.yeeontong.com.hk/ | Holder site found; this trademark was not located on the shop. |
| 寶鼎牌 | 5 | 香港回春堂中藥廠 (美國草藥研究有限公司經營)(5) | https://www.hkhuichuntang.com/ | Holder shop exists, but this trademark was not found. |
| 廣羊藥業 | 5 | 香港長春堂藥圃製藥廠(2)；香港忠信製藥廠(2)；養吾堂藥廠有限公司(1) | https://www.hkchungshun.com/index.htm | Three holders. One holder has a site without product pages for this brand; th... |
| 德國天地坊 | 5 | 健臨製藥廠有限公司(5) | http://www.kinlam.com/showroom/model/T013701/templateProductDetails.do?ParentId=1135498358447&editCurrentLanguage=1135496870984&productId=1452506210137028828&webId=1135496870952 | Holder site has 德國天地坊 pages, but opened products do not clearly match the reg... |
| 文治堂 | 5 | 美利加藥廠有限公司(2)；香港回春堂中藥廠 (美國草藥研究有限公司經營)(2)；東方國際保健品有限公司(1) | https://www.hkhuichuntang.com/products | Three holders. Candidate manufacturer sites exist, but 文治堂 products were not ... |
| 明珠堂 | 5 | 美利加藥廠有限公司(5) | https://www.merika.com.hk/ | Manufacturer site found; this trademark is not on the published shop catalog. |
| 星獅金裝萬應 | 5 | 順升實業有限公司(5) | https://www.yeeontong.com.hk/ | Holder site found; this trademark and samples 複方莪朮油 / 複方正紅花油 / 驅風油 were not l... |
| 檳城牌 | 5 | 歐化藥業(香港)有限公司(5) | https://www.eaglemedicatedoil.com.hk/ | Holder site found; this trademark is not on the official product pages. |
| 永盛堂 | 5 | 北京製藥廠 (聯益葯業有限公司經營)(5) | https://lypmedicine.com/shop/ | Holder shop exists. Do not confuse 永盛堂 with 永生堂 on the holder shop. |
| 港品一家 | 5 | 香港永康製藥有限公司(5) | https://www.winghonghk.com/ | Holder site found and catalog opened, but listed 港品一家 items do not match the ... |
| 濟世堂 | 5 | 香港回春堂中藥廠 (美國草藥研究有限公司經營)(5) | https://www.hkhuichuntang.com/ | Holder shop exists, but this trademark was not found. |
| 牧麗兒 | 5 | 北京製藥廠 (聯益葯業有限公司經營)(5) | https://lypmedicine.com/shop/ | Holder site found; this brand is absent from the published catalog. |
| 玉林牌 | 5 | 仁泰葯業有限公司(5) | https://www.chinayulin.com/Home/Index/goodsWorld.html | Manufacturer site opened, but HK holder is distributor 仁泰葯業 and pack/registra... |
| 皇獅虎 | 5 | 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)(4)；鴻運貿易(國際)有限公司(1) | https://www.hungwin.hk/ | Holder shop is public, but 皇獅虎 samples such as 金庄正黑鬼油 HKC-11566 and 正宗萬應活絡油 H... |
| 神農 | 5 | 健臨製藥廠有限公司(5) | http://www.kinlam.com/showroom/model/T013701/templateProductTypeList.do?currentPage=7&editCurrentLanguage=1135496870984&keyWords=&module=NewProduct&webId=1135496870952 | Holder site lists other 神農 products, so matching to this batch's 神農 samples i... |
| 絡利寶新加坡金銀虎 | 5 | 順升實業有限公司(5) | https://www.yeeontong.com.hk/ | Holder official shop exists, but this trademark and samples 正紅花油 HKC-07515 / ... |
| 花鹿牌 | 5 | 北京製藥廠 (聯益葯業有限公司經營)(5) | https://lypmedicine.com/shop/ | Holder shop is public, but 花鹿牌 is absent from the published catalog. |
| 萬健堂 | 5 | 康溢醫藥有限公司(2)；香港回春堂中藥廠 (美國草藥研究有限公司經營)(2)；華星製藥有限公司(1) | https://canhealth-pharm.com/ | Three holders. Candidate sites exist, but 萬健堂 product pages were not found. H... |
| 金裝牛車水商標 | 5 | 歐化藥業(香港)有限公司(5) | https://www.eaglemedicatedoil.com.hk/ | Holder site found; this trademark is not on the official product pages. |
| 金龍船 | 5 | 皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營)(5) | https://king-crown.com/products/ | Holder official site found, but 金龍船 is not on the published catalog. |
| 銀虎標金龍猛虎十八追風蛇金裝萬應 | 5 | 順升實業有限公司(5) | https://www.yeeontong.com.hk/ | Holder site found; this trademark was not located on the shop. |
| 雙龍 | 5 | 美利加藥廠有限公司(2)；真龍藥業公司(1)；英吉利製葯廠有限公司(1) | https://shimalong.hk/portfolio/smlslqfy | Four holders and several 雙龍 products. Official pages found do not uniquely ma... |
| 雷神1號金裝萬應 | 5 | 順升實業有限公司(5) | https://www.yeeontong.com.hk/ | Holder site found; this trademark was not located on the shop. |
| 靈蛇牌 | 5 | 美利加藥廠有限公司(5) | https://www.merika.com.hk/ | Manufacturer site found, but this trademark is not on the published shop cata... |
| 馬來商標 | 5 | 歐化藥業(香港)有限公司(5) | https://www.eaglemedicatedoil.com.hk/ | Holder site found; this trademark is not on the official product pages. |
| 鳳凰藥業集團 | 5 | 鳳凰藥業集團香港有限公司(5) | https://www.fohow.com/zh-Hant/ | Group site found, but HK registered products were not matched. HK company 鳳凰藥... |

### 長尾品牌（產品數 < 5）

長尾品牌按主要持有人歸組。每個品牌名稱後面括號是產品數。

- **順升實業有限公司**（243 個品牌）：仁德堂金裝萬應(4)、仁槺堂金裝萬應(4)、尚品康正堂三蠍標金裝萬應(4)、御龍堂金裝萬應(4)、怡樂堂金裝萬應(4)、春生厚(4)、萬草堂金裝萬應(4)、誠興堂金裝萬應(4)、健和堂雙子龍(3)、富喜堂金裝萬應(3)、御龍堂金裝(3)、怡安堂金裝萬應(3)、杜達療金裝萬應(3)、泰和堂金裝萬應(3)、位仁堂金裝(2)、位仁堂金裝萬應滴珠(2)、余三虎金裝(2)、健和堂雙子龍金裝萬應(2)、利興金裝萬應腰肩頸椎(2)、合和堂五虎標金裝萬應(2)、大豐堂金裝萬應(2)、天生堂虎威金裝(2)、天皇牌仁里堂金裝(2)、威龍標金裝萬應腰頸椎(2)、御龍堂(2)、御龍堂萬應(2)、悅和堂(2)、昊仁堂三龍標(2)、昊仁堂三龍標金裝(2)、星獅萬應(2)、星獅金裝(2)、春生厚金裝(2)、杜達療(2)、榮春堂金裝萬應(2)、泰和堂(2)、華觀堂金裝萬應(2)、誠興堂金裝(2)、謝太公金裝萬應(2)、金斧牌金裝萬應(2)、飛虎堂金裝(2)、龍本堂(2)、中信(1)、九龍堂四季平安(1)、九龍堂金裝萬應(1)、仁德堂萬應(1)、仁德堂金裝(1)、仁德堂金裝腰頸肩椎(1)、仁德堂金裝萬應腰肩頸(1)、仁槺堂(1)、仁槺堂滴珠金裝(1)、仁槺堂萬應(1)、仁槺堂萬應滴珠(1)、仁槺堂金裝(1)、仁槺堂金裝萬應腰頸椎(1)、仁福堂金裝(1)、仁福堂金裝萬應腰頸椎肩(1)、仁福堂金裝萬應腰頸椎萬里追風(1)、伊高頓清涼(1)、位仁堂腰頸椎健步虎潛(1)、余三虎(1)、余三虎三七丹參腰頸椎(1)、余三虎萬應(1)、佛塔牌泰國蜈蚣王(1)、健和(1)、健和堂金裝(1)、健和堂雙子龍四季平安(1)、健和堂雙子龍金裝萬應正宗(1)、健和堂雙子龍金裝萬應頸腰椎(1)、公爵金裝萬應(1)、公爵金裝萬應腰頸椎(1)、六鹿金裝萬應肩腰頸椎(1)、利興金裝萬應(1)、加康堂腰頸椎金裝(1)、南洋星加坡榮昌堂(1)、南洋星加坡華昌堂(1)、合和堂五虎標(1)、合和堂五虎標萬應(1)、合和堂五虎標金裝萬應腰頸椎(1)、合和堂五虎標金裝萬應追風(1)、周大夫醫館腰肩頸椎金裝(1)、周大夫醫館金裝萬應(1)、喜和堂(1)、喜和堂萬應(1)、夏諾墩清涼(1)、大豐堂金裝追風腰頸椎(1)、天生堂虎威(1)、天生堂虎威萬應(1)、天生堂虎威萬應追風(1)、天皇牌仁里堂萬應(1)、天皇牌仁里堂金裝萬應腰頸椎(1)、威健堂加賓關節肩頸腰椎金裝萬應(1)、威斯墩清涼(1)、威龍標金裝萬應(1)、富喜堂萬應(1)、富喜堂金裝萬應腰頸椎(1)、富喜堂金裝萬應萬里追風腰頸肩椎(1)、尚品康正堂三蠍標金裝(1)、尚品康正堂三蠍標金裝萬應滴珠(1)、尚品康正堂三蠍標金裝萬應腰頸椎(1)、尚品康正堂萬應(1)、尚品康正堂金裝萬應(1)、帝皇堂肩頸腰椎三七丹參(1)、帝皇虎肩腰頸椎金裝萬應(1)、帝龍堂金裝萬應腰頸椎(1)、康怡堂金裝(1)、廣泰堂萬里追風腰頸椎(1)、廣泰堂金裝萬應(1)、廣泰堂金裝萬應腰頸椎(1)、廸生博士清涼(1)、御龍堂正宗(1)、御龍堂金裝萬應腰頸椎(1)、御龍堂金裝萬應追風(1)、怡安堂南洋星加坡大力猴(1)、怡安堂四季平安(1)、怡安堂萬應(1)、怡樂堂四季平安(1)、怡樂堂萬應(1)、怡樂堂金裝(1)、恆豐堂金裝腰頸椎(1)、悅和堂腰頸椎(1)、悅和堂萬應(1)、悅和堂金裝(1)、悅和堂金裝萬應肩腰頸椎(1)、悦和堂金裝(1)、昊仁堂三龍標腰頸椎(1)、昊仁堂三龍標萬應(1)、昊仁堂三龍標金裝萬應腰頸椎(1)、昊仁堂金裝(1)、易骨(1)、星加坡榮昌堂(1)、星獅(1)、星獅金裝腰頸椎(1)、星獅金裝萬應腰頸椎(1)、春生厚正宗萬應(1)、春生厚追風萬應(1)、春生厚金裝萬應(1)、春生厚金裝萬應追風(1)、普敦清涼(1)、曼諾頓清涼(1)、本草堂金裝萬應(1)、杏林堂關節肩頸腰椎萬應金裝(1)、杜達療萬應(1)、杜達療金裝萬應腰頸椎(1)、杜達療飛虎標萬應(1)、森永唐(1)、森永堂(1)、森永堂腰頸椎(1)、森永堂萬里導航金裝萬應(1)、森永堂金裝(1)、榮昌堂四季平安(1)、榮昌堂萬應(1)、榮昌堂金裝萬應(1)、榮春堂萬應(1)、榮春堂金裝萬應腰頸椎丹參三七(1)、榮豐堂(1)、樂德堂萬應(1)、永德堂金裝(1)、永昌堂金裝萬應(1)、永昌堂金裝萬應腰肩頸椎(1)、泰和堂三七乳香腰頸椎(1)、泰和堂滴珠金裝(1)、泰和堂萬應(1)、泰和堂萬應滴珠(1)、泰和堂金裝萬應千里追風(1)、泰和堂金裝追風萬應(1)、泰溢堂腰頸肩椎三七丹參(1)、泰溢堂萬應追風腰頸椎(1)、泰溢堂金裝萬應(1)、活力康金龍銀虎關節腰頸椎肩金裝(1)、番丹金裝萬應肩腰椎關節(1)、百草廳萬應(1)、皇極金裝萬應肩腰關節健步(1)、種善堂金裝(1)、種善堂金裝萬應腰頸椎(1)、自由神清涼(1)、華亞行金鳳凰萬應追風腰頸椎(1)、華亞行金鳳凰金裝腰頸椎(1)、華亞行金鳳凰金裝萬應(1)、華昌堂四季平安(1)、華昌堂金裝萬應(1)、華觀堂萬應(1)、萬草堂(1)、萬草堂腰頸椎(1)、萬草堂金裝滴珠(1)、萬草堂金裝萬應滴珠(1)、虎球標頸腰椎金裝萬應(1)、虎皇拳霸標腰頸椎金裝萬應(1)、虎蛇標金裝萬應關節肩頸腰椎(1)、虎霸金裝腰肩頸椎(1)、虎霸金裝萬應追風腰頸椎肩(1)、許氏清涼(1)、誠興堂(1)、誠興堂腰頸椎(1)、諾斯頓清涼(1)、諾華倫清涼(1)、謝太公金裝萬應腰頸椎(1)、費明博士清涼(1)、車水牛(1)、車水牛腰頸肩椎(1)、車水牛萬應追風腰頸椎肩(1)、車水牛金裝萬應關節健步(1)、運城堂萬應(1)、金三虎金裝萬應腰頸椎(1)、金城門(1)、金城門腰頸椎(1)、金城門萬應(1)、金城門金裝萬應腰頸椎(1)、金斧牌腰肩頸椎(1)、金斧牌腰頸椎(1)、金裝六鹿(1)、金裝過山風(1)、金錢豹金裝萬應(1)、金錢豹金裝萬應關節肩腰頸椎(1)、金隆號金裝萬應(1)、金鷹金裝(1)、銀虎標金裝(1)、銀虎標金裝萬應(1)、銀虎標金龍猛虎十八追風蛇肩頸腰椎三七丹參(1)、銀虎標金龍猛虎十八追風蛇金裝(1)、陳氏宏興金裝萬應腰頸椎(1)、雅典娜清涼(1)、雷神1號(1)、雷神1號腰頸椎(1)、雷神1號萬應(1)、雷神1號金裝(1)、雷神1號金裝萬應腰頸椎(1)、韋諾頓清涼(1)、頤和堂(1)、頤和堂金裝萬應(1)、頤和堂金裝萬應腰頸椎三七乳香(1)、飛虎堂(1)、飛虎堂萬應(1)、飛虎堂金裝萬應肩腰頸椎健步(1)、飛虎堂金裝萬應追風(1)、飛馬標腰肩頸椎(1)、飛馬標腰頸椎萬應(1)、飛馬標萬應(1)、養濟堂腰肩頸金裝萬應(1)、養濟堂萬應(1)、鴻星堂雷師傅腰頸椎金裝萬應(1)、黃太公萬應(1)、黃師尊金裝追風(1)、黃祥益老人萬應(1)
- **華星製藥有限公司**（272 個品牌）：帝康堂(4)、益義堂(4)、金御(4)、忠正堂(3)、東順堂(3)、來安堂(2)、天生堂(2)、孟金虎仔(2)、愛活(2)、新生皇(2)、滿御(2)、百樂(2)、萬昌堂(2)、萬藥皇(2)、迪生博士(2)、金獅皇(2)、金裝百樂(2)、雷老虎(2)、香港健安堂(2)、一安靈(1)、京百堂(1)、仁槺(1)、仁糠堂(1)、仁糠堂保嬰(1)、余沁堂古拉(1)、來安堂千里追風(1)、來安堂追風(1)、保安堂獅子(1)、保安堂破痛(1)、保安堂金裝(1)、保安堂黑鬼(1)、保康健(1)、保康健保嬰(1)、保康適(1)、保樂仕(1)、健匯堂(1)、健匯堂保嬰(1)、健富(1)、優保樂(1)、優健(1)、優悅(1)、利安士(1)、十八蛇(1)、博能(1)、古寶保嬰(1)、同福(1)、和悅堂(1)、唯康寶(1)、嘉嘉康(1)、嘉嘉康保嬰(1)、多寶素(1)、天仁行(1)、天福堂千里追風(1)、太極宗師(1)、太醫工房(1)、太醫工房千里追風(1)、奔雷豹(1)、威爾(1)、安康堂(1)、安康堂保嬰(1)、安樂堂仙氣(1)、宏輝(1)、宏輝保嬰(1)、宗正(1)、富高先(1)、寶兒康(1)、寶兒康保嬰(1)、寶利華(1)、寶康(1)、寶怡(1)、寶風堂千里追風(1)、尚譽(1)、尚譽堂(1)、尚譽堂猛虎十八蛇(1)、尚譽堂萬應追風(1)、尚譽堂龍虎豹萬應(1)、山稻根(1)、山稻根保安(1)、山稻根千里追風(1)、山稻根平安(1)、山虎(1)、崇金(1)、崇金蛇王標千里追風(1)、康諾士(1)、康達(1)、得健(1)、御安坊(1)、御將軍(1)、御將軍千里追風(1)、御將軍破痛(1)、御康健(1)、御康健保嬰(1)、御源堂(1)、德偉堂(1)、德偉堂保嬰(1)、德慶堂猛虎(1)、必樂仕(1)、必理寶(1)、忠正堂白虎(1)、忠正堂虎豹(1)、忠正堂金虎千里追風(1)、悅健堂千里追風(1)、悅和堂千里追風(1)、悅和堂風骨靈(1)、愛兒(1)、愛兒保嬰(1)、慈濟堂天然牛黃(1)、新獅龍(1)、新皇朝千里追風(1)、施樂仕(1)、施特朗(1)、日御坊(1)、普世堂(1)、普森(1)、普森千里追風(1)、普濟堂伏虎十八羅漢標(1)、東順堂保嬰(1)、東順堂千里追風(1)、東鷹金裝千里追風(1)、森永堂導航(1)、森永堂循環無極(1)、樂力(1)、正花(1)、正虎標(1)、民康堂(1)、民康堂保嬰(1)、永仁堂(1)、永仁堂保嬰(1)、永靈坊(1)、永靈坊保嬰(1)、永順堂(1)、法蘭士(1)、法蘭士保嬰(1)、泰和堂天然牛黃(1)、泰安堂(1)、泰安堂千里追風(1)、泰安堂降龍伏虎(1)、泰萊金裝活力(1)、泰萊金裝皇爺(1)、泰象皇(1)、海凌坊(1)、清仁堂(1)、潘大夫(1)、潘氏諾得治(1)、特快安(1)、特快安千里追風(1)、猛虎山(1)、理安順(1)、瑞麟堂(1)、瑞麟堂保嬰(1)、白虎山循環追風(1)、白虎標(1)、百健皇(1)、百家適上下山虎(1)、百家適千里追風(1)、百家適深山猛虎(1)、百家適蛇皇山(1)、百家適金裝(1)、百家適龍虎豹(1)、百寶(1)、百寶堂千里追風(1)、百得(1)、百樂尚品(1)、百樂尚品保嬰(1)、百樂青(1)、百穴通(1)、百絡靈(1)、百羅漢(1)、百草廳千里追風(1)、百適靈(1)、百靈(1)、皇源(1)、確適靈(1)、神龍(1)、神龍堂(1)、祥好(1)、秉丹堂精製(1)、立瞬(1)、絡補追風(1)、綠林堂(1)、綠葉(1)、維多(1)、維立信(1)、維達康(1)、羅漢堂(1)、老牌(1)、老虎標(1)、自然青(1)、舒寶生(1)、舒寶生千里追風(1)、舒寶生破痛(1)、萊康斯(1)、萬昌堂保嬰(1)、萬昌堂千里追風(1)、萬曜堂千里追風(1)、萬曜堂正裝(1)、萬曜堂金裝(1)、萬草堂千里追風(1)、萬藥皇中藥(1)、萬藥皇保嬰(1)、萬藥皇萬應(1)、萬藥皇萬里追風(1)、萬藥皇蛇王(1)、萬通千里追風(1)、萬通破痛(1)、葉師傅(1)、葉師傅千里追風(1)、虎標頭千里追風(1)、虎豹(1)、虎豹千里追風(1)、裕保健(1)、諾仕(1)、諾利(1)、諾利素(1)、豐盛(1)、豐盛保嬰(1)、超康(1)、運通猛虎十八蛇(1)、適寧(1)、適立(1)、適靈(1)、鄭師傅千里追風(1)、醫之源(1)、醫之源保嬰(1)、醫藥源千里追風(1)、金佛宗八寶(1)、金佛宗千里追風(1)、金喜堂(1)、金尊金裝(1)、金尊金裝千里追風(1)、金御保嬰(1)、金慶坊(1)、金正佛(1)、金水門(1)、金牌虎標萬應追風(1)、金獅王(1)、金獅皇追風(1)、金獅頭(1)、金虎堂猛虎(1)、金虎標(1)、金譽堂(1)、金道夫千里追風(1)、金陀千里追風(1)、金鷹標(1)、金龍標金裝神龍萬應(1)、金龍標金裝神龍萬應千里追風(1)、鉄人千里追風(1)、鐵老虎(1)、長春堂金裝(1)、關德興(1)、陳師傅(1)、雅維華(1)、雙燕堂(1)、雙獅標(1)、青然靈(1)、青龍堂百步(1)、青龍堂百步追風(1)、青龍標(1)、韻利素(1)、順康堂天然牛黃(1)、飛安(1)、飛將軍(1)、養年堂(1)、養生源(1)、高力(1)、黃大人(1)、黑武士(1)、點骼通(1)、龍吐珠千里追風(1)、龍師傅(1)、龍璽坊(1)、龍璽坊保嬰(1)
- **歐化藥業(香港)有限公司**（150 個品牌）：南洋保芝堂藥局金猛虎十八蛇商標(4)、南洋金標(4)、茂春園(4)、金牌(4)、馬來山打根(4)、丹杜蓮(3)、京都百草堂(3)、和昇堂(3)、安和製藥(3)、康熙堂(3)、星加坡健康選(3)、澤仁堂(3)、白蘿仙(3)、紅中牌(3)、鄭富星架坡牌(3)、陳氏宏興星嘉坡商標(3)、麒麟堂(3)、黄師父(3)、丹龍(2)、二合堂(2)、仁安堂(2)、元福堂(2)、勁力(2)、十靈油(2)、好好多(2)、德仁堂(2)、拳皇(2)、方氏(2)、耆英(2)、金裝美洲黑豹(2)、金裝老虎(2)、陳氏宏興(2)、馬來嘜(2)、馬鬃蛇標(2)、鴻運堂(2)、龍門(2)、一條筋(1)、乾隆堂(1)、乾隆宫(1)、二合堂星嘉坡(1)、仲景堂(1)、保平安(1)、健骨寧(1)、八王爺(1)、劉大夫(1)、勁標(1)、勁霸(1)、南洋(1)、南洋保芝堂藥局金猛虎十八蛇商標皇道老醫師(1)、南洋星嘉坡牌金獅嘜(1)、南洋星嘉坡牌金象嘜(1)、印尼三里牌(1)、印尼商標超級萬應(1)、印尼孟錫都(1)、印尼王子油(1)、印尼飛蝶牌(1)、吉隆坡嘜(1)、吉隆坡牌(1)、和樂堂(1)、嘉金(1)、四寶堂(1)、坐骨靈(1)、堅利文大西洋(1)、大生戴氏(1)、大西洋菲立奇(1)、孖公仔商標(1)、安樂堂蜈蚣蛇標(1)、安溢(1)、安萬朗(1)、宏興華陀(1)、將軍(1)、少林真傳(1)、康浩堂秦醫師(1)、扁鵲堂(1)、拔刺通(1)、敦煌(1)、敦煌柳家莊星嘉坡商標(1)、星加坡金庄(1)、星嘉坡標超級金牌(1)、星架坡牛車水(1)、星馬商標(1)、普吉隆號(1)、曼撒斯特(1)、曼普頓(1)、杏林堂藥業(1)、東義堂(1)、東聯堂(1)、松柏堂(1)、桂冠堂(1)、榮春堂(1)、榮興發(1)、樂文敦(1)、正德堂羅大夫(1)、沙勞月(1)、活絡神(1)、活膝靈(1)、濟群(1)、理加度大西洋(1)、痛即停(1)、痛楚消(1)、百敵(1)、皇者商標(1)、福興堂(1)、秉丹堂(1)、羅啟英(1)、美高敦(1)、聯益星嘉坡商標(1)、華盛堂(1)、萬樂美頓(1)、蛇標辣椒(1)、貝殼(1)、達德堂(1)、達摩(1)、鄭家園(1)、醫生特方(1)、金僑(1)、金庄寶源堂(1)、金庄芝寶堂(1)、金庒樂仁堂(1)、金庒馬來正嘜(1)、金牌星馬(1)、金老虎猛虎十八蛇(1)、金裝天下第一(1)、金裝宜保(1)、金裝星架坡牌(1)、金裝森林霸王(1)、金裝沙巴(1)、金裝萬獸之皇商標(1)、金裝馬來嘜(1)、金裝馬六甲商標(1)、金裝黃夫子(1)、金裝龍豐千里追風(1)、針刺寧(1)、鎮痛霸(1)、長江星嘉坡牌(1)、陳志華(1)、雷可斯頓(1)、霸龍(1)、香港老牌黄傑師傅(1)、馬來金裝(1)、馬來金錢商標(1)、鴨都拿(1)、黃太公(1)、黃太師(1)、黃太醫飛龍商標(1)、黃師公(1)、黃師父(1)、黃藥師(1)、黄大夫(1)、黄夫子(1)
- **景豐香港貿易有限公司**（84 個品牌）：雙金龍(4)、仁安堂雙金錢(3)、創世堂(3)、固本堂神農(3)、大豐堂(3)、太極正宗(3)、客家麒麟(3)、寶健先鋒(3)、帝皇虎金裝(3)、彭祖養生堂(3)、神草堂(3)、謝太公金裝(3)、鄭虎堂(3)、金標武松(3)、雙金錢肘膝康(3)、風火堂醒獅(3)、中華草本(2)、古漢坊(2)、塔牌(2)、安康堂同仁坊(2)、廣嶺文化精髓(2)、漢坊薈萃(2)、濟公堂(2)、益絡健(2)、金猴(2)、金鯉魚(2)、金鳳凰(2)、金麒麟(2)、雙魚標(2)、馬太祖(2)、骨怡康(2)、三斧嘜(1)、伏虎五蛇標(1)、保康寧(1)、古藥坊(1)、塔牌萬應(1)、大佛公(1)、大佛公筋骨(1)、大佛公萬應(1)、大豐堂萬應(1)、孝慈堂(1)、廣成子草堂(1)、張和記(1)、張強(1)、戰寶堂(1)、旭敬萬應(1)、星龍標(1)、李聖翔(1)、杏林先鋒(1)、武辛府(1)、水牛標(1)、洪拳(1)、漢典(1)、漢力萬應(1)、漢本方(1)、潛行虎(1)、獅頭嘜(1)、百年寶樹(1)、紅馬標(1)、腱骼牌(1)、薄荷冰感(1)、藏紅坊(1)、蛇鷹標(1)、行軍標(1)、謝太公千里追風(1)、金海馬(1)、金紫荊(1)、金蛇嘜(1)、金螳螂(1)、金馬牌(1)、銀龍標(1)、鐵牛(1)、關二哥(1)、雙魚標萬應(1)、順康堂(1)、顏玉瑩萬應(1)、風行堂(1)、飛鷹萬應(1)、香港貨(1)、馬太祖萬應(1)、骨怡康萬應(1)、鬍鬚佬(1)、黑橋牌(1)、龍龜標(1)
- **美利加藥廠有限公司**（101 個品牌）：八仙(2)、天龍(2)、彭貴榮(2)、永興堂(2)、特維健達(2)、益維(2)、華洪堂(2)、觀蓮(2)、金老虎(2)、雙鹿(2)、飛馬牌(2)、骨樂靈(2)、京寶堂(1)、保安堂千里追風活力(1)、倚天(1)、偉信千里追風(1)、八仙千里追風(1)、千里追風(1)、南豐堂千里追風(1)、博興堂(1)、友善堂千里追風(1)、周師傅(1)、喜康堂千里追風(1)、囍龍(1)、大將軍(1)、大聖堂正千里追風(1)、天塔牌(1)、天然健追風(1)、天龍千里追風(1)、安世堂 千里追風(1)、宏基 謝 基礎達三江 宏圖通四海(1)、將軍千里追風(1)、少林追風(1)、康安堂佛祖(1)、建骨寧千里(1)、德和堂千里追風(1)、德和堂強吉力萬里(1)、恆威龍(1)、文治堂將軍(1)、星加坡嘜源生(1)、星加坡嘜興寧(1)、星嘜(1)、景隆嘜(1)、杏福堂萬應千里追風(1)、松樹(1)、松樹千里追風(1)、林大夫(1)、榮興發千里追風(1)、永安靈(1)、港福堂千里追風(1)、源生隆 源生(1)、源生隆 源生 青草(1)、源生隆 源生生力(1)、源生隆千里追風(1)、源生隆源生(1)、滴通千里追風(1)、火龍(1)、獅王(1)、玉龍(1)、理之選追風(1)、百善堂追風(1)、百昌隆(1)、皇太祖千里追風(1)、盾牌(1)、笑佛牌千里追風(1)、經必需(1)、美加(1)、美堡(1)、興寧堂千里追風(1)、興寧堂生力(1)、興寧堂青草(1)、舒肌(1)、萬里追風(1)、蛇王牛(1)、誠信堂(1)、誠信堂萬宗(1)、過山風千里追風(1)、道生堂(1)、鄭大班(1)、金寶氏(1)、金獅嘜(1)、金馬打千里追風(1)、金麒麟千里追風(1)、銀虎標(1)、長春堂千里追風白虎(1)、長青堂(1)、長青堂菠蘿標千里追風(1)、集福堂黃金(1)、雙象(1)、靈芝堂金牛牌(1)、青龍(1)、飛鷹牌(1)、飛龍(1)、養和堂老師傅(1)、馬來(1)、鳯凰牌(1)、鳳凰牌千里追風(1)、黃太極(1)、黃龍一一哥(1)、黃龍一一哥真像(1)、黑人(1)
- **東方國際保健品有限公司**（58 個品牌）：金鷹(4)、健康博士(3)、仁德堂(2)、古醫(2)、同藥堂(2)、瓏昇堂(2)、福煒堂(2)、金囍(2)、金標(2)、[日‧月‧星](1)、一路通(1)、中港堂(1)、仁藥堂(1)、保民堂(1)、偉倫博士(1)、健樂寧(1)、優質(1)、功夫貼(1)、大鵬(1)、天慈堂(1)、威博士(1)、尊者(1)、御康皇(1)、敵通寜(1)、方長春(1)、日．月．星(1)、活健寶(1)、濟公(1)、猛虎牌(1)、百和堂(1)、筋骼通(1)、紅虎牌(1)、羅浮山牌(1)、老虎牌(1)、肌舒適(1)、胡慶餘堂(1)、舒通良(1)、萬獸王(1)、萬絡療(1)、虎伏靈(1)、虎嘜牌(1)、補腎皇(1)、誠富2000(1)、貼通寧(1)、過山風(1)、金虎牌(1)、金龍(1)、金龍爺(1)、鎭鎭寧(1)、鎮通寧(1)、鎮通寶(1)、長春(1)、關節寧(1)、雙錢牌(1)、飛虎牌(1)、黃龍一．一哥(1)、龍喜(1)、龍珠(1)
- **康溢醫藥有限公司**（39 個品牌）：中和堂(3)、健福堂(2)、兆坤堂(2)、博士特方(2)、國泰堂(2)、家寶素(2)、寶蛇商標(2)、怡寶隆(2)、美年(2)、美德堂(2)、萬燕堂(2)、金燕商標(2)、飛燕商標(2)、克藍瑪(1)、北京堂(1)、博研堂(1)、合生堂(1)、咳立妥(1)、咳立清(1)、堅登堡(1)、天芝建(1)、寶蔘園(1)、德夫曼(1)、惠康堂(1)、明師傅  玄(1)、李季堂(1)、民康園(1)、海森堡(1)、燕皇商標(1)、玉燕(1)、皇室(1)、科林(1)、萬康堂(1)、蔘燕堂(1)、蛇皇牌(1)、道馬克(1)、醫生鎮咳靈(1)、金蛇(1)、齊柏林(1)
- **永明公司 (永盛國際企業有限公司經營)**（26 個品牌）：德國華特莎博士(4)、洪七公(4)、添壽堂(4)、玉翔(4)、聰寶(4)、俊龍(3)、喜月牌(3)、養生坊(3)、壽龍(2)、彭太祖(2)、恆隆(2)、拾合緣(2)、何老大(1)、匯隆(1)、大華(1)、日本和漢堂(1)、星隆(1)、燿和堂(1)、瑞欣(1)、白楊牌(1)、神盾(1)、裕德堂(1)、金裝丹牌(1)、金裝塔牌(1)、霍斯(1)、順隆(1)
- **北京製藥廠 (聯益葯業有限公司經營)**（29 個品牌）：尚陽牌(3)、德國柏爾堡(3)、慈正堂(3)、神鷹牌(3)、三德堂(2)、利源祥(2)、合和堂(2)、永生堂(2)、荃德堂(2)、萬家園(2)、運城堂(2)、世民堂(1)、中原牌(1)、京葉(1)、京葯(1)、勁如剛(1)、回春園(1)、康力牌(1)、悅興堂(1)、日漢川崎(1)、日葵牌(1)、日葵牌日本戰神(1)、昌隆(1)、豐收(1)、長白山牌(1)、雙魚牌(1)、鯨魚牌(1)、黃智雄(1)、龍徳牌(1)
- **瑞士綠寶大藥廠有限公司**（42 個品牌）：綠寶(2)、健生本(1)、嘉道良(1)、婦胸寶(1)、安康泰(1)、安康舒(1)、安舒寧(1)、寧欣(1)、平壓泰(1)、平壓舒(1)、平安舒(1)、康脂寧(1)、康舒(1)、強健寶(1)、暢壓寧(1)、暢脂安(1)、暢脂舒(1)、暢舒安(1)、活生舒(1)、清感安(1)、特靈清(1)、皮康淨(1)、皮泰爾(1)、皮膚健(1)、糖燒燒(1)、經絡寶(1)、肝安(1)、肝寶寶(1)、肝康(1)、肝泰(1)、肩脊寶(1)、脂康泰(1)、舒壓寧(1)、舒欣(1)、舒欣寧(1)、舒欣平(1)、舒身安(1)、身壓寧(1)、除感(1)、順壓寧(1)、順生康(1)、黃氏(1)
- **香港千草堂中藥廠 (香港千草堂醫藥有限公司經營)**（19 個品牌）：一草堂(4)、杏春堂(4)、萬和堂(4)、医笑堂(3)、興寧堂(3)、萬字牌(3)、長康(3)、德國金寶氏(2)、百草軒(2)、美康堂(2)、華燊(2)、達波堂(2)、香港杏林堂藥業有限公司，杏(2)、上海(1)、古塔牌(1)、德國康補(1)、真喜堂(1)、靜心堂(1)、龍(1)
- **香港回春堂中藥廠 (美國草藥研究有限公司經營)**（18 個品牌）：太陽牌(4)、寶塔牌(4)、榮生(4)、海燕牌(4)、孔雀牌(3)、香港民濟堂(3)、怡康堂(2)、益安堂(2)、華生堂(2)、葵花(2)、南洋寶堂(1)、喜鵲牌(1)、天皇牌(1)、柏齡(1)、治痘妥(1)、漢堡(1)、美國草藥(1)、龍皇(1)
- **香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營)**（21 個品牌）：忠興堂(4)、濟和堂(4)、虎頭牌(4)、源生隆(3)、龍船牌(3)、嘉慶堂(2)、地球牌(2)、洪熙官(2)、健龍堂(1)、康活(1)、御賜堂(1)、日和(1)、東洋(1)、美天然(1)、荷葉清(1)、蘭納(1)、金鳳牌(1)、雄峰牌(1)、香港醫藥館(1)、鳳凰標(1)、龍珠牌(1)
- **星洲藥業**（13 個品牌）：金至尊(4)、麼利文(3)、班中 紅船牌(2)、萬隆堂(2)、金大班(2)、四季(1)、垃圾草(1)、天龍堂(1)、德草堂(1)、萬昌隆(1)、虎頭標(1)、金保堂(1)、金虎堂(1)
- **百健堂製藥(香港)有限公司**（6 個品牌）：百健園(4)、香港古松園(4)、金蠍子(3)、香港榮昌堂(3)、香港百強堂(3)、龍泰堂(3)
- **星加坡南洋製藥廠有限公司**（16 個品牌）：御健堂金裝萬應(3)、德國奔騰金裝(2)、奔騰(1)、奔騰金裝(1)、富凱牌(1)、御健堂(1)、御康堂(1)、星加坡猛龍虎金裝萬應(1)、星加坡益草堂金裝萬應(1)、猛龍虎(1)、益草堂(1)、益草堂萬應(1)、益草堂金裝三七杜仲(1)、美國富凱牌(1)、金裝萬應御健堂(1)、鯤鵬堂金裝萬應(1)
- **健臨製藥廠有限公司**（12 個品牌）：德國漢堡(3)、骨絡神(3)、一洲製藥 神農(2)、康之寶(2)、一洲製藥 神農 普羅家族(1)、一洲製藥 神農 梁培基(1)、心腦靈(1)、心腦靈 德國天地坊(1)、施絡安(1)、普羅家族(1)、梁培基 施絡安(1)、神農 一洲製藥(1)
- **古林堂藥廠 (大宏貿易有限公司經營)**（7 個品牌）：南峯牌(3)、綠百合 古林牌(3)、中聯   古林牌(2)、三精(1)、云丰   古林牌(1)、信誼 古林牌(1)、馮了性 古林牌(1)
- **豐華(香港)公司 (大宏貿易有限公司經營)**（7 個品牌）：云南白药(4)、京万红 古林牌(1)、松樹牌     古林牌(1)、松樹牌  古林牌(1)、松樹牌 古林牌(1)、長城牌 古林牌(1)、馬應龍(1)
- **嶺南藥廠(香港)有限公司**（9 個品牌）：品利(2)、公益‧(1)、南強(1)、嶺南‧(1)、嶺南嗎㖘蓆莊(1)、怡保興隆號(1)、曾家濟(1)、有利牌(1)、百中飛機標(1)
- **星加坡魚尾獅(國際)藥油廠**（10 個品牌）：星加坡周師父追風虎透骨(1)、星加坡張師父千里虎追風(1)、星加坡李師父健絡靈(1)、星加坡江劍青通脈通關靈(1)、星加坡洪師父千里虎百痛靈(1)、星加坡追風虎標舒筋活絡風痛百痛靈(1)、星加坡鄧師父鎮痛靈(1)、星加坡陳師父關節靈(1)、星加坡馬師父骨痛靈(1)、靈刺骨星加坡(1)
- **健力(股份)貿易有限公司**（3 個品牌）：京藥牌(3)、麒麟牌(3)、保濟堂(2)
- **鴻運貿易(國際)有限公司**（4 個品牌）：興隆堂(3)、德國華莎堡(2)、善理療(1)、花豹牌(1)
- **香港忠信製藥廠**（2 個品牌）：醫+100(4)、富士山牌(2)
- **和興白花油藥廠有限公司**（4 個品牌）：和興(2)、和興白花油(2)、白花(1)、白花油(1)
- **香港生物科技研究院有限公司**（2 個品牌）：生科(4)、補益坊(1)
- **仁泰葯業有限公司**（2 個品牌）：三金(3)、鼎爐牌(2)
- **聯益葯業有限公司**（2 個品牌）：寶富堂(3)、鴻煒堂(2)
- **滙信貿易公司**（2 個品牌）：帆船牌(3)、奕生堂(2)
- **富灝製藥廠有限公司**（2 個品牌）：郅臻堂(3)、健康觀(2)
- **廣藥白雲山香港有限公司**（3 個品牌）：中一牌(2)、白云山(2)、正清(1)
- **仙然康寶發展有限公司**（4 個品牌）：仙然坊(2)、仙然(1)、蠍標 銀虎標(1)、豐(1)
- **泉昌有限公司**（4 個品牌）：百靈鳥 泉昌(2)、以岭 泉昌(1)、同仁堂    泉昌(1)、同仁堂  泉昌(1)
- **科達藥業有限公司**（5 個品牌）：保多康(1)、嵐國(1)、理大精研(1)、草姫(1)、金時代(1)
- **華達藥業有限公司**（5 個品牌）：健栢(1)、捷時(1)、華莎堡(1)、華達(1)、達洛適(1)
- **關東百源堂(靈藥德興堂)聯合藥廠有限公司**（5 個品牌）：南海觀音堂(1)、第一標(1)、鐵羅漢(1)、雪山蓮牌(1)、靈藥德興堂/金球標(1)
- **真龍藥業公司**（5 個品牌）：紅鳥(1)、長春百中(1)、雙隆(1)、黃老大(1)、龍嘜(1)
- **宏濟堂(香港)有限公司**（1 個品牌）：宏濟堂(4)
- **漳龍實業有限公司**（1 個品牌）：片仔癀(4)
- **百順藥業有限公司**（1 個品牌）：百順(4)
- **盈弘健康食品有限公司**（1 個品牌）：運通補(4)
- **香港長春堂藥圃製藥廠**（1 個品牌）：長春堂(4)
- **創生興業有限公司**（1 個品牌）：髮再生(4)
- **明華(香港)企業有限公司**（2 個品牌）：雷氏(3)、黃浦(1)
- **太和堂製藥(香港)有限公司**（2 個品牌）：骨骼健(3)、脫苦寶(1)
- **二天堂有限公司**（3 個品牌）：二天   佛嘜(2)、二天  佛嘜(1)、二天 佛嘜(1)
- **東寶堂控股有限公司**（2 個品牌）：東寶堂(2)、香雪(2)
- **安康國際股份(香港)有限公司**（3 個品牌）：甘諾寶力(2)、恒瑞寶(1)、麗康寶(1)
- **海山堂藥業有限公司**（4 個品牌）：八虎王(1)、凌萬全堂(1)、巨龍牌(1)、鼎葫(1)
- **中智藥業香港有限公司**（1 個品牌）：中智(3)
- **國源國藥(香港)製藥集團有限公司**（1 個品牌）：同一堂(3)
- **香港同濟德珍堂藥業有限公司**（1 個品牌）：德珍堂(3)
- **梁介福(斧標)藥業有限公司**（1 個品牌）：斧標(3)
- **無限極(香港)有限公司**（1 個品牌）：無限極(3)
- **大安製藥廠**（1 個品牌）：牛頭牌(3)
- **浦泰有限公司**（1 個品牌）：皇牌(3)
- **益安有限公司**（1 個品牌）：益安(3)
- **北京同仁堂香港藥業管理有限公司**（1 個品牌）：達仁堂(3)
- **盛大醫藥有限公司**（1 個品牌）：金葫蘆(3)
- **美得集團有限公司**（1 個品牌）：雙蝦標(3)
- **李衆勝堂(集團)有限公司**（2 個品牌）：保濟(2)、天喜堂(1)
- **澳美製藥（中藥）有限公司**（2 個品牌）：紅竹(2)、奧泰靈(1)
- **中國醫館**（2 個品牌）：藏紅寧(2)、中國醫館(1)
- **香港李萬山葯廠有限公司**（2 個品牌）：釣魚牌(2)、李萬山 釣魚牌(1)
- **香港紫花油大藥廠有限公司**（3 個品牌）：淡花甜香(1)、芳香紅薇(1)、馥郁白木(1)
- **中科健康國際(香港)有限公司**（1 個品牌）：中ZK科(2)
- **艾爾奇有限公司**（1 個品牌）：五毒皇(2)
- **承諾國際有限公司**（1 個品牌）：以嶺(2)
- **香港張仲景集團有限公司**（1 個品牌）：仲景(2)
- **捷成藥業(香港)有限公司**（1 個品牌）：元力漢方(2)
- **香港永康製藥有限公司**（1 個品牌）：向海堂(2)
- **和治漢方藥業有限公司**（1 個品牌）：和治(2)
- **中健國際集團有限公司**（1 個品牌）：國珍(2)
- **養吾堂藥廠有限公司**（1 個品牌）：大神天照(2)
- **天大藥業(香港)有限公司**（1 個品牌）：天大(2)
- **麒麟藥業(香港)有限公司**（1 個品牌）：太安堂(2)
- **香港四時春製藥廠有限公司**（1 個品牌）：御藥堂(2)
- **東阿阿膠國際有限公司**（1 個品牌）：東阿阿膠(2)
- **三興葯材行**（1 個品牌）：棧橋牌(2)
- **永安藥品貿易有限公司**（1 個品牌）：櫻花(2)
- **香港吳錫奎日本整脊醫藥學會有限公司**（1 個品牌）：皇城牌(2)
- **梁培基藥廠(澳門)有限公司**（1 個品牌）：馬田博士(2)
- **良偉有限公司**（1 個品牌）：鷹牌(2)
- **善億堂藥廠有限公司**（2 個品牌）：乾隆(1)、善億堂(1)
- **中玉(香港)貿易公司 (現代中醫葯企業經營)**（2 個品牌）：希望(1)、林恆(1)
- **英吉利製葯廠有限公司**（2 個品牌）：強力獅子(1)、雙鯉(1)
- **華順藥業有限公司**（2 個品牌）：益壽寧(1)、華順 / 京李時珍(1)
- **龍發製藥(香港)有限公司**（2 個品牌）：龍發(1)、龍發輕盈版排毒美顏寶(1)
- **泰山企業貿易公司 (T M LIN CO LTD經營)**（1 個品牌）：人字牌(1)
- **香港馬世良堂製藥有限公司**（1 個品牌）：伯康(1)
- **湯紹聰跌打醫館藥業有限公司**（1 個品牌）：佛笑油(1)
- **保滋堂潘務菴**（1 個品牌）：八寶珠珀保嬰丹(1)
- **濟眾堂**（1 個品牌）：古家輝(1)
- **香港海天濃縮中藥有限公司**（1 個品牌）：可伊(1)
- **蘇可安藥業(香港)有限公司**（1 個品牌）：可安(1)
- **永昌泰參茸行有限公司**（1 個品牌）：吉祥牌(1)
- **呂偉佳傷科通絡油有限公司**（1 個品牌）：呂偉佳(1)
- **德榮藥業有限公司**（1 個品牌）：呂烈真像(1)
- **嘉應國際集團有限公司**（1 個品牌）：嘉應牌(1)
- **建興隆葯業有限公司**（1 個品牌）：天士力(1)
- **香港紫荊醫藥科技有限公司**（1 個品牌）：太子神悅(1)
- **寶人和五寶油葯酒廠**（1 個品牌）：寶人和(1)
- **寶芝堂藥業公司**（1 個品牌）：寶芝堂(1)
- **德麗寶藥業有限公司**（1 個品牌）：寶蓮牌(1)
- **葵花醫藥集團(香港)有限公司**（1 個品牌）：小葵花(1)
- **潘高壽**（1 個品牌）：康多寶(1)
- **天晟泰豐控股(中國)有限公司**（1 個品牌）：康祺(1)
- **日惠株式會社有限公司**（1 個品牌）：御惠(1)
- **中華御醫堂養生文化研究院有限公司**（1 個品牌）：御醫堂(1)
- **長友國際貿易公司**（1 個品牌）：德善(1)
- **京都念慈菴總廠有限公司**（1 個品牌）：念慈菴(1)
- **山洋企業有限公司**（1 個品牌）：慶康(1)
- **加聯國際有限公司**（1 個品牌）：日產霊芝(1)
- **朗致藥業(香港)有限公司**（1 個品牌）：朗致(1)
- **香港中醫眼科中心藥廠**（1 個品牌）：李賀誠(1)
- **杏林居有限公司**（1 個品牌）：杏林堂(1)
- **濟生堂製藥廠有限公司**（1 個品牌）：東大  威博士(1)
- **太太藥業(香港)有限公司**（1 個品牌）：正源丹(1)
- **沃華醫藥國際有限公司**（1 個品牌）：沃華(1)
- **海天堂製藥有限公司**（1 個品牌）：海天堂(1)
- **炳翰(香港)企業有限公司**（1 個品牌）：炳翰(1)
- **香港遠至藥業有限公司**（1 個品牌）：玖卫(1)
- **香港百藥祖醫藥有限公司**（1 個品牌）：百藥祖(1)
- **盧榮初，盧文揚中藥製藥廠 (祺利國際有限公司經營)**（1 個品牌）：盧榮初真像(1)
- **細莊科技藥業有限公司**（1 個品牌）：福(1)
- **福林堂(香港)有限公司**（1 個品牌）：福林堂(1)
- **福森藥業有限公司**（1 個品牌）：福森(1)
- **維特健靈大藥廠**（1 個品牌）：維特健靈盈養草(1)
- **美寶集團(香港)有限公司**（1 個品牌）：美寶(1)
- **良友藥業有限公司**（1 個品牌）：群星(1)
- **中國麥迪舜醫療集團有限公司**（1 個品牌）：聚協昌(1)
- **昭襄行**（1 個品牌）：芙原(1)
- **草姬國際有限公司**（1 個品牌）：草姬(1)
- **何熙明藥廠**（1 個品牌）：萬景石岩(1)
- **蜆殼藥行**（1 個品牌）：蜆壳(1)
- **安凱實業有限公司**（1 個品牌）：西帕(1)
- **大中華生命科技集團有限公司**（1 個品牌）：金不換(1)
- **金日投資集團有限公司**（1 個品牌）：金日(1)
- **皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營)**（1 個品牌）：金蝠牌百痛敵(1)
- **美輝醫療器材有限公司**（1 個品牌）：長壽牌(1)
- **力達藥業有限公司**（1 個品牌）：雙喜牌(1)
- **蓬瀛仙館**（1 個品牌）：香港蓬瀛仙館(1)
- **京都養生堂製藥廠有限公司**（1 個品牌）：黃得通(1)
- **奧斯佳(國際)藥業有限公司**（1 個品牌）：黑螞蟻牌(1)


## 可用持有人

共 95 個。

| 持有人 | 產品數 | 網址 | 備註 |
|--------|--------|------|------|
| 順升實業有限公司 | 533 | https://www.yeeontong.com.hk/ | 怡安堂官方網店可打開，有產品頁。 |
| 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營) | 391 | https://hungwin.hk/ | 鴻運／濟眾堂官網可打開，有產品頁。 |
| 星洲藥業 | 374 | https://singaporemedicine.com.hk/ | 星洲藥業官網可打開，有產品頁。 |
| 北京製藥廠 (聯益葯業有限公司經營) | 344 | https://lypmedicine.com/shop/ | 聯益藥業商店可打開，有產品頁。 |
| 農本方有限公司 | 312 | https://eshop.purapharm.com/ | 培力官方網店可打開，有農本方產品頁。 |
| 美利加藥廠有限公司 | 275 | http://shop.merika.com.hk/ | 美利加商店可打開，有部分品牌目錄。 |
| 康溢醫藥有限公司 | 230 | https://canhealth-pharm.com/products.html | 康溢官網可打開爾康堂產品頁。 |
| 漢方醫藥有限公司 | 209 | https://www.hftcm.com/ | 漢立方官網產品頁可讀到 HKC。 |
| 永明公司 (永盛國際企業有限公司經營) | 184 | https://www.wmm.com.hk/products | 永明官網產品頁可讀到 HKC。 |
| 香港海天濃縮中藥有限公司 | 166 | https://www.hoitin2u.com/ | 海天官網可打開，產品頁可讀到 HKC。 |
| 太和堂製藥(香港)有限公司 | 127 | https://www.hinsang.com.hk/ | 衍生官網可打開，有產品頁。 |
| 鴻運貿易(國際)有限公司 | 126 | https://hungwin.hk/ | 鴻運官網可打開，有產品頁。 |
| 香港千草堂中藥廠 (香港千草堂醫藥有限公司經營) | 122 | https://www.hkcct.com.hk/ | 千草堂官網可打開，有產品頁。 |
| 香港回春堂中藥廠 (美國草藥研究有限公司經營) | 107 | https://www.hkhuichuntang.com/ | 回春堂網店可打開，有產品頁。 |
| 皇冠(國際)醫藥保健公司 (皇冠實業有限公司經營) | 79 | https://king-crown.com/ | 皇冠官網可打開，有產品頁。 |
| 香港生物科技研究院有限公司 | 77 | https://www.nutrigreen.com/ | 綠養坊官網可打開，有產品頁。 |
| 位元堂藥廠有限公司 | 68 | https://www.wyteshop.com/ | 位元堂網店產品頁可讀到 HKC。 |
| 歐美製藥廠有限公司 | 65 | https://lamkamsang.com/ | 林淦生官網可打開，有產品頁。 |
| 香港陳李濟藥廠有限公司 | 62 | https://www.chanlichai.com.hk/ | 香港陳李濟官網可打開，有產品頁。 |
| 培力(香港)健康產品有限公司 | 56 | https://eshop.purapharm.com/ | 培力官方網店可打開。 |
| 維特健靈大藥廠 | 55 | https://www.vitagreen.com/ | 維特健靈官網可打開，有產品頁。 |
| 馬百良葯廠有限公司 | 55 | https://www.mapakleung.com/ | 馬百良官網可打開，有產品頁。 |
| 星加坡魚尾獅(國際)藥油廠 | 52 | https://singapore-merlion.com/ | 魚尾獅官網可打開，有中成藥註冊產品目錄。 |
| 余仁生(香港)有限公司 | 51 | https://shop.euyansang.com.hk/ | 余仁生網店可打開，有產品頁。 |
| 濟生堂製藥廠有限公司 | 50 | https://www.chaisentomg.com/ | 濟生堂官網可打開，有產品頁。 |
| 海山堂藥業有限公司 | 47 | http://www.hysan-pharm.com/ | 海山堂官網可打開，有產品目錄。 |
| 嶺南藥廠(香港)有限公司 | 45 | http://www.lingnam.hk/ | 嶺南官網可打開，有產品頁。 |
| 永康醫藥公司 (冠豐資源有限公司經營) | 35 | https://winghongmedicine.com/ | 永康醫藥官網可打開，有產品目錄。 |
| 北京同仁堂國藥有限公司 | 32 | https://eshop.tongrentangcm.com/ | 同仁堂國藥網店可打開，有產品頁。 |
| 京都念慈菴總廠有限公司 | 31 | https://www.ninjiom.com/ | 念慈菴官網可打開，有產品系列頁。 |
| 關東百源堂(靈藥德興堂)聯合藥廠有限公司 | 26 | https://www.pakyuentong.com/ | 百源堂官網可打開，有產品頁。 |
| 德泰堂中藥廠有限公司 | 25 | https://www.takthaitong.com.hk/ | 德泰堂官網產品頁可打開。 |
| 真龍藥業公司 | 25 | https://www.chunlung.com/ | 真龍官網可打開，有產品頁。 |
| 恒昌隆藥品有限公司 | 18 | https://hk-hcl.com/ | 恒昌隆網店可打開，有產品頁。 |
| 李衆勝堂(集團)有限公司 | 16 | https://pochaipills.com/ | 保濟丸官網品質保證頁可讀到 HKC-00232。 |
| 聯益葯業有限公司 | 16 | https://lypmedicine.com/shop/ | 聯益商店可打開。 |
| 香港榮燊製藥廠 (長江貿易公司經營) | 16 | https://www.wingsundrugfty.com/ | 馮榮太／榮燊官網可打開，有產品頁。 |
| 香港永康製藥有限公司 | 16 | https://www.winghonghk.com/ | 永康製藥官網可打開，有順心堂目錄。 |
| 寶和堂製藥廠有限公司 | 15 | https://www.hkpowotong.com/ | 寶和堂官網可打開，產品目錄有 HKC。 |
| 明華(香港)企業有限公司 | 15 | https://www.mingwahshop.com/ | 明華網店可打開，長城牌產品頁可讀到註冊編號。 |
| 香港陳老二藥廠有限公司 | 15 | https://chanloyi.com/ | 陳老二官網可打開，有產品頁。 |
| 和興白花油藥廠有限公司 | 13 | https://www.whiteflower.com/ | 白花油官網與網店可打開，有產品頁。 |
| 黎昇中藥廠有限公司 | 11 | https://laismedicine.com/ | 黎氏藥業官網產品頁可讀到 HKC-00266。 |
| 英吉利製葯廠有限公司 | 10 | https://shimalong.hk/ | 獅馬龍官網可打開，有產品頁。 |
| 健絡通藥業有限公司 | 9 | https://herbalgy.com/ | 健絡通官網可打開，有產品頁。 |
| 中國神威藥業(香港)有限公司 | 8 | https://www.shineway.com.hk/ | 神威香港網站可打開，有產品目錄。 |
| 傲然藥業(香港)有限公司 | 8 | https://www.sinohk.com/ | 中港醫藥／種福堂官網可打開，有產品頁。 |
| 建興隆葯業有限公司 | 8 | https://kianhinleong.com.hk/ | 建興隆官網可打開，有茶花牌產品頁。 |
| 百草堂有限公司 | 8 | https://winsorhealth.com/ | 百草堂有限公司官網可打開，有產品頁。 |
| 黃道益活絡油有限公司 | 7 | https://www.wongtoyick.com.hk/ | 官網可讀到 HKC-01668。 |
| 吉星堂有限公司 | 6 | https://www.keyspeutic.com/ | 吉星堂官網可打開，產品頁可讀到 HKC。 |
| 太和洞藥廠有限公司 | 6 | https://www.taiwotung.com/ | 太和洞官網可打開，有產品頁。 |
| 東衍(香港)有限公司 | 6 | http://tongune.com/ | 東健牌官網可打開，有產品頁。 |
| 虎豹兄弟國際(香港)有限公司 | 6 | https://www.tigerbalm.com/hk/ | 虎標香港官網可打開，有產品頁。 |
| 香港紫花油大藥廠有限公司 | 6 | https://www.hkzihua.com/ | 紫花油官網可打開。 |
| 和順堂(國際)醫藥有限公司 | 4 | https://shop.wellsoon.hk/ | 搜尋「和順堂(國際)醫藥有限公司 學者靈芝 香港 官網」，找到 wellsoon.hk 及 shop.wellsoon.hk。已打開聯絡頁：寫明和順堂（國... |
| 國際製藥廠有限公司 | 4 | http://www.nationalpharma.com/product_list.php?tid=2 | 搜尋「國際製藥廠有限公司 香港 強力安拿痛靈清香膏 官網」，找到 www.nationalpharma.com。已打開產品列表：強力安拿痛靈清香膏 H.K... |
| 德翰貿易有限公司 | 4 | https://www.teckaun.hk/ | 搜尋「德翰貿易有限公司 香港 德安涼茶丸 官網」，找到 www.teckaun.hk。已打開首頁：寫明港澳總代理德翰貿易有限公司，產品表列出德安風痧濟急丸... |
| 漢生堂藥業有限公司 | 4 | https://www.hanshengtang.com/ | 搜尋「漢生堂藥業有限公司 香港 資癸元陽 官網」，找到 www.hanshengtang.com。香港品牌發展局頁亦列出該網址。已打開首頁及中成藥產品頁：... |
| 南山堂中醫跌打 | 3 | https://www.namshantong.com.hk/ | 搜尋「南山堂中醫跌打 香港 南山堂仙翁油 官網」，找到 www.namshantong.com.hk。已打開首頁、註冊中成藥頁及仙翁油產品頁。藥品頁列出江... |
| 班中八和堂(香港)有限公司 | 3 | https://pcpwt.store/ | 搜尋「班中八和堂(香港)有限公司 撻爛枱跌打丸 官網」。香港品牌發展局列出 www.panchungpatwotong.com；另有網店 pcpwt.st... |
| 協通事業有限公司 | 2 | https://kyotsujigyo.net/products/vitalifex | Searched 協通事業有限公司 肝腎力 養肝力 香港 官網. Opened kyotsujigyo.net product pages and vit... |
| 山洋企業有限公司 | 2 | https://sealand-hk.com/shop/ | Searched 山洋企業有限公司 慶康 雲芝糖肽精華 香港 官網. Opened sealand-hk.com homepage, shop, and ... |
| 平安膏有限公司 | 2 | https://pingonointment.net/ | 鄒健平安膏官網可讀到 HKC-00009。 |
| 東大藥業公司 | 2 | https://www.chaisentomg.com/products/east-great-menthol-ointment | Searched 東大藥業公司 東大強力薄荷膏 香港 官網 and EAST GREAT MENTHOL OINTMENT chaisentomg HKC... |
| 潘高壽 | 2 | http://pgshk.com/ | 潘高壽香港官網可打開，有產品頁。 |
| 美加康醫藥保健公司 | 2 | https://megahong.com.hk/products.php | Searched 美加康醫藥保健公司 大佛喉露 香港 官網 and 大佛喉露 HKC-07183. Opened https://megahong.com... |
| 虎標萬金油(香港)有限公司 | 2 | https://www.tigerbalm.com/hk/ | 虎標香港官網可打開。 |
| 香港吳錫奎日本整脊醫藥學會有限公司 | 2 | https://www.ngshekkwai.com/neck-comfort | Searched 香港吳錫奎日本整脊醫藥學會 皇城牌 頸適安 官網. Opened https://www.ngshekkwai.com/ and /ne... |
| 香港天壽堂藥行有限公司 | 2 | http://www.tstmc.com.hk/product.php?ID=4 | Searched 香港天壽堂藥行有限公司 姑嫂牌 調經姑嫂丸 官網 and 天壽堂健腎丸 HKC-00964 tstmc.com.hk. Opened h... |
| 香港正安堂藥廠有限公司 | 2 | https://chingontong.com/ | 正安堂官網產品頁可讀到 HKC-00011。 |
| 骨科三王牌研究製藥有限公司 | 2 | https://triplekings.com.hk/product.htm | Searched 骨科三王牌研究製藥有限公司 舊患骨刺王 官網. WebFetch of product.htm dropped the connecti... |
| 龍發製藥(香港)有限公司 | 2 | https://www.longfar.com.hk/products/beauty--healthy | Searched 龍發製藥(香港)有限公司 排毒美顏寶 官網. First WebFetch of longfar.com.hk returned 500... |
| 余仁生藥業有限公司 | 1 | https://shop.euyansang.com.hk/ | 余仁生網店可打開。 |
| 保滋堂潘務菴 | 1 | https://www.pochetong.com/products/xilie/bazhu_baodan_542419.html | Searched 保滋堂潘務菴 保嬰丹 香港 官網. Opened https://www.pochetong.com/ and product page... |
| 利來藥業有限公司 | 1 | https://loyaladv.com.hk/product_cat.php | Searched 利來藥業有限公司 特靈辣椒膠布 香港 and site:loyaladv.com.hk. Opened loyaladv.com.hk ... |
| 加聯國際有限公司 | 1 | https://www.canited.com/zh/%e6%97%a5%e7%94%a2%e7%89%8c%e7%b4%94%e9%9d%88%e8%8a%9d/ | Searched 加聯國際有限公司 日產牌純靈芝 香港 官網. Opened https://www.canited.com/zh/日產牌純靈芝/. Pa... |
| 呂偉佳傷科通絡油有限公司 | 1 | http://luiwaikaiherbaloil.com.hk/product.php | Searched 呂偉佳傷科通絡油有限公司 通絡油 香港 官網. Opened http://luiwaikaiherbaloil.com.hk/prod... |
| 寶人和五寶油葯酒廠 | 1 | https://poyanwoo.com.hk/products.php | Searched 寶人和五寶油葯酒廠 五寶油 香港 官網. Opened poyanwoo.com.hk and products.php. Offici... |
| 寶芝堂藥業公司 | 1 | https://www.bzt.com.hk/product-page/%E6%B4%BB%E7%B5%A1%E8%B7%8C%E6%89%93%E9%85%92-1%E6%94%AF%E8%A3%9D-1 | 搜尋「寶芝堂藥業公司 香港 活絡跌打酒 官網」。打開 bzt.com.hk 產品頁，公司為寶芝堂藥業公司，產品名活絡跌打酒，包裝每瓶60毫升，與資料庫名稱... |
| 川豐公司 | 1 | https://chinhonghk.com/ | Searched 川豐公司 甘桔喉糖片 香港 官網. Opened https://chinhonghk.com/. Site title CHIN HO... |
| 德榮藥業有限公司 | 1 | https://www.luilit1964.com.hk/products/ | Searched 德榮藥業有限公司 呂烈跌打油 香港 官網. Opened https://www.luilit1964.com.hk/products/... |
| 日惠株式會社有限公司 | 1 | https://www.mikei.hk/3packspromotion | Searched 日惠株式會社 御惠牌 赤靈芝精華 香港 官網. Opened https://www.mikei.hk/ and https://www... |
| 梁華藥業有限公司 | 1 | http://www.leungwah.com.hk/ | Searched 梁華藥業有限公司 梁華按摩膏 香港 官網. Opened http://www.leungwah.com.hk/. Site is 梁華... |
| 泰山企業貿易公司 (T M LIN CO LTD經營) | 1 | https://taisan.com.hk/info-kyushin/kyushin-product/ | Searched 泰山企業貿易公司 T M LIN 救心 人字牌 香港 官網. Opened https://taisan.com.hk/ and htt... |
| 湯紹聰跌打醫館藥業有限公司 | 1 | https://www.bonesetter.com.hk/product.html | Searched 湯紹聰跌打醫館藥業有限公司 佛笑油 香港 官網. Directory listed www.bonesetter.com.hk. Ope... |
| 炳翰(香港)企業有限公司 | 1 | https://binghan.com.hk/ | Searched 炳翰(香港)企業有限公司 炳翰人蔘粉 官網. WebFetch of https://binghan.com.hk/ timed out... |
| 細莊科技藥業有限公司 | 1 | https://www.caichong.com.hk/online_shop/tc/ | 搜尋「細莊科技藥業有限公司 香港 阿膠 福 官網」。打開官網首頁，公司名為細莊科技藥業有限公司，最新消息列出「福牌 山東阿膠」，並寫「中成藥產品編號 HK... |
| 美輝醫療器材有限公司 | 1 | https://pain-relief.com.hk/770025.html | Searched 美輝醫療器材有限公司 長壽牌 行血止痛膏藥膠布 官網. Opened https://pain-relief.com.hk/770025... |
| 蓬瀛仙館 | 1 | https://www.fysk.org/chinesemedical-medicine/ | Searched 蓬瀛仙館 蓬瀛跌打酒 官網. Opened https://www.fysk.org/chinesemedical-medicine/.... |
| 蜆殼藥行 | 1 | https://shell-stomach.com.hk/hk/%E9%90%B5%E7%BD%90%E8%A3%9D/ | Searched 蜆殼藥行 香港 官網 胃散 蜆壳. Opened https://www.shell-stomach.com.hk/ and produ... |
| 長友國際貿易公司 | 1 | https://www.ntc.hk/product/%e5%8f%83%e8%8a%b1%e6%b6%88%e6%b8%b4%e8%8c%b6/ | 搜尋「長友國際貿易公司 香港 官網 參花消渴茶 德善」。打開官網 ntc.hk 產品頁，頁面標題為長友國際貿易公司，產品名參花消渴茶，並列出香港中成藥註冊... |
| 香港中醫眼科中心藥廠 | 1 | https://www.leehocheng-hk.net/ | Searched 香港中醫眼科中心藥廠 李賀誠 視脈通丸 官網. Opened https://www.leehocheng-hk.net/ and ca... |
| 香港千草堂醫藥有限公司 | 1 | https://www.hkcct.com.hk/ | 千草堂官網可打開。 |
| 香港貿易有限公司 | 1 | https://yomeishu.hk/contact.php | Searched 香港貿易有限公司 養命酒 官網 香港. Opened https://yomeishu.hk/, https://yomeishu.hk... |

## 不可用持有人

共 164 個。

| 持有人 | 產品數 | 網址 | 備註 |
|--------|--------|------|------|
| 星加坡鴻威藥業公司 | 263 | https://spheadway.com/ | 候選官網本次無法穩定打開產品頁。 |
| 萃健貿易發展有限公司 | 190 | — | 未找到官方產品網站。 |
| 浦泰有限公司 | 171 | — | 未找到官方產品網站。 |
| 百健堂製藥(香港)有限公司 | 165 | — | 未找到官方產品網站。 |
| 百草堂(香港)中草藥製造商有限公司 | 103 | — | 未找到官方產品網站。勿與百草堂有限公司混淆。 |
| 陳日興制葯廠 | 91 | — | 未找到官方產品網站。 |
| 健力(股份)貿易有限公司 | 88 | — | 未找到官方產品網站。 |
| 香港忠信製藥廠 | 66 | https://www.hkchungshun.com/ | 官網為代工／註冊服務介紹，沒有自有中成藥產品目錄。 |
| 康富藥業公司 | 40 | — | 未找到官方產品網站。 |
| 良偉有限公司 | 37 | — | 未找到官方產品網站。 |
| 滙信貿易公司 | 28 | — | 未找到官方產品網站。 |
| 艾爾奇有限公司 | 25 | http://www.alagategroup.com/ | 官網為註冊顧問服務，沒有青活產品目錄。 |
| 香港長春堂藥圃製藥廠 | 23 | — | 未找到官方產品網站。 |
| 永安藥品貿易有限公司 | 21 | — | 未找到官方產品網站。 |
| 宜利天然保健品有限公司 | 19 | — | 未找到官方產品網站。 |
| 永安葯業公司 | 19 | — | 未找到官方產品網站。 |
| 養吾堂藥廠有限公司 | 19 | — | 未找到官方產品網站。 |
| 香港國標檢驗檢測有限公司 | 19 | — | 持有人為檢測機構，沒有中成藥產品目錄。 |
| 佛教華夏中醫學院有限公司 | 16 | https://vassarcmc.net/ | 學院網站沒有產品頁。 |
| 何知我製藥廠 (鼎發貿易有限公司經營) | 15 | — | 未找到官方產品網站。 |
| C．T．Y．中藥製藥廠 | 14 | — | 未找到官方產品網站。 |
| 偉信(香港)貿易有限公司 | 14 | — | 未找到官方產品網站。 |
| 十明堂有限公司 | 14 | http://www.solarplus.hk/ | 網域為停放頁。 |
| 百成堂藥廠有限公司 | 14 | https://www.pakshingtong.com/ | 官網本次 403／Cloudflare 擋住。 |
| 黃立光葯業有限公司 | 14 | — | 未找到官方產品網站。 |
| 彭壽堂(香港)有限公司 | 13 | — | 未在本輪找到可核對的官方產品目錄。 |
| 梁培基藥廠(澳門)有限公司 | 13 | — | 未找到官方產品網站。 |
| 南洋藥廠有限公司 | 12 | — | 未找到官方產品網站。 |
| 歐美藥業集團有限公司 | 12 | — | 未找到官方產品網站。 |
| 淮安田七有限公司 | 12 | — | 未在本輪找到可核對的官方產品目錄。 |
| 廣州康和藥業(香港)有限公司 | 11 | — | 未在本輪找到可核對的官方產品目錄。 |
| 自力製藥廠 | 11 | — | 未找到官方產品網站。 |
| 香港錦柏堂藥業有限公司 | 11 | — | 未找到官方產品網站。 |
| 中日飛達聯合有限公司 | 10 | — | 未在本輪找到可核對的官方產品目錄。 |
| 天利藥業國際有限公司 | 10 | — | 未在本輪找到可核對的官方產品目錄。 |
| 華安藥行 | 10 | — | 未在本輪找到可核對的官方產品目錄。 |
| 香港同康葯業有限公司 | 10 | — | 未在本輪找到可核對的官方產品目錄。 |
| 國源國藥(香港)製藥集團有限公司 | 9 | — | 未找到可核對的香港官方產品目錄。 |
| 富華醫藥科技有限公司 | 9 | — | 未找到官方產品網站。 |
| 新加坡李氏科研有限公司 | 9 | — | 未找到官方產品網站。 |
| 貝盛(香港)藥業有限公司 | 9 | — | 未找到官方產品網站。 |
| 三江行 | 8 | — | 未找到官方產品網站。 |
| 新永安藥業有限公司 | 8 | — | 未找到官方產品網站。 |
| 榮昌行(香港)有限公司 | 8 | — | 未找到官方產品網站。 |
| 潮發貿易公司 | 8 | — | 未找到官方產品網站。 |
| 潮發貿易有限公司 | 8 | — | 未找到官方產品網站。 |
| 華寧國產葯品公司 | 8 | — | 未找到官方產品網站。 |
| 萬山堂大健康有限公司 | 8 | — | 未找到官方產品網站。 |
| 香港漢草堂中藥有限公司 | 8 | — | 未在本輪找到可核對的官方產品目錄。 |
| 香港聯華藥業有限公司 | 8 | — | 未在本輪找到可核對的官方產品目錄。 |
| 保心安藥廠有限公司 | 7 | https://www.posumon.com.hk/ | 官網更新中，產品頁 404。 |
| 德盛行實業有限公司 | 7 | — | 未找到官方產品網站。 |
| 青松藥圃有限公司 | 7 | — | 未在本輪找到可核對的官方產品目錄。 |
| 順達行 | 7 | — | 未找到官方產品網站。 |
| 香港保和堂製藥有限公司 | 7 | http://www.bht123.com/ | 候選官網本次無法打開。 |
| 九惠制葯國際股份有限公司 | 6 | — | 未在本輪找到可核對的官方產品目錄。 |
| 威斯蘭製藥(香港)有限公司 | 6 | — | 未找到官方產品網站。 |
| 宜利製藥廠香港有限公司 | 6 | — | 未找到官方產品網站。 |
| 日本和漢藥研究社有限公司 | 6 | — | 未找到官方產品網站。 |
| 李論博士製藥有限公司 | 6 | — | 未在本輪找到可核對的官方產品目錄。 |
| 綠島中醫藥國際集團有限公司 | 6 | https://www.greenisland.cn/ | 網域待售。 |
| 香港同德堂有限公司 | 6 | — | 未在本輪找到可核對的官方產品目錄。 |
| 黃祥華流行堂藥廠 | 6 | — | 未在本輪找到可核對的官方產品目錄。 |
| 中國宏興藥品有限公司 | 5 | — | 未在本輪找到可核對的官方產品目錄。 |
| 亞美利加飲品有限公司 | 5 | — | 搜尋「亞美利加飲品有限公司 香港 官網 德國金鷹辣椒鎮痛膏布」。結果只有公司註冊目錄（crhk.guru、coltd.hk、hongkongcompany... |
| 富灝製藥廠有限公司 | 5 | — | 未找到官方產品網站。 |
| 新興制葯廠 | 5 | https://sunhingpcl.wixsite.com/index | 搜尋「新興制葯廠 香港 官網 同元堂 精製保嬰丹」，找到 sunhingpcl.wixsite.com。已打開首頁及 about_us：頁面為 SUN H... |
| 樂漢有限公司 | 5 | — | 搜尋「樂漢有限公司 香港 官網 五羊牌 跌打止痛膏 HKC」。結果為公司查冊頁、tcmhongkong.com HKC-03396，以及海運藥房 paci... |
| 青鳥製藥廠 (鼎發貿易有限公司經營) | 5 | — | 搜尋「青鳥製藥廠 鼎發貿易有限公司 香港 官網 青鳥功夫大活絡油」。結果為 tcmhongkong.com 持有人頁、HKC-02796 資料頁、中醫藥發... |
| 新台貿易有限公司 | 4 | — | 搜尋「新台貿易有限公司 香港 三帆活絡消痛膏藥膠布 百草堂」。結果為 tcmhongkong.com HKC-07728、ecway.hk，以及內地藥店 ... |
| 星輝實業公司 | 4 | — | 搜尋「星輝實業公司 香港 德國農夫之寶 辣椒鎮痛膠布」。結果為 tcmhongkong.com HKC-09522 / 09525 / 09528、中醫藥... |
| 源豐行 | 4 | — | 搜尋「源豐行 香港 賽霉安 鼎爐 官網」。結果為商號會員名冊 PDF、tcmhongkong.com 的 HKC-00384 / HKC-00410 / ... |
| 聯星藥品有限公司 | 4 | — | 搜尋「聯星藥品有限公司 香港 白花蛇舌草膠囊 官網」。結果為公司查冊、tcmhongkong.com HKC-02049，以及裕華網店零售頁（該頁有 HK... |
| 華潤堂有限公司 | 4 | — | 華潤堂實體與網店已結束營業。 |
| 香港利康有限公司 | 4 | — | 搜尋「香港利康有限公司 頸復康顆粒 官網」。結果為 tcmhongkong.com HKC-16365、公司查冊，以及利康中西藥房 leehong-gro... |
| 香港和輪葯業有限公司 | 4 | — | 搜尋「香港和輪葯業有限公司 心血順寧膠囊 官網」。結果為 tcmhongkong.com HKC-00551、findmedhk.com、公司查冊頁及 e... |
| 香港濟修堂大藥廠有限公司 | 4 | — | 搜尋「香港濟修堂大藥廠有限公司 官網 保嬰丹」及「濟修堂 香港 官網 jixiutang OR 金邦醫藥」。結果為公司查冊（前稱金邦醫藥集團有限公司）及 ... |
| 中生科大生物科技(香港)有限公司 | 3 | — | 搜尋「中生科大生物科技(香港)有限公司 甯余堂 官網」。結果為 tcmhongkong.com HKC-18407 / 18408 / 18256 及公司... |
| 仙芝藥廠 | 3 | — | 搜尋「仙芝藥廠 香港 聖佛紅花油 官網」。結果為 tcmhongkong.com HKC-05134 / 05136 及 ecway.hk。搜尋帶到的濟生... |
| 兩儀軒藥廠有限公司 | 3 | — | 搜尋「兩儀軒藥廠有限公司 香港 三蛇膽川貝末 官網」。結果為公司查冊、黃頁電話地址，以及 tcmhongkong.com HKC-00441。coltd.... |
| 國華參茸葯行 | 3 | — | 搜尋「國華參茸葯行 香港 同元堂 喉嘶適沖劑」。結果為 tcmhongkong.com HKC-09467 / HKC-01210、ecway.hk 及中... |
| 星羣貿易公司 | 3 | — | 搜尋「星羣貿易公司 香港 前列康 双富牌 官網」。結果為 tcmhongkong.com HKC-03110 / HKC-01696、ecway.hk，以... |
| 東信貿易公司 | 3 | https://www.dongshin.com.hk/ | 搜尋「東信貿易公司 香港 達仁堂 克癀膠囊 官網」，找到 www.dongshin.com.hk。已打開首頁：公司簡介、合作商戶與新聞，產品區只有圖片，沒... |
| 榮陽堂製藥廠 | 3 | — | 搜尋「榮陽堂製藥廠 香港 榮陽堂化治丸 官網」。結果為 tcmhongkong.com HKC-03841、findmedhk.com 及公司查冊。未找到... |
| 永佳藥業有限公司 | 3 | — | 搜尋「永佳藥業有限公司 香港 邦妮 小兒感冒退熱糖漿 官網」。結果為 tcmhongkong.com HKC-18178、公司查冊及 ecway.hk。c... |
| 獅子油公司 | 3 | — | 搜尋「獅子油公司 香港 便治文獅子油 官網」。結果為公司查冊、tcmhongkong.com HKC-00233，以及屈臣氏零售頁。未找到官方網站。屈臣氏... |
| 遠大製葯廠有限公司 | 3 | — | 搜尋「遠大製葯廠有限公司 香港 鳳寶牌 健婦膠囊 官網」。結果為 tcmhongkong.com HKC-04717、公司查冊，以及內地經銷商金活 kin... |
| 香港康茂信藥業國際有限公司 | 3 | — | 搜尋「香港康茂信藥業國際有限公司 康茂信 小柴胡湯顆粒 官網」。結果為公司查冊、tcmhongkong.com HKC-18411 及 ecway.hk。... |
| 香港裕和藥業有限公司 | 3 | — | 搜尋「香港裕和藥業有限公司 婦科養坤丸 官網」。結果為 tcmhongkong.com HKC-17925、公司查冊及 ecway.hk。未找到官方網站。 |
| 齊天壽藥廠有限公司 | 3 | http://www.chaitinsow.com/ | 搜尋「齊天壽藥廠有限公司 香港 蟲草猴棗療痰素 官網」。黃頁列出 http://www.chaitinsow.com/chi/main/index.htm... |
| 元生堂有限公司 | 2 | — | 搜尋「元生堂有限公司 香港 人蔘元素粉 花旗蔘粉 官網」。結果為商號名冊、tcmhongkong.com HKC-02110，以及 cmagoods.co... |
| 博義醫藥科技有限公司 | 2 | — | Searched 博義醫藥科技有限公司 漢禧院 蛇膽咳痰清 香港 and 博義醫藥科技有限公司 漢禧院 官網. Results were ecway/dr... |
| 啟泰藥業(集團)有限公司 | 2 | http://www.kaitai-hk.com/ | Searched 啟泰藥業(集團)有限公司 啟華 回春丹鹿尾丸 官網 and 啟泰藥業 kaitai 回春丹鹿尾丸 產品. Directories lis... |
| 國際傳統醫藥養生研究院責任有限公司 | 2 | — | Searched 國際傳統醫藥養生研究院 璇玑堂 璇玑化積貼 香港 and 璇玑堂 官網 化積貼 香港. Results were tcmhongkong... |
| 大安製藥廠 | 2 | — | Searched 大安製藥廠 牛頭牌 通血丸 風痛靈 香港. Results were tcmhongkong, DH recall notices, a... |
| 弘本藥業有限公司 | 2 | — | Searched 弘本藥業有限公司 七味地黃膠囊 香港 官網. Results were registry pages and tcmhongkong/f... |
| 恒豐泰參茸行有限公司 | 2 | — | Searched 恒豐泰參茸行有限公司 美國花旗蔘粉 官網 and 恒豐泰參茸行 官網 hangfungtai. Results were registr... |
| 愛爾發(香港)生物技術股份有限公司 | 2 | — | Searched 愛爾發(香港)生物技術股份有限公司 複方阿膠補血口服液 腎保片 and 愛爾發 香港 生物技術 腎保片 官網. No HK holder... |
| 新和環球有限公司 | 2 | — | Searched 新和環球有限公司 復方紫荊消傷膏 腦脈利顆粒 香港. Results were registry, HKTDC directory, a... |
| 曼卿堂集團控股有限公司 | 2 | — | Searched 曼卿堂集團控股有限公司 養陰樂糖 胃康泰 官網. Results were registry pages and tcmhongkong... |
| 東方紅藥業有限公司 | 2 | https://www.tfh.com.hk/ | Searched 東方紅藥業有限公司 野生靈芝膠囊 香港 官網. Directories cite www.tfh.com.hk. WebFetch of... |
| 武華堂(香港)國葯有限公司 | 2 | — | Searched 武華堂(香港)國葯有限公司 益心酮滴丸 丹皮酚軟膏 and 武華堂 香港 國葯 官網 益心酮. Results were registr... |
| 滿貫環球有限公司 | 2 | https://www.tycoongroup.com.hk/zh/ | Searched 滿貫環球有限公司 疏風解毒膠囊 药信 太極牌 香港 and 滿貫集團 官網 tycoon 疏風解毒膠囊. Opened tycoongr... |
| 濟康製藥診療中心有限公司 | 2 | — | Searched 濟康製藥診療中心有限公司 五參丸 益氣解毒丸 官網. Results were registry pages and tcmhongko... |
| 燮和堂五寶散藥廠有限公司 | 2 | — | 搜尋「燮和堂五寶散藥廠有限公司 香港 五寶散 官網」。結果為公司查冊、黃頁電話，以及 tcmhongkong.com HKC-07069。companys... |
| 百昌堂 | 2 | — | 搜尋「百昌堂 香港 珠珀猴棗散 飛净正珍珠末 官網」。結果為 tcmhongkong.com HKC-00422 / HKC-00423、黃頁地址電話。黃... |
| 祥泰參茸幼藥行有限公司 | 2 | — | Searched 祥泰參茸幼藥行有限公司 寶光超微珍珠末 香港 and 寶光牌 超微珍珠末 祥泰 官網. Results were tcmhongkong... |
| 立寧有限公司 | 2 | — | 搜尋「立寧有限公司 香港 新一代 健腎補 官網」。結果為 tcmhongkong.com HKC-07126，以及裕華網店「新一代」零售系列。未找到立寧有... |
| 聯合製藥公司 | 2 | — | Searched 聯合製藥公司 岳陽樓 四藤素 香港 官網. Results were tcmhongkong, findmed, HKTDC, and ... |
| 茶藝樂園有限公司 | 2 | https://www.bestteaonline.com/ | 搜尋「茶藝樂園有限公司 香港 甘和茶 官網」。黃頁列出 www.besttea.com.hk，WebFetch 返回 500。已打開 www.bestte... |
| 靳永福藥廠有限公司 | 2 | http://www.coconuttreebrand.com/ | Searched 靳永福藥廠有限公司 椰樹牌 驅風油 香港 官網. Historical article cites http://www.coconut... |
| 香港南山藥廠有限公司 | 2 | http://nansanhk.com.hk/ | Searched 香港南山藥廠有限公司 南山牌 消彤酊 官網 and site:nansanhk.com.hk. Opened http://nansan... |
| 香港濟歲堂中藥廠有限公司 | 2 | — | Searched 香港濟歲堂中藥廠有限公司 金裝櫻花之心丹 官網 and 香港濟歲堂中藥廠 濟歲堂 強力感冒靈 官網. Results were comp... |
| 黃體超製藥廠 | 2 | — | Searched 黃體超製藥廠 瀉利丹 兒科散 香港 官網. Results were a historical-shop article, DH rec... |
| 三耳氏葯廠 | 1 | — | Searched 三耳氏葯廠 香港 官網 跌打紅藥汁 and 三耳氏 艾爾奇. Hits were registration databases, Lun... |
| 三興葯材行 | 1 | — | 搜尋「三興葯材行 香港 棧橋牌 福字阿膠 官網」。只見註冊庫、公司名錄及裕華、百子櫃等零售頁，未找到三興葯材行官方網站。 |
| 中國古方醫藥公司 | 1 | — | Searched 中國古方醫藥公司 仙草油 香港 官網. Hits were company-registry directories and regis... |
| 中國藥業(香港)有限公司 | 1 | — | Searched 中國藥業(香港)有限公司 五羊牌 跌打止痛膏 官網. Hits were registration databases and reta... |
| 中華製藥有限公司 | 1 | — | 搜尋「中華製藥有限公司 香港 中華清解口服液 官網」。只見公司註冊資料與註冊庫。chinesepharmaceuticalltd.com 為「中華藥業(國... |
| 中遠威藥業(香港)有限公司 | 1 | — | Searched 中遠威藥業(香港)有限公司 康壹 血管清 官網. Hits were HKEX prospectus PDFs, registratio... |
| 主恩中醫藥廠有限公司 | 1 | — | Searched 主恩中醫藥廠有限公司 濕疹清皮膚浸洗劑 官網. Results were registry pages, tcmhongkong, an... |
| 九龍健林堂有限公司 | 1 | http://www.kinlam.com/ | Searched 九龍健林堂有限公司 百草油 香港 官網. A company directory listed http://www.kinlam.co... |
| 何明性堂製葯廠 | 1 | — | Searched 何明性堂製葯廠 雙料紅丸 香港 官網. Results were tcmhongkong, a Taiwan wiki brand hi... |
| 保元醫藥有限公司 | 1 | — | 搜尋「保元醫藥有限公司 香港 平肝方 官網」。未找到保元醫藥官網。pharmacistsiu.com 有平肝方零售頁，屬藥房零售，不是官方來源。 |
| 凱基貿易有限公司 | 1 | — | Searched 凱基貿易有限公司 香港 漁人金絲萬應膏. Hits were tcmhongkong.com, HKTDC supplier direc... |
| 吉祥舘─鄭荃龍醫局藥廠 | 1 | — | 搜尋「吉祥舘 鄭荃龍醫局藥廠 常安堂 活絡油 香港 官網」。結果只有註冊資料庫、ecway 及地點頁，未找到吉祥舘或常安堂官方網站或授權直營網店。 |
| 天一藥廠 | 1 | — | Searched 天一藥廠 口臭丸 香港 官網. Taiwan 天一藥廠股份有限公司 site tian-i.com.tw is a different ... |
| 富逸國際貿易公司 | 1 | — | Searched 富逸國際貿易公司 行血疏風止痛膏 香港. Hits were registration databases for HKC-07868.... |
| 彤福(國際)有限公司 | 1 | — | 搜尋「彤福(國際)有限公司 香港 向日葵 必絡通 官網」。只見公司註冊資料與註冊庫，未找到彤福或向日葵官方網站。 |
| 德勝行有限公司 | 1 | — | 搜尋「德勝行有限公司 香港 東阿 龍標 福字阿膠 官網」。只見貿發網名錄、東方日報報道及註冊庫，報道稱各大連鎖店及藥房有售，未找到德勝行官方網站或授權直營網店。 |
| 惠輝貿易公司 | 1 | — | 搜尋「惠輝貿易公司 華賽士 當紅傷痛靈 香港 官網」。結果只有註冊資料庫與 ecway，未找到惠輝貿易公司或華賽士官網。 |
| 晉良藥材有限公司 | 1 | https://www.vita-tcm.com/ | 搜尋「晉良藥材有限公司 香港 晉傑大藥堂 晉傑藥堂鎮痛貼 官網」。打開 vita-tcm.com，內容是晉傑中醫診所介紹與門診資訊，沒有晉傑藥堂鎮痛貼產品... |
| 朝鮮萬景石岩藥制 | 1 | — | 搜尋「朝鮮萬景石岩藥制 耀華氏 施德之濟眾水 香港 官網」及「朝鮮萬景石岩藥制 施德之濟眾水 HKC-18143」。未找到該持有人官方網站。公開註冊頁現列... |
| 李熊記有限公司 | 1 | — | Searched 李熊記有限公司 仙方養命飲 香港 官網. Hits were HKTB company directory, company-regis... |
| 杏林資訊 | 1 | https://www.healthytech.com.hk/ | Searched 杏林資訊 金牌生命壹號 香港 官網. A directory listed https://www.healthytech.com.hk... |
| 東領實業股份有限公司 | 1 | — | Searched 東領實業股份有限公司 育如 燒燙寧 香港 官網. Results were registry, tcmhongkong, and Tai... |
| 梁俊偉藥廠 | 1 | — | Searched 梁俊偉藥廠 八仙油 香港 官網. Hits were registration databases and mainland biogr... |
| 永生醫藥有限公司 | 1 | — | Searched 永生醫藥有限公司 冼天生跌打油 香港 官網. Hits were registration databases and a direct... |
| 浙江天皇藥業(香港)有限公司 | 1 | https://www.lizuan.com.hk/ | 搜尋「浙江天皇藥業(香港)有限公司 立鑽 鐵皮楓斗顆粒 官網」，搜尋摘要曾顯示 lizuan.com.hk 產品頁及 HKC-16115。WebFetch... |
| 源吉林有限公司 | 1 | — | 未找到官方產品網站。 |
| 澤思赫健康有限公司 | 1 | — | 搜尋「澤思赫健康有限公司 香港 知樂膠囊 官網」及「Thisherb 知樂膠囊」。只見公司註冊、中藥商牌照與註冊庫，未找到官方網站或產品目錄。 |
| 無限能漢方藥業有限公司 | 1 | — | Searched 無限能漢方藥業有限公司 女金膠囊 香港 and 無限能漢方藥業 Naturone 香港 官網. Hits were company-re... |
| 環基有限公司 | 1 | — | 搜尋「環基有限公司 香港 心腦舒通膠囊 官網」。未找到環基有限公司官網。吉林敖東 jlaod.com 有同名產品，但是內地生產商網站，不是香港持有人官網。 |
| 益朗堂醫藥有限公司 | 1 | — | 搜尋「益朗堂醫藥有限公司 香港 安宮牛黃丸 官網」。只見公司註冊資料與註冊庫，未找到益朗堂官方網站。 |
| 福星藥廠 | 1 | — | Searched 福星藥廠 香港 官網 白金油. Hits were tcmhongkong.com, yellow-pages yp.com.hk, r... |
| 維和(香港)私人有限公司 | 1 | — | 搜尋「維和(香港)私人有限公司 狮诚 活絡油 香港 官網」。只見公司註冊資料與註冊庫，未找到官方網站。 |
| 翔龍藥業(遠東)有限公司 | 1 | — | 搜尋「翔龍藥業(遠東)有限公司 香港 麝香鎮痛膏 官網」。只見公司註冊資料、註冊庫及 dimdong 零售頁，未找到翔龍藥業官方網站。 |
| 興利貿易發展有限公司 | 1 | — | Searched 興利貿易發展有限公司 青草商標 青草油 香港 官網. Results were tcmhongkong, registry, yello... |
| 華旉元醫藥(香港)有限公司 | 1 | — | 搜尋「華旉元醫藥(香港)有限公司 雙柏祛瘀止痛貼膏 官網」。只見公司註冊資料與註冊庫，未找到官方網站。 |
| 譚金製藥廠 (譚金醫藥局經營) | 1 | — | 搜尋「譚金製藥廠 譚金醫藥局 譚金通脈萬應油 香港 官網」。只見老舖記錄、註冊庫及龍豐等藥房頁，未找到譚金製藥廠官方網站。 |
| 豐榮生物科技(香港)有限公司 | 1 | — | 搜尋「豐榮生物科技(香港)有限公司 龜甲膠 官網」。只見公司註冊資料與註冊庫。東阿阿膠相關網店屬另一品牌，不能當作豐榮官方來源。 |
| 邦澤醫藥（香港）有限公司 | 1 | — | 搜尋「邦澤醫藥（香港）有限公司 苗元堂 元陽膠囊 官網」。只見公司註冊與註冊庫。bangze.rx-bio.com WebFetch 逾時，搜尋摘要只有重... |
| 鄭傳勳跌打醫舘 | 1 | https://wingtsunchengchuenfun.com/ | Searched 鄭傳勳跌打醫舘 詠春跌打藥酒 香港 官網. Opened https://wingtsunchengchuenfun.com/. Sit... |
| 金星藥行 | 1 | http://www.kamsingco.com.hk | 搜尋「金星藥行 香港 猛獅王 正庄獅子油 官網」。黃頁列出網址 kamsingco.com.hk。打開該站，只有公司簡介、地址與電話，專營急救箱及外用消毒... |
| 金盾藥業(香港)有限公司 | 1 | — | Searched 金盾藥業(香港)有限公司 葛根湯顆粒 官網. Hits were company-registry directories, tcmho... |
| 隆江國際有限公司 | 1 | http://www.rentong.com/ | Searched 隆江國際有限公司 健兒清解液 香港 官網. A data site associated www.rentong.com with 隆江... |
| 雙霖有限公司 | 1 | http://www.taiyuentong.com.hk/ | 搜尋「雙霖有限公司 香港 大員堂 跌打鎮痛貼 官網」。2018年網誌列出官網 taiyuentong.com.hk。WebFetch 先後見 503 及 ... |
| 香港仁芬藥行 | 1 | — | Searched 香港仁芬藥行 許仁補腎丸 官網. Hits were tcmhongkong.com, ecway.hk, Lung Fung, hal... |
| 香港同和堂藥業有限公司 | 1 | — | 搜尋「香港同和堂藥業有限公司 同序堂 蒲地藍消焱口服液 官網」。只見註冊庫。另有已解散的「香港同和堂藥業股份有限公司」，不是同一可核對官網。未找到同序堂或... |
| 香港太和堂吳振武中醫藥研究所暨診療中心 | 1 | — | Searched 香港太和堂吳振武中醫藥研究所 複方紅景天膠囊 官網. Hits were tcmhongkong.com and HKTDC direc... |
| 香港威靈仙製藥廠有限公司 | 1 | — | Searched 香港威靈仙製藥廠有限公司 雞公蛇 跌打蛇胆膏 官網. Hits were company-registry directories, t... |
| 香港容安堂製藥廠 | 1 | — | 搜尋「香港容安堂製藥廠 靈仙油 官網」。未找到容安堂官方網站。hknno.com 零售頁寫香港容安堂製藥廠及 HKC-18147，屬零售商，不是官方來源。 |
| 香港福泰藥業有限公司 | 1 | — | Searched 香港福泰藥業有限公司 諾健糖 有時力 官網 and 諾健糖 有時力 香港 福泰. Hits were company-registry ... |
| 香港福膠製藥廠有限公司 | 1 | — | Searched 香港福膠製藥廠有限公司 益肝草 官網. Hits were registration databases, company-regist... |

## 需要人工審查持有人

共 106 個。

| 持有人 | 產品數 | 網址 | 備註 |
|--------|--------|------|------|
| 華星製藥有限公司 | 335 | https://zh.wahsing.hk/product | 華星官網可打開，但公開頁以類別介紹為主，未見完整產品詳情目錄。 |
| 歐化藥業(香港)有限公司 | 287 | https://www.eaglemedicatedoil.com.hk/ | 飛鷹／唐太宗品牌站可打開，但歐化名下大量其他商標未在官網列出。 |
| 景豐香港貿易有限公司 | 137 | http://www.gainful.hk/ | 公司簡介頁可打開，沒有中成藥產品目錄。 |
| 東方國際保健品有限公司 | 114 | https://www.oihpcl.com/ | 公司網站可打開，品牌介紹多、產品詳情少。 |
| 泉昌有限公司 | 99 | https://www.chuanchiong.com.hk/ | 代理商官網存在，本次產品頁讀取逾時。 |
| 華順藥業有限公司 | 66 | http://www.wahshunhk.com/ | 官網有產品目錄，與部分註冊樣本未能直接對上。 |
| 北京同仁堂香港藥業管理有限公司 | 59 | http://tongrentang.com.hk/ | 官網可打開，列出中成藥名稱，缺少逐條詳情頁。 |
| 瑞士綠寶大藥廠有限公司 | 51 | https://www.thshkshop.com/ | 製造商官網為 OEM 介紹；目經產品頁在正神水網店，可讀到 HKC-12333。 |
| 星加坡南洋製藥廠有限公司 | 36 | https://www.sgnanyangmed.com/ | 製造商官網有產品，與部分香港註冊樣本未能直接對上。 |
| 仙然康寶發展有限公司 | 35 | https://www.naturalhk.com/shop/ | 官網存在，樣本註冊產品未能在本次頁面核對。 |
| 健臨製藥廠有限公司 | 35 | http://www.kinlam.com/ | 健臨官網有產品頁，與部分註冊樣本未能直接對上。 |
| 佛慈葯廠有限公司 | 32 | https://www.kingworld.com.hk/zh-hant/products/foci/ | 金活產品頁本次 403。 |
| 科達藥業有限公司 | 31 | https://www.pharmtech.com.hk/ | 科達官網為包裝／代工介紹，農本方商標產品未在該站列出。 |
| 古林堂藥廠 (大宏貿易有限公司經營) | 27 | https://www.fungwah.com.hk/ | 豐華／古林堂網站有產品系列，公開頁未穩定對上全部註冊樣本。 |
| 中國中藥有限公司 | 24 | https://www.tianjiang.com/ | 內地天江網站不能直接當作香港註冊產品目錄。 |
| 京都養生堂製藥廠有限公司 | 15 | http://www.hkjdyst.com/ | 官網有產品中心，樣本未能全部對上。 |
| 華達藥業有限公司 | 13 | https://www.wahtat-hk.com/ | 華達網站有部分產品頁。 |
| 豐華(香港)公司 (大宏貿易有限公司經營) | 13 | https://www.fungwah.com.hk/ | 代理商網站有雲南白藥等產品系列，持有人與品牌關係需人工核對。 |
| 奧斯佳(國際)藥業有限公司 | 12 | https://oscar-medical.com/ | 官網有產品展示，註冊中成藥樣本未能全部對上。 |
| 萊特維健藥廠有限公司 | 11 | https://www.wrightlifeshop.com/ | 網店以保健品為主，註冊中成藥樣本未對上。 |
| 仁泰葯業有限公司 | 10 | https://www.chinayulin.com/ | 內地玉林產品頁可打開，香港持有人與包裝需人工核對。 |
| 華聲醫藥(香港)有限公司 | 10 | https://hk.baofuling.com/ | 產品頁可打開，北京寶樹堂與香港持有人關係需人工確認。 |
| 澳美製藥（中藥）有限公司 | 9 | https://www.brightfuture.com.hk/html/product.php?lang=tc | 已用瀏覽器打開澳美產品頁。頁面只寫藥品、健康產品、中成藥及品牌力量，沒有胃舒寧顆粒、夏桑菊顆粒、正紅花油等註冊中成藥目錄或詳情頁。聯絡頁列出澳美製藥（中藥... |
| 惠華藥業 | 7 | https://feifah.com/ | 新加坡惠華官網有產品，香港包裝需人工核對。 |
| 揚子江(香港)有限公司 | 7 | https://www.yangzijiang.com/ | 內地集團產品頁有胃蘇顆粒，香港商標護佑需人工確認。 |
| 正官庄六年根商業(上海)有限公司 | 7 | https://www.jungkwanjanghk.com/ | 香港網店可打開，持有人與網店經營者不完全一致。 |
| 無限極(香港)有限公司 | 6 | https://infinitus.com.hk/ | 官網以保健品為主，註冊中成藥未在本次頁面逐條核對。 |
| 香港馬世良堂製藥有限公司 | 6 | https://masaileungtong.hk/ | 官網首頁可打開，產品概覽頁本次 404。 |
| 馮滿記藥業有限公司 | 6 | https://fungmoonkee.com/ | 官網只有介紹，沒有產品頁。 |
| WOMELIS COMPANY (德麗寶藥業有限公司經營) | 5 | https://www.bioslim.com.hk/ | 保秀麗產品頁可打開，網店經營者與持有人關係需人工確認。 |
| 鳳凰藥業集團香港有限公司 | 5 | https://www.fohow.com/ | 集團網站可打開，香港註冊樣本未對上。 |
| 中國醫館 | 4 | https://herbalgy.com/ | 搜尋「中國醫館 香港 藏紅寧藥貼 官網」。找到診所站 ectouch.com.hk（中醫服務介紹）及健絡通網店 herbalgy.com。已打開 herb... |
| 二天堂有限公司 | 4 | http://www.yeetintong.com.hk/ | 官網可打開，產品頁內容不完整。 |
| 創生興業有限公司 | 4 | https://www.hairagain.com.hk/ | 搜尋「創生興業有限公司 髮再生 香港 官網」，找到 www.hairagain.com.hk。香港品牌發展局列明公司為創生興業有限公司。已打開首頁：主要為... |
| 安康國際股份(香港)有限公司 | 4 | http://www.ganopoly.com.cn/ | 搜尋「安康國際股份(香港)有限公司 甘諾寶力 官網」。找到安發國際 ganopoly.com.cn / ganopoly.com，以及新聞稿寫明安康國際股... |
| 宏濟堂(香港)有限公司 | 4 | https://www.hjt.cn/ | 搜尋「宏濟堂(香港)有限公司 官網 安宮牛黃丸」。未找到香港公司獨立官網。母公司站 www.hjt.cn 可打開，首頁提到安宮牛黃丸、前列欣膠囊、阿膠。已... |
| 東寶堂控股有限公司 | 4 | https://www.tungbaotong.com/ | 搜尋「東寶堂控股有限公司 香港 香雪 橘紅痰咳液 官網」，找到 www.tungbaotong.com。已打開橘紅痰咳液、生髮首烏片、痛必治產品頁。關於我... |
| 梁介福(斧標)藥業有限公司 | 4 | https://axebrand.com.sg/ | 新加坡品牌站有斧標驅風油頁，香港持有人與包裝需人工核對。 |
| 漳龍實業有限公司 | 4 | https://pzh.com.hk/ | 片仔癀香港代理站可打開，持有人漳龍與代理關係需人工確認。 |
| 百順藥業有限公司 | 4 | http://www.baishunyaoye.com/ | 搜尋「百順藥業有限公司 香港 牛黃痔清栓 官網」。未找到香港持有人官網。搜尋提到四川百順藥業 scbsyy.com / baishunyaoye.com。... |
| 盈弘健康食品有限公司 | 4 | https://www.luckybao.com.hk/ | 搜尋「盈弘健康食品有限公司 運通補 香港 官網」，找到 www.luckybao.com.hk。搜尋摘要顯示首頁寫明盈弘健康食品有限公司，並列運通補、感冒... |
| 益安有限公司 | 4 | https://www.hkyian.com/ | 搜尋「益安有限公司 香港 益安寧丸 官網」。找到同溢堂藥業 hkyian.com 及 yianning.com 聲明頁。已打開 hkyian.com：展示... |
| 中智藥業香港有限公司 | 3 | http://cjh.com.hk/ | 搜尋「中智藥業香港有限公司 官網 石岐外感顆粒」。找到香港站 cjh.com.hk 及集團站 zeus.cn。已打開 cjh.com.hk 聯絡頁：寫明中... |
| 廣藥白雲山香港有限公司 | 3 | https://www.gybys.com.cn/products/productCenter/127 | 搜尋「廣藥白雲山香港有限公司 官網 板藍根顆粒 HKC」。未找到香港公司獨立官網。已打開母公司 gybys.com.cn 板藍根顆粒詳情：品名可對上，但規... |
| 捷成藥業(香港)有限公司 | 3 | https://www.tongtaichung.com.hk/ | 唐太宗品牌站可打開。 |
| 盛大醫藥有限公司 | 3 | https://shingtaiginseng.com.hk/goldengourd.html | 搜尋「盛大醫藥有限公司 金葫蘆 香港 揮淨珍珠末 官網」。找到盛大參行 shingtaiginseng.com.hk。已打開金葫蘆系列頁：列出八寶清心散、... |
| 盟邦藥業有限公司 | 3 | https://xzyy.cn/index.html | 搜尋「盟邦藥業有限公司 香港 諾迪康膠囊 官網」。未找到盟邦官網。找到西藏諾迪康藥業 xzyy.cn。已打開該站：有諾迪康膠囊介紹，屬內地生產商，未見香港... |
| 香港同濟德珍堂藥業有限公司 | 3 | — | 搜尋「香港同濟德珍堂藥業有限公司 星嘜驅風油 官網」及「香港同濟德珍堂藥業 德珍堂 寶劍牌破痛油 V-4薄荷膏」。公司查冊顯示該公司仍註冊，前稱同濟葯業(... |
| 香港李萬山葯廠有限公司 | 3 | https://leebuansoa.com/ | 泰國製造商產品頁可打開，香港持有人與包裝需人工核對。 |
| 黃氏國際藥業有限公司 | 3 | https://herbalgy.com/ | 搜尋「黃氏國際藥業有限公司 健絡通 官網」。找到 wongs.com.cn 及 herbalgy.com。已打開 wongs.com.cn：產品中心有健絡... |
| 中健國際集團有限公司 | 2 | http://zhongjian.5dgz.com/ | Searched 中健國際集團有限公司 國珍 松花粉 香港 官網. Opened zhongjian.5dgz.com: company profile ... |
| 中國製藥(香港)股份有限公司 | 2 | https://www.cpcpharm.com/ | Searched 中國製藥(香港)股份有限公司 健身養生丸 新方辣椒膏膠布 and 中國製藥(香港)股份有限公司 官網. Opened cpcpharm.... |
| 中玉(香港)貿易公司 (現代中醫葯企業經營) | 2 | https://www.linheng.com.cn/cpxq_02.php | Searched 中玉(香港)貿易公司 現代中醫葯 胰康靈沖劑 林恆 螺旋藻. No HK holder site found. Mainland 海南林... |
| 中科健康國際(香港)有限公司 | 2 | https://www.zhongke.com.hk/ | Searched 中科健康國際(香港)有限公司 中科靈芝胞子膠囊 官網 and 中科靈芝孢子膠囊 HKC-01213. Opened zhongke.co... |
| 力達藥業有限公司 | 2 | http://www.leepharmgroup.com/products.php | 搜尋「力達藥業有限公司 香港 雙喜牌日本之心丹 官網」，找到 www.leepharmgroup.com。搜尋摘要產品介紹頁列出中成藥：雙喜牌日本之心丹、... |
| 和治漢方藥業有限公司 | 2 | http://www.tjhezhijituan.com/ | Searched 和治漢方藥業有限公司 葛根湯顆粒 蘇合香丸 香港 官網 and 和治 蘇合香丸 HKC-18777 官網. Opened tjhezhi... |
| 善億堂藥廠有限公司 | 2 | https://www.millionkindgroup.com/category/all-products | Searched 善億堂藥廠有限公司 乾隆 驅風油 香港 官網 and 善億堂 881活絡油 HKC-09898. Opened millionkindg... |
| 天大藥業(香港)有限公司 | 2 | https://www.tiandapharma.com/tc/bus_productList.php | Searched 天大藥業(香港)有限公司 益安口服液 官網 and 天大藥業 脂康顆粒 香港 HKC-07403. Opened tiandapharm... |
| 德麗寶藥業有限公司 | 2 | https://www.bioslim.com.hk/ | 保秀麗產品頁可打開，經營者關係需人工確認。 |
| 承諾國際有限公司 | 2 | https://silroc.com.hk/about-silroc-international/ | Searched 承諾國際有限公司 以嶺 前列寧膠囊 糖樂寧顆粒 香港 and 承諾國際 silroc 糖樂寧顆粒 前列寧. Opened silroc.... |
| 東阿阿膠國際有限公司 | 2 | https://dongeejiaohk.store/ | 香港授權網店可打開，持有人與網店經營者需人工確認。 |
| 美得集團有限公司 | 2 | https://taitongah.com.sg/zh/%e9%9d%92%e8%8d%89%e6%b2%b9/ | Searched 美得集團有限公司 雙蝦標 青草油 香港 官網. No HK holder site found. Opened Singapore ma... |
| 葵花醫藥集團(香港)有限公司 | 2 | https://kuihuayaoye.com/ | Searched 葵花醫藥集團(香港)有限公司 小兒肺熱咳喘口服液 官網 and site:kuihuayaoye.com 护肝片. Opened kui... |
| 香港四時春製藥廠有限公司 | 2 | https://www.royalmedic.com.hk/zh-hk/product/BestSellers/hero_Cs4 | Searched 香港四時春製藥廠有限公司 御藥堂 蟲草菌絲體 官網. Opened Royal Medic product page for 培植蟲草菌... |
| 香港安納聯合制葯有限公司 | 2 | https://www.lys.cn/ | Searched 香港安納聯合制葯有限公司 雷氏 六神丸 天壇牌 官網 and 香港安納聯合制葯有限公司 官網 Honour Drug. No holde... |
| 香港張仲景集團有限公司 | 2 | https://cn.zzjint.com/cpzx_details/15.html | Searched 香港張仲景集團有限公司 仲景 六味地黃丸 濃縮丸 官網. Opened zzjint.com product page for 六味地黃... |
| 麒麟藥業(香港)有限公司 | 2 | http://www.tatonline.net/ | Searched 麒麟藥業(香港)有限公司 太安堂 麒麟丸 官網. SZSE annual report identifies 麒麟药业（香港）有限公司 ... |
| 中國麥迪舜醫療集團有限公司 | 1 | https://www.juxiechang.com/jhqg | 搜尋「中國麥迪舜醫療集團有限公司 聚協昌 金花清感顆粒 香港 官網」。持有人無獨立官網。生產商聚協昌 juxiechang.com 的 WebFetch ... |
| 中華御醫堂養生文化研究院有限公司 | 1 | http://www.health-master.com.hk/index_topic.php?did=95700&didpath=%2F99536%2F95700 | Searched 中華御醫堂養生文化研究院有限公司 香港 冬蟲夏草口服液. No holder-owned site found. Opened dist... |
| 何熙明藥廠 | 1 | https://www.hkmedgd.com/ | Searched 何熙明藥廠 萬景石岩 安宮牛黃丸 香港 官網 and 何熙明藥廠 港藥集團. Opened https://www.careumed.c... |
| 北京同仁堂神草藥業(香港)國際有限公司 | 1 | https://cm.tongrentang.com/menu320/detail/249.html | 搜尋「北京同仁堂神草藥業(香港)國際有限公司 活絡油 官網」。打開北京同仁堂國藥有限公司網站產品頁，標題為「活絡油 (神草藥業)」，規格每瓶50ml，成分... |
| 和黃醫藥營養科學有限公司 | 1 | http://www.813zy.com/index.php?ac=article&at=read&did=25965 | 搜尋「和黃醫藥營養科學有限公司 香港 白云山 板藍根顆粒 官網」。香港持有人無獨立官網。打開白雲山和黃 813zy.com 產品頁，見板藍根顆粒，批准文號... |
| 嘉應國際集團有限公司 | 1 | https://www.gdjyzy.com.cn/ | Searched 嘉應國際集團有限公司 嘉應牌 雙料喉風散 官網 and 嘉應牌雙料喉風散 HKC-00424 註冊持有人. Opened gdjyzy.... |
| 大中華生命科技集團有限公司 | 1 | http://www.pricelesshealth.cn/ | 搜尋「大中華生命科技集團有限公司 金不換 血塞通滴丸 香港 官網」。持有人無獨立官網。打開雲南金不換 pricelesshealth.cn 首頁，品牌產品... |
| 大昌華嘉香港有限公司 | 1 | https://eaglebrand.com.sg/product/medicated-oil/ | Searched 大昌華嘉香港有限公司 鷹標德國風油精 官網 and Eagle Brand medicated oil official site. O... |
| 大東亞(香港)有限公司 | 1 | https://taitongah.com.sg/tw/%e9%9d%92%e8%8d%89%e6%b2%b9/ | 搜尋「大東亞(香港)有限公司 雙蝦標 青草油 官網」。香港公司無獨立官網。打開新加坡大東亞 taitongah.com.sg 產品頁，見雙蝦標青草油，包裝... |
| 天晟泰豐控股(中國)有限公司 | 1 | https://taifeng.co/jyw | 搜尋「天晟泰豐控股(中國)有限公司 康祺 解郁丸 香港 官網」。持有人無獨立官網。打開泰丰集团 taifeng.co 解郁丸頁，見解郁丸（商品名：康祺），... |
| 天誠實業有限公司 | 1 | https://www.joincare.com/product/28.html | 搜尋「天誠實業有限公司 香港 鷹牌 花旗參沖劑 官網」。天誠實業無獨立官網。打開健康元 joincare.com 產品頁，見「鹰牌花旗参茶（20包普通装）... |
| 太太藥業(香港)有限公司 | 1 | https://www.joincare.com/ | Searched 太太藥業(香港)有限公司 正源丹 人參敗毒膠囊 官網. No HK holder site found. Search pointed ... |
| 安凱實業有限公司 | 1 | https://www.hairagain.com.hk/ | Searched 安凱實業有限公司 西帕 複方斯亞旦生髮酊 香港 官網 and 髮再生 安凱實業 西帕. Opened https://www.haira... |
| 德信國際網絡有限公司 | 1 | https://www.dxn2uasia.com/product/?lang=en | Searched 德信國際網絡有限公司 香港 官網 靈芝 HKC-01867 and DXN Reishi Gano HKC-01867. Opened ... |
| 日本健代營養研究開發有限公司 | 1 | https://www.nipponkendai.com/html/l_117643_2_/meshima-reishi-ue1.html?lang_id=2 | 搜尋「日本健代營養研究開發有限公司 香港 立派桑黃霊芝 官網」。WebFetch 產品頁逾時；改用瀏覽器打開 nipponkendai.com 產品頁，見... |
| 明華公司 | 1 | https://mingwahshop.com/product/%e9%9b%b7%e6%b0%8f%e5%85%ad%e7%a5%9e%e4%b8%b8/ | 搜尋「明華公司 香港 雷氏 六神丸 官網」。打開官方網購店 mingwahshop.com 產品頁，見雷氏六神丸、10粒×10瓶，與註冊包裝相符。頁面寫中... |
| 昭襄行 | 1 | https://www.hnpoly.com/ExclusiveFeaturedProducts/index.aspx | 搜尋「昭襄行 香港 芙原 積雪苷片 官網」。未找到昭襄行官方網站。海南普利製藥 hnpoly.com 產品列表有積雪苷片，新聞稱該產品在香港獲批。列表頁無... |
| 朗致藥業(香港)有限公司 | 1 | https://www.lonch.com.cn/ | 搜尋「朗致藥業(香港)有限公司 枳朮寬中膠囊 官網」。打開朗致集團 lonch.com.cn，頁面屬集團介紹，提到枳术宽中胶囊及成員企業朗致药业(香港)有... |
| 杏林居有限公司 | 1 | https://www.hyy.com.hk/zh/pages/copy-of-product-ginzen%E2%84%A2-1 | 搜尋「杏林居有限公司 香港 杏林堂 西洋參膠囊 官網」。打開 hyy.com.hk 產品目錄及 GinZEN 頁，見「杏林堂西洋參膠囊」、50粒、西洋參，... |
| 永昌泰參茸行有限公司 | 1 | https://www.wongcheungwah.com/ | Searched 永昌泰參茸行有限公司 黃祥華如意油 香港 官網 and 黃祥華如意油 吉祥牌 永昌泰. Found 黃祥華 sites https://... |
| 沃華醫藥國際有限公司 | 1 | https://www.wohua.cn/index.php?a=lists&c=index&catid=53&m=content | 搜尋「沃華醫藥國際有限公司 香港 心可舒片 官網」。香港持有人無獨立官網。打開內地沃華 wohua.cn 心可舒片產品頁，見心可舒片、國藥准字Z37020... |
| 津藥達仁堂香港發展有限公司 | 1 | https://www.darentang.com.cn/zhcn/product/detail/75.html | 搜尋「津藥達仁堂香港發展有限公司 達仁堂安宮牛黃丸 官網」。香港持有人無獨立官網。打開達仁堂製藥廠產品頁，見安宫牛黄丸，每丸3克，並列多種包裝。香港註冊名... |
| 海天堂製藥有限公司 | 1 | http://www.hoitintong.com.hk/ | 官網以龜苓膏食品為主，中成藥感冒茶頁可讀到 HKC-17678。 |
| 海山行藥業有限公司 | 1 | http://www.hysan-pharm.com/ | Searched 海山行藥業有限公司 康補止痛摩擦膏 香港 官網 and 海山 康補止痛摩擦膏 hysan-pharm. Opened http://ww... |
| 濟眾堂 | 1 | https://www.hungwin.hk/chichuntang | Searched 濟眾堂 古家輝 艾油 香港 官網. Opened https://www.hungwin.hk/chichuntang. Hung Wi... |
| 盧榮初，盧文揚中藥製藥廠 (祺利國際有限公司經營) | 1 | https://www.medicatedoil.com.hk/ | Searched 盧榮初止痛油 祺利國際 香港 官網. Opened https://www.medicatedoil.com.hk/. Site pre... |
| 福林堂(香港)有限公司 | 1 | https://www.buchang.com/products/%E5%AE%A3%E8%82%BA%E8%B4%A5%E6%AF%92%E9%A2%97%E7%B2%92/ | 搜尋「福林堂(香港)有限公司 宣肺敗毒顆粒 官網」。fulintang.com WebFetch 兩次逾時。打開步長製藥產品頁，見宣肺败毒颗粒，每盒2袋、... |
| 福森藥業有限公司 | 1 | http://ft.fusenpharma.com/product/1.html | Searched 福森藥業有限公司 雙黃連口服液 香港 官網. Opened mainland product page http://ft.fusenp... |
| 美寶集團(香港)有限公司 | 1 | https://www.mebo.com/detail/goods/id/254/aid/1277.html | 搜尋「美寶集團(香港)有限公司 美寶牌胃腸膠囊 官網」。打開內地美寶集團 mebo.com 產品頁，見「美宝胃肠胶囊」，標為保健食品，配料芝麻油、蜂蠟、黃... |
| 良友藥業有限公司 | 1 | http://www.xingqun.com.cn/product.html | Searched 良友藥業有限公司 夏桑菊沖劑 群星 香港 官網. No 良友 official site found. Manufacturer new... |
| 草姬國際有限公司 | 1 | https://herbs.hk/herbs-cordyceps-mycelia-cs-4 | Searched 草姬國際有限公司 香港 官網 蟲草菌絲體. Opened https://herbs.hk/herbs-cordyceps-myceli... |
| 蔘源貿易有限公司 | 1 | https://ginseng.hk/product/best-ginseng-premium-powder-150g/ | 搜尋「蔘源貿易有限公司 香港 蔘龍人蔘粉 官網」。搜尋摘要顯示 ginseng.hk 產品頁寫明香港中成藥註冊編號 HKC-16355、證明書持有人蔘源貿... |
| 蘇可安藥業(香港)有限公司 | 1 | https://sukean.com/product_info.php?id=54 | 搜尋「蘇可安藥業(香港)有限公司 可安 寬胸氣霧劑 官網」。香港公司無獨立官網。打開浙江蘇可安 sukean.com 產品頁，見可安®宽胸气雾剂，成分與規... |
| 金日投資集團有限公司 | 1 | https://jinri.com.cn/ | Searched 金日投資集團有限公司 心源素膠囊 香港 官網 and 金日 心源素膠囊 官網. Opened https://jinri.com.cn/... |
| 雲白香港有限公司 | 1 | https://www.yunnanbaiyao.com.cn/view/ynbyPc/1/76/view/3508.html | 搜尋「雲白香港有限公司 氣血康口服液 官網」。持有人無獨立官網。打開雲南白藥產品頁，見气血康口服液，但內容很少，無 HKC-18852。雲南白藥新聞寫香港... |
| 香港百藥祖醫藥有限公司 | 1 | — | Searched 香港百藥祖醫藥有限公司 健腎王 官網 and 香港百藥祖 健腎王 HKC-10732. Company-registry pages e... |
| 香港紫荊醫藥科技有限公司 | 1 | http://www.huachun.com.cn/Item/2217.aspx | 搜尋「香港紫荊醫藥科技有限公司 太子神悅 參葛補腎膠囊 官網」。持有人無獨立官網。打開華春集團新聞頁，寫參葛補腎膠囊獲香港註冊 HKC-18856，但這是... |
| 香港遠至藥業有限公司 | 1 | http://www.beilu.com.cn/index/product/productDetail/id/2.html | 搜尋「香港遠至藥業有限公司 玖卫 安神助眠沖劑 官網」。持有人無獨立官網。北陸藥業公告寫香港註冊名為安神助眠冲剂【玖卫】、HKC-18750，對應內地九味... |
| 香雪集團(香港)有限公司 | 1 | https://www.xphcn.com/about/list_18.aspx?lcid=4 | 搜尋「香雪集團(香港)有限公司 香雪口服液 官網」。香港持有人無獨立官網；母公司廣州香雪製藥官網 xphcn.com 的 WebFetch 兩次逾時，瀏覽... |

## 無商標產品

共 1435 條，分屬 131 個持有人。按持有人官網狀態歸類。

| 持有人 | 產品數 | 狀態 | 網址 |
|--------|--------|------|------|
| 星洲藥業 | 328 | 可用 | https://singaporemedicine.com.hk/ |
| 浦泰有限公司 | 169 | 不可用 | — |
| 康溢醫藥有限公司 | 136 | 可用 | https://canhealth-pharm.com/products.html |
| 鴻運貿易(國際)有限公司 | 76 | 可用 | https://hungwin.hk/ |
| 陳日興制葯廠 | 73 | 不可用 | — |
| 美利加藥廠有限公司 | 57 | 可用 | http://shop.merika.com.hk/ |
| 香港濟眾堂中藥廠 (鴻運貿易(國際)有限公司經營) | 42 | 可用 | https://hungwin.hk/ |
| 香港回春堂中藥廠 (美國草藥研究有限公司經營) | 32 | 可用 | https://www.hkhuichuntang.com/ |
| 歐化藥業(香港)有限公司 | 26 | 需要人工審查 | https://www.eaglemedicatedoil.com.hk/ |
| 香港千草堂中藥廠 (香港千草堂醫藥有限公司經營) | 19 | 可用 | https://www.hkcct.com.hk/ |
| 滙信貿易公司 | 16 | 不可用 | — |
| 香港忠信製藥廠 | 15 | 不可用 | https://www.hkchungshun.com/ |
| 李衆勝堂(集團)有限公司 | 13 | 可用 | https://pochaipills.com/ |
| 彭壽堂(香港)有限公司 | 13 | 不可用 | — |
| 香港長春堂藥圃製藥廠 | 12 | 不可用 | — |
| 淮安田七有限公司 | 12 | 不可用 | — |
| 香港生物科技研究院有限公司 | 12 | 可用 | https://www.nutrigreen.com/ |
| 科達藥業有限公司 | 12 | 需要人工審查 | https://www.pharmtech.com.hk/ |
| 何知我製藥廠 (鼎發貿易有限公司經營) | 11 | 不可用 | — |
| 廣州康和藥業(香港)有限公司 | 11 | 不可用 | — |
| 中日飛達聯合有限公司 | 10 | 不可用 | — |
| 香港同康葯業有限公司 | 10 | 不可用 | — |
| 永明公司 (永盛國際企業有限公司經營) | 10 | 可用 | https://www.wmm.com.hk/products |
| 維特健靈大藥廠 | 10 | 可用 | https://www.vitagreen.com/ |
| 仙然康寶發展有限公司 | 10 | 需要人工審查 | https://www.naturalhk.com/shop/ |
| 天利藥業國際有限公司 | 10 | 不可用 | — |
| 養吾堂藥廠有限公司 | 9 | 不可用 | — |
| 健絡通藥業有限公司 | 9 | 可用 | https://herbalgy.com/ |
| 黃立光葯業有限公司 | 9 | 不可用 | — |
| 佛教華夏中醫學院有限公司 | 9 | 不可用 | https://vassarcmc.net/ |
| 香港漢草堂中藥有限公司 | 8 | 不可用 | — |
| 華安藥行 | 8 | 不可用 | — |
| 太和堂製藥(香港)有限公司 | 8 | 可用 | https://www.hinsang.com.hk/ |
| 潮發貿易有限公司 | 7 | 不可用 | — |
| 永安藥品貿易有限公司 | 7 | 不可用 | — |
| 和興白花油藥廠有限公司 | 7 | 可用 | https://www.whiteflower.com/ |
| 瑞士綠寶大藥廠有限公司 | 7 | 需要人工審查 | https://www.thshkshop.com/ |
| 香港同德堂有限公司 | 6 | 不可用 | — |
| 澳美製藥（中藥）有限公司 | 6 | 需要人工審查 | https://www.brightfuture.com.hk/html/product.php?lang=tc |
| 北京製藥廠 (聯益葯業有限公司經營) | 6 | 可用 | https://lypmedicine.com/shop/ |
| 李論博士製藥有限公司 | 6 | 不可用 | — |
| 自力製藥廠 | 6 | 不可用 | — |
| 潮發貿易公司 | 5 | 不可用 | — |
| 香港聯華藥業有限公司 | 5 | 不可用 | — |
| 海山堂藥業有限公司 | 5 | 可用 | http://www.hysan-pharm.com/ |
| 健臨製藥廠有限公司 | 5 | 需要人工審查 | http://www.kinlam.com/ |
| 亞美利加飲品有限公司 | 5 | 不可用 | — |
| 青鳥製藥廠 (鼎發貿易有限公司經營) | 5 | 不可用 | — |
| 香港國標檢驗檢測有限公司 | 5 | 不可用 | — |
| 華達藥業有限公司 | 5 | 需要人工審查 | https://www.wahtat-hk.com/ |
| 香港和輪葯業有限公司 | 4 | 不可用 | — |
| 京都養生堂製藥廠有限公司 | 4 | 需要人工審查 | http://www.hkjdyst.com/ |
| 青松藥圃有限公司 | 4 | 不可用 | — |
| 國際製藥廠有限公司 | 4 | 可用 | http://www.nationalpharma.com/product_list.php?tid=2 |
| 嶺南藥廠(香港)有限公司 | 4 | 可用 | http://www.lingnam.hk/ |
| 德翰貿易有限公司 | 4 | 可用 | https://www.teckaun.hk/ |
| 香港利康有限公司 | 4 | 不可用 | — |
| 百成堂藥廠有限公司 | 4 | 不可用 | https://www.pakshingtong.com/ |
| 農本方有限公司 | 4 | 可用 | https://eshop.purapharm.com/ |
| 星加坡南洋製藥廠有限公司 | 3 | 需要人工審查 | https://www.sgnanyangmed.com/ |
| 無限極(香港)有限公司 | 3 | 需要人工審查 | https://infinitus.com.hk/ |
| 艾爾奇有限公司 | 3 | 不可用 | http://www.alagategroup.com/ |
| 香港紫花油大藥廠有限公司 | 3 | 可用 | https://www.hkzihua.com/ |
| 余仁生(香港)有限公司 | 3 | 可用 | https://shop.euyansang.com.hk/ |
| 香港裕和藥業有限公司 | 3 | 不可用 | — |
| 盟邦藥業有限公司 | 2 | 需要人工審查 | https://xzyy.cn/index.html |
| 新台貿易有限公司 | 2 | 不可用 | — |
| 黃道益活絡油有限公司 | 2 | 可用 | https://www.wongtoyick.com.hk/ |
| 黃氏國際藥業有限公司 | 2 | 需要人工審查 | https://herbalgy.com/ |
| 齊天壽藥廠有限公司 | 2 | 不可用 | http://www.chaitinsow.com/ |
| 骨科三王牌研究製藥有限公司 | 2 | 可用 | https://triplekings.com.hk/product.htm |
| 華星製藥有限公司 | 2 | 需要人工審查 | https://zh.wahsing.hk/product |
| 濟康製藥診療中心有限公司 | 2 | 不可用 | — |
| 九惠制葯國際股份有限公司 | 2 | 不可用 | — |
| 中國製藥(香港)股份有限公司 | 2 | 需要人工審查 | https://www.cpcpharm.com/ |
| 武華堂(香港)國葯有限公司 | 2 | 不可用 | — |
| 愛爾發(香港)生物技術股份有限公司 | 2 | 不可用 | — |
| 平安膏有限公司 | 1 | 可用 | https://pingonointment.net/ |
| 利來藥業有限公司 | 1 | 可用 | https://loyaladv.com.hk/product_cat.php |
| 主恩中醫藥廠有限公司 | 1 | 不可用 | — |
| 天一藥廠 | 1 | 不可用 | — |
| 豐華(香港)公司 (大宏貿易有限公司經營) | 1 | 需要人工審查 | https://www.fungwah.com.hk/ |
| 古林堂藥廠 (大宏貿易有限公司經營) | 1 | 需要人工審查 | https://www.fungwah.com.hk/ |
| 力達藥業有限公司 | 1 | 需要人工審查 | http://www.leepharmgroup.com/products.php |
| 茶藝樂園有限公司 | 1 | 不可用 | https://www.bestteaonline.com/ |
| 德信國際網絡有限公司 | 1 | 需要人工審查 | https://www.dxn2uasia.com/product/?lang=en |
| 梁介福(斧標)藥業有限公司 | 1 | 需要人工審查 | https://axebrand.com.sg/ |
| 福星藥廠 | 1 | 不可用 | — |
| 凱基貿易有限公司 | 1 | 不可用 | — |
| 捷成藥業(香港)有限公司 | 1 | 需要人工審查 | https://www.tongtaichung.com.hk/ |
| 中國醫館 | 1 | 需要人工審查 | https://herbalgy.com/ |
| 香港太和堂吳振武中醫藥研究所暨診療中心 | 1 | 不可用 | — |
| 宜利天然保健品有限公司 | 1 | 不可用 | — |
| 宜利製藥廠香港有限公司 | 1 | 不可用 | — |
| 英吉利製葯廠有限公司 | 1 | 可用 | https://shimalong.hk/ |
| 金盾藥業(香港)有限公司 | 1 | 不可用 | — |
| 無限能漢方藥業有限公司 | 1 | 不可用 | — |
| 川豐公司 | 1 | 可用 | https://chinhonghk.com/ |
| 中國古方醫藥公司 | 1 | 不可用 | — |
| 香港貿易有限公司 | 1 | 可用 | https://yomeishu.hk/contact.php |
| 益安有限公司 | 1 | 需要人工審查 | https://www.hkyian.com/ |
| 康富藥業公司 | 1 | 不可用 | — |
| 梁華藥業有限公司 | 1 | 可用 | http://www.leungwah.com.hk/ |
| 大昌華嘉香港有限公司 | 1 | 需要人工審查 | https://eaglebrand.com.sg/product/medicated-oil/ |
| 樂漢有限公司 | 1 | 不可用 | — |
| 李熊記有限公司 | 1 | 不可用 | — |
| 永佳藥業有限公司 | 1 | 不可用 | — |
| 香港福膠製藥廠有限公司 | 1 | 不可用 | — |
| 海山行藥業有限公司 | 1 | 需要人工審查 | http://www.hysan-pharm.com/ |
| 順升實業有限公司 | 1 | 可用 | https://www.yeeontong.com.hk/ |
| 梁俊偉藥廠 | 1 | 不可用 | — |
| 榮陽堂製藥廠 | 1 | 不可用 | — |
| 隆江國際有限公司 | 1 | 不可用 | http://www.rentong.com/ |
| 順達行 | 1 | 不可用 | — |
| 富逸國際貿易公司 | 1 | 不可用 | — |
| 山洋企業有限公司 | 1 | 可用 | https://sealand-hk.com/shop/ |
| 華聲醫藥(香港)有限公司 | 1 | 需要人工審查 | https://hk.baofuling.com/ |
| 國源國藥(香港)製藥集團有限公司 | 1 | 不可用 | — |
| 永生醫藥有限公司 | 1 | 不可用 | — |
| 中華製藥有限公司 | 1 | 不可用 | — |
| 蔘源貿易有限公司 | 1 | 需要人工審查 | https://ginseng.hk/product/best-ginseng-premium-powder-150g/ |
| 環基有限公司 | 1 | 不可用 | — |
| 保元醫藥有限公司 | 1 | 不可用 | — |
| 譚金製藥廠 (譚金醫藥局經營) | 1 | 不可用 | — |
| 日本健代營養研究開發有限公司 | 1 | 需要人工審查 | https://www.nipponkendai.com/html/l_117643_2_/meshima-reishi-ue1.html?lang_id=2 |
| 香雪集團(香港)有限公司 | 1 | 需要人工審查 | https://www.xphcn.com/about/list_18.aspx?lcid=4 |
| 香港容安堂製藥廠 | 1 | 不可用 | — |
| 澤思赫健康有限公司 | 1 | 不可用 | — |
| 華旉元醫藥(香港)有限公司 | 1 | 不可用 | — |
| 豐榮生物科技(香港)有限公司 | 1 | 不可用 | — |
| 雲白香港有限公司 | 1 | 需要人工審查 | https://www.yunnanbaiyao.com.cn/view/ynbyPc/1/76/view/3508.html |

無商標產品不能靠品牌名搜官網，後續只能按持有人與產品名對照。

## 使用這份名單時要注意

- 「可用」只表示官方產品頁能打開並可對照，不代表已完成全庫逐條核實。
- 頁面沒有 HKC 時，仍要走名稱、商標、持有人、劑型、包裝、成分對照，不能自動標成已核實。
- 同仁堂、泉昌、同仁堂國藥是不同持有人，不能混用產品頁。
- 百草堂(香港)中草藥製造商與百草堂有限公司不是同一間。
- 每月爬蟲已取消。本輪沒有改網站功能，也沒有寫資料庫。
