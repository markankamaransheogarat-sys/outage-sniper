# 🔐 Pre-Outage Contact & Tech-Stack Vault (`sniper.db`)

- **Всего коммерческих сайтов в базе радара:** **`2977`**
- **Сайтов с заранее извлечёнными контактами (TG / Email / Телефон):** **`824`**
- **Сайтов с прямыми Telegram `@username` админов/саппорта:** **`517`**

Когда любой из этих сайтов упадёт в `502 Bad Gateway`, `Cloudflare 521/522` или `SSL_EXPIRED` (и его страница контактов перестанет открываться), радар мгновенно достанет сохранённый `@username` админа из этой базы.

| # | Домен | Резерв / Вертикаль | Статус | Остаток SSL (дн.) | Telegram ЛПР / Саппорта | Платёжки / Пиксели / CMS |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `annica.ru` | ecommerce | `HEALTHY` | -3827.2 дн. | `@annica_bot` | — |
| 2 | `decabria.ru` | ecommerce | `HEALTHY` | -3827.2 дн. | `@decabria_epilogue` | Google Tag Manager, Yandex.Metrika |
| 3 | `detsad72.ru` | ecommerce | `HEALTHY` | -3827.2 дн. | `@detsad72_bot` | — |
| 4 | `gdedom.ru` | ecommerce | `HEALTHY` | -3827.2 дн. | `@gdedom_bot` | — |
| 5 | `mekkain.ru` | ecommerce | `HEALTHY` | -3827.2 дн. | `@mekkainstrumenta` | — |
| 6 | `thermo-ac.ru` | ecommerce | `HEALTHY` | -3827.2 дн. | `@technoac_ru` | 1C-Bitrix, Yandex.Metrika |
| 7 | `izi-exchange.net` | crypto_exchanger | `HEALTHY` | -566.6 дн. | `@izi_exchange`, `@izi_exchange_support` | — |
| 8 | `mex.exchange` | crypto_exchanger | `CONFIRMED_OUTAGE` | -82.1 дн. | `@mex_exchange` | — |
| 9 | `mycrypto.market` | $1 320 | `CONFIRMED_OUTAGE` | -10.7 дн. | `@mycrypto_market` | — |
| 10 | `uranus.ru` | ecommerce | `CONFIRMED_OUTAGE` | 10.7 дн. | `@uranus_support` | Google Tag Manager, Yandex.Metrika |
| 11 | `freechange.cc` | $27 462 191 | `CONFIRMED_OUTAGE` | 13.2 дн. | `@freechange_official` | — |
| 12 | `mdeep.ru` | ecommerce | `HEALTHY` | 14.8 дн. | `@dhtop` | — |
| 13 | `coins.black` | $3 470 012 | `HEALTHY` | 17.4 дн. | `@coins_black_bot`, `@coinsaml_bot`, `@coinsblack` | Yandex.Metrika |
| 14 | `ivangavrilin.ru` | ecommerce | `HEALTHY` | 17.8 дн. | `@IvanGavrilin` | — |
| 15 | `srv-auto.ru` | ecommerce | `HEALTHY` | 18.8 дн. | `@srv_roman`, `@srvdetailing` | Google Tag Manager, Yandex.Metrika |
| 16 | `hostelnika.ru` | ecommerce | `HEALTHY` | 22.8 дн. | `@Alphaleader77` | Tilda, Google Tag Manager, Yandex.Metrika |
| 17 | `voodoosystem.ru` | ecommerce | `HEALTHY` | 23.7 дн. | `@VoodooSystem` | Yandex.Metrika |
| 18 | `invest.keks-pizza-rock-n-roll.ru` | ecommerce | `HEALTHY` | 24.1 дн. | `@do_dodo`, `@onizamov` | Tilda |
| 19 | `keks-pizza-rock-n-roll.ru` | ecommerce | `HEALTHY` | 24.1 дн. | `@do_dodo` | Facebook Pixel, VK Pixel, Yandex.Metrika |
| 20 | `vanyausovich.com` | ecommerce | `HEALTHY` | 25.7 дн. | `@nazdyaku` | Tilda, Facebook Pixel, Google Tag Manager, Top.Mail.Ru, VK Pixel, Yandex.Metrika |
| 21 | `redjin.ru` | ecommerce | `HEALTHY` | 26.9 дн. | `@redjin_moscow` | Yandex.Metrika |
| 22 | `nicepay.io` | high_risk_pay | `HEALTHY` | 28.9 дн. | `@nicepayio`, `@nicepayio_support` | NicePay, BoxExchanger |
| 23 | `cointrust.one` | $1 624 713 | `HEALTHY` | 29.9 дн. | `@chesnockex` | PremiumExchanger |
| 24 | `razmen.cc` | $21 571 767 | `HEALTHY` | 30.3 дн. | `@razmen_cc` | PremiumExchanger |
| 25 | `finexpress.online` | $1 787 748 | `HEALTHY` | 30.4 дн. | `@Fin_express77` | PremiumExchanger, Yandex.Metrika |
| 26 | `ff.io` | $47 739 110 | `HEALTHY` | 31.3 дн. | `@FixedFloat` | Google Tag Manager |
| 27 | `flymoney.biz` | N/A | `HEALTHY` | 31.3 дн. | `@flymoneybiz`, `@flymoneybizCASH` | PremiumExchanger, Facebook Pixel |
| 28 | `loyalexchange.io` | $102 680 026 | `HEALTHY` | 31.4 дн. | `@LoyalExchange_CEO`, `@loyalexchange_io` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 29 | `paspar.net` | $1 443 899 | `HEALTHY` | 31.4 дн. | `@paspar_news` | PremiumExchanger |
| 30 | `moscoin-exchanger.com` | crypto_exchanger | `HEALTHY` | 31.6 дн. | `@MosCoin_exchanger` | PremiumExchanger |
| 31 | `maxandr.ru` | ecommerce | `HEALTHY` | 31.8 дн. | `@mxandr` | — |
| 32 | `device.me` | $448 398 565 | `HEALTHY` | 31.8 дн. | `@device_me_bot`, `@deviceme_support` | AAIO, BoxExchanger, Yandex.Metrika |
| 33 | `citybit.pro` | crypto_exchanger | `HEALTHY` | 31.9 дн. | `@CityBitPro` | PremiumExchanger |
| 34 | `exsora.cc` | $416 044 | `HEALTHY` | 32.3 дн. | `@supexsora` | PremiumExchanger |
| 35 | `roomex.online` | $1 496 635 | `HEALTHY` | 32.3 дн. | `@roomex` | PremiumExchanger |
| 36 | `swiftchange.net` | $25 193 537 | `HEALTHY` | 32.3 дн. | `@Swiftchangesupport` | PremiumExchanger |
| 37 | `sska.kz` | ecommerce | `CONFIRMED_OUTAGE` | 32.4 дн. | `@sska_bot` | 1C-Bitrix, Google Tag Manager |
| 38 | `pangeya.exchange` | $19 381 224 | `HEALTHY` | 32.4 дн. | `@pangeya_exchange` | Google Tag Manager, Yandex.Metrika |
| 39 | `armchange.ru` | $728 | `HEALTHY` | 32.5 дн. | `@Armchange`, `@armchange` | Yandex.Metrika |
| 40 | `nalogiprosto.ru` | ecommerce | `HEALTHY` | 32.9 дн. | `@nalogprosto_np` | WooCommerce, Facebook Pixel, VK Pixel, Yandex.Metrika |
| 41 | `pocketbank.net` | $1 639 423 121 | `HEALTHY` | 33.1 дн. | `@PocketBankBot` | BoxExchanger, Google Tag Manager |
| 42 | `rim-exchange.com` | $3 615 100 286 | `HEALTHY` | 33.3 дн. | `@rim_exchange` | PremiumExchanger |
| 43 | `cryptowolves.io` | $22 370 708 | `HEALTHY` | 33.4 дн. | `@CryptoWolves_VIP` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 44 | `exchangefor.me` | crypto_exchanger | `HEALTHY` | 33.5 дн. | `@ExchangeForMeOnlineChat_bot` | Google Tag Manager |
| 45 | `n-change.net` | $22 188 652 | `HEALTHY` | 33.9 дн. | `@Nchange_net` | Google Tag Manager |
| 46 | `changer.biz` | $23 347 | `HEALTHY` | 34.0 дн. | `@exchangerbiz` | PremiumExchanger |
| 47 | `wsw.one` | crypto_exchanger | `HEALTHY` | 34.1 дн. | `@wswone` | PremiumExchanger |
| 48 | `lincoln.money` | $123 941 056 | `HEALTHY` | 34.2 дн. | `@Lincolnmoney_bot`, `@lincolnexchange` | BoxExchanger, PremiumExchanger, Google Tag Manager |
| 49 | `masxcrypto.com` | crypto_exchanger | `HEALTHY` | 34.5 дн. | `@MasxHelpbot` | BoxExchanger, Google Tag Manager |
| 50 | `buy-now.pro` | $39 708 497 | `HEALTHY` | 35.3 дн. | `@Buy_Now_0001`, `@buy_now_money` | PremiumExchanger |
| 51 | `ixide.io` | $1 410 908 | `HEALTHY` | 35.3 дн. | `@IXIDEsupport_bot` | PremiumExchanger |
| 52 | `lionex.net` | crypto_exchanger | `HEALTHY` | 35.8 дн. | `@lionex_support` | PremiumExchanger |
| 53 | `1fanserials.org` | ecommerce | `HEALTHY` | 35.9 дн. | `@FanSeriesTG` | Yandex.Metrika |
| 54 | `safexchange.pro` | $63 674 359 | `HEALTHY` | 36.3 дн. | `@safex`, `@safexchangepro` | PremiumExchanger, Yandex.Metrika |
| 55 | `readytochange.cc` | crypto_exchanger | `HEALTHY` | 36.3 дн. | `@readytochangeBOT` | PremiumExchanger |
| 56 | `rfl.exchange` | $5 317 525 | `HEALTHY` | 36.4 дн. | `@RFL_Operator` | PremiumExchanger, Yandex.Metrika |
| 57 | `cryptoport.cc` | crypto_exchanger | `HEALTHY` | 36.4 дн. | `@Cryptoport_Support_bot`, `@cryptoport_news` | PremiumExchanger, Yandex.Metrika |
| 58 | `kms-exchange.com` | $18 937 545 | `HEALTHY` | 36.4 дн. | `@kmsexchange` | PremiumExchanger, Yandex.Metrika |
| 59 | `cryptokacca.pro` | $157 894 | `HEALTHY` | 36.5 дн. | `@CryptoKacca_bot` | PremiumExchanger |
| 60 | `levelpay.io` | crypto_exchanger | `HEALTHY` | 36.6 дн. | `@levelpay_news`, `@levelpayio` | PremiumExchanger |
| 61 | `liquid.trade` | crypto_exchanger | `HEALTHY` | 36.9 дн. | `@liquid_perps` | — |
| 62 | `basedone.trade` | crypto_exchanger | `HEALTHY` | 37.0 дн. | `@BasedOneX` | — |
| 63 | `1sttochange.com` | crypto_exchanger | `HEALTHY` | 37.2 дн. | `@first2change_sup_bot`, `@firsttochange` | Yandex.Metrika |
| 64 | `bitrion.org` | crypto_exchanger | `HEALTHY` | 37.3 дн. | `@Bitrion_Exchange`, `@bitrionorg` | BoxExchanger, Google Tag Manager |
| 65 | `fin45.io` | $1 052 640 212 036 | `HEALTHY` | 37.3 дн. | `@Fin45Crypto`, `@supFin45` | PremiumExchanger, Yandex.Metrika |
| 66 | `bas-mach.com` | ecommerce | `HEALTHY` | 37.4 дн. | `@basmach_bot` | 1C-Bitrix, Yandex.Metrika |
| 67 | `finansovich-exchange.com` | $59 060 135 | `HEALTHY` | 37.4 дн. | `@finansovichexchangerbot` | PremiumExchanger, Yandex.Metrika |
| 68 | `exline.pro` | $107 558 318 | `HEALTHY` | 37.4 дн. | `@exline_pro` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 69 | `vv-obmen.net` | crypto_exchanger | `HEALTHY` | 37.8 дн. | `@vv_change_support` | PremiumExchanger |
| 70 | `doll-ex.com` | $5 244 330 | `HEALTHY` | 37.9 дн. | `@DollExchange` | PremiumExchanger |
| 71 | `kykyshka.com` | $1 922 532 | `HEALTHY` | 38.0 дн. | `@CoinKYT_AML_bot`, `@helpkykyshka` | PremiumExchanger |
| 72 | `fiestafamily.ru` | ecommerce | `HEALTHY` | 38.1 дн. | `@FiestaFamily` | Tilda, Yandex.Metrika |
| 73 | `alfacashier.com` | $66 716 | `HEALTHY` | 38.2 дн. | `@AlfacashCommunity` | BoxExchanger |
| 74 | `swap-po.com` | $15 915 975 | `HEALTHY` | 38.4 дн. | `@SwappoExchange` | PremiumExchanger, Google Tag Manager |
| 75 | `flashobmen.com` | $88 806 479 | `HEALTHY` | 38.4 дн. | `@flashobmen_support` | — |
| 76 | `bigrates.money` | crypto_exchanger | `HEALTHY` | 38.4 дн. | `@BigRatesExchange` | Google Tag Manager, Yandex.Metrika |
| 77 | `cogna.store` | ecommerce | `HEALTHY` | 38.5 дн. | `@cogna_store` | — |
| 78 | `zveno.me` | $4 159 | `HEALTHY` | 38.5 дн. | `@Zveno_cryptobot`, `@zveno_admin` | Yandex.Metrika |
| 79 | `xchange.pub` | crypto_exchanger | `HEALTHY` | 38.8 дн. | `@Xchange_Official_Service`, `@Xchange_media` | Yandex.Metrika |
| 80 | `xmr.group` | crypto_exchanger | `HEALTHY` | 38.9 дн. | `@xmrgroup` | BoxExchanger |
| 81 | `bobrex.io` | crypto_exchanger | `HEALTHY` | 38.9 дн. | `@bobrex` | BoxExchanger |
| 82 | `legacy24.exchange` | crypto_exchanger | `HEALTHY` | 39.0 дн. | `@LegacyCrypt0` | PremiumExchanger |
| 83 | `redis.exchange` | $1 326 332 | `HEALTHY` | 39.1 дн. | `@redis_exchange` | PremiumExchanger |
| 84 | `exwell.io` | $10 501 113 403 | `HEALTHY` | 39.3 дн. | `@exwell_support` | BoxExchanger |
| 85 | `visabet88.cash` | crypto_exchanger | `HEALTHY` | 39.4 дн. | `@VisaBet88_Official1` | Google Tag Manager |
| 86 | `lava.ru` | high_risk_pay | `HEALTHY` | 39.5 дн. | `@lava_pay`, `@lava_support_bot` | Lava, Google Tag Manager |
| 87 | `traiderideal.ru` | $41 100 | `CONFIRMED_OUTAGE` | 39.7 дн. | `@traiderideal_bot` | — |
| 88 | `criptify.com` | $3 328 | `HEALTHY` | 39.9 дн. | `@Help_criptify` | — |
| 89 | `splitex.net` | crypto_exchanger | `HEALTHY` | 39.9 дн. | `@exchange_split_bot`, `@split_exchange`, `@split_mngr` | PremiumExchanger |
| 90 | `green-obmenka.ru` | $24 384 825 | `HEALTHY` | 39.9 дн. | `@green_obmenka_news`, `@manager_green_candle` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 91 | `el-change.com` | $111 694 933 | `HEALTHY` | 40.1 дн. | `@el_change`, `@elchange`, `@elchangeHelp` | — |
| 92 | `simplexchange.pro` | crypto_exchanger | `HEALTHY` | 40.3 дн. | `@SEXCHANGE_manager_bot` | PremiumExchanger |
| 93 | `simpleswap.io` | ecommerce | `HEALTHY` | 40.4 дн. | `@simpleswap_official` | PremiumExchanger |
| 94 | `exigochange.com` | crypto_exchanger | `HEALTHY` | 40.4 дн. | `@ExigoSupport`, `@exigochange` | PremiumExchanger |
| 95 | `hd-change.com` | N/A | `HEALTHY` | 40.7 дн. | `@HDChange_bot` | PremiumExchanger, Yandex.Metrika |
| 96 | `my-xchange.com` | $40 145 | `HEALTHY` | 41.0 дн. | `@myXchange` | Yandex.Metrika |
| 97 | `kriptotelo.com` | crypto_exchanger | `HEALTHY` | 41.0 дн. | `@Kriptotekriptotelo` | Yandex.Metrika |
| 98 | `wcash.pw` | $20 396 | `HEALTHY` | 41.1 дн. | `@wcash_pw` | PremiumExchanger |
| 99 | `mashhadkaver.com` | ecommerce | `HEALTHY` | 41.1 дн. | `@mashhadkaver` | WooCommerce |
| 100 | `kb.exchange` | $338 591 509 | `HEALTHY` | 41.2 дн. | `@KBEXCHANGE`, `@kb_ex`, `@kb_ex_bot` | BoxExchanger, Google Tag Manager |
| 101 | `wm.money` | $2 043 610 372 | `HEALTHY` | 41.2 дн. | `@TG_WmMoney_bot` | Google Tag Manager |
| 102 | `mig-obmen.net` | $308 196 | `HEALTHY` | 41.2 дн. | `@migobmen_channel`, `@your_channel` | Google Tag Manager |
| 103 | `tradeflash24.com` | crypto_exchanger | `HEALTHY` | 41.3 дн. | `@tradeflashsupp` | Google Tag Manager |
| 104 | `leoexchanger.top` | $64 271 | `HEALTHY` | 41.4 дн. | `@leoexchanger_news` | BoxExchanger, Google Tag Manager |
| 105 | `frax.cc` | $222 199 683 | `HEALTHY` | 41.4 дн. | `@frax_exchange`, `@fraxcc_bot` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 106 | `citykripto.com` | $2 214 220 | `HEALTHY` | 41.4 дн. | `@city_kripto`, `@citykripto` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 107 | `xbit.money` | $349 383 | `HEALTHY` | 41.5 дн. | `@xbitsupport` | Google Tag Manager |
| 108 | `whales.pro` | $104 426 142 | `HEALTHY` | 41.5 дн. | `@whales_manager` | Google Tag Manager |
| 109 | `bitcoinshark.exchange` | crypto_exchanger | `HEALTHY` | 41.7 дн. | `@BitcoinShark_info`, `@bitcoinshark_news` | PremiumExchanger |
| 110 | `co1n.exchange` | $350 897 686 | `HEALTHY` | 41.8 дн. | `@co1n_exchange_bot`, `@co1n_news01`, `@co1n_support` | BoxExchanger |
| 111 | `mixero.cash` | crypto_exchanger | `HEALTHY` | 41.8 дн. | `@mixero_cash` | PremiumExchanger, Yandex.Metrika |
| 112 | `avanchange.com` | $14 124 595 | `HEALTHY` | 41.8 дн. | `@avan_support`, `@avanchange`, `@avanchange_bot` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 113 | `bardo.vip` | $15 463 208 | `HEALTHY` | 42.0 дн. | `@Bardovip`, `@bardomedia` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 114 | `best-obmen.co` | $2 910 359 018 | `HEALTHY` | 42.0 дн. | `@best_obmen_news` | Google Tag Manager |
| 115 | `xlemon.biz` | $1 032 041 | `HEALTHY` | 42.0 дн. | `@s695274299` | — |
| 116 | `1wm.io` | $2 681 248 120 | `HEALTHY` | 42.1 дн. | `@Chat_FirstWayMoney`, `@FirstWM_Mini_bot` | Google Tag Manager |
| 117 | `bitrezerv.com` | crypto_exchanger | `HEALTHY` | 42.1 дн. | `@bit_rezerv`, `@https` | PremiumExchanger |
| 118 | `obmenoff.cc` | $182 541 498 | `HEALTHY` | 42.2 дн. | `@obmenoFF_chat_bot` | Google Tag Manager |
| 119 | `bitmore.io` | $3 369 666 291 | `HEALTHY` | 42.6 дн. | `@Bitmore_official`, `@bitmore`, `@bitmore_bot` | PremiumExchanger, Facebook Pixel, Google Tag Manager |
| 120 | `cryptoshopping.online` | crypto_exchanger | `HEALTHY` | 42.7 дн. | `@crypto_shopping_market` | — |
| 121 | `guava.games` | crypto_exchanger | `HEALTHY` | 42.8 дн. | `@guavagames` | — |
| 122 | `bitrix24.com` | ecommerce | `HEALTHY` | 42.8 дн. | `@Bitrix24Talks` | 1C-Bitrix, Facebook Pixel, Google Tag Manager |
| 123 | `mason-ex.com` | $796 626 786 | `HEALTHY` | 42.8 дн. | `@MasonExchanger` | BoxExchanger, PremiumExchanger, Facebook Pixel, Google Tag Manager |
| 124 | `coindrop.trade` | $11 043 728 | `HEALTHY` | 42.9 дн. | `@coindrop_official` | Yandex.Metrika |
| 125 | `xpaynet.org` | crypto_exchanger | `HEALTHY` | 42.9 дн. | `@obmenatmexchange` | PremiumExchanger |
| 126 | `swappix.io` | $113 141 683 | `HEALTHY` | 43.0 дн. | `@SwapPixio`, `@swappix_support` | — |
| 127 | `btc2pay.org` | $510 875 430 | `HEALTHY` | 43.0 дн. | `@BTC2PAY_CHATBOT` | Google Tag Manager |
| 128 | `clickpay.cx` | $7 224 870 | `HEALTHY` | 43.1 дн. | `@cpaycx_bot` | — |
| 129 | `kz007.org` | $3 655 088 227 | `HEALTHY` | 43.1 дн. | `@kz007_org` | Google Tag Manager |
| 130 | `kriptomenyalka.com` | crypto_exchanger | `CONFIRMED_OUTAGE` | 43.1 дн. | `@kriptomenyalka1` | — |
| 131 | `multikassa.com` | $18 942 102 326 | `HEALTHY` | 43.3 дн. | `@multikassa`, `@multikassa_channel` | VK Pixel, Yandex.Metrika |
| 132 | `cash-exchange.net` | $63 411 | `HEALTHY` | 43.4 дн. | `@cashexhangenet` | PremiumExchanger, Yandex.Metrika |
| 133 | `pravosudie.pro` | ecommerce | `HEALTHY` | 43.7 дн. | `@Good_Advokat` | — |
| 134 | `banan.cc` | crypto_exchanger | `HEALTHY` | 44.0 дн. | `@Banancc_help`, `@Banancc_info`, `@bananexchange` | PremiumExchanger, Google Tag Manager |
| 135 | `clean-exchange.com` | $2 710 536 | `HEALTHY` | 44.1 дн. | `@cleanexchange` | PremiumExchanger |
| 136 | `cointok.net` | $168 735 | `HEALTHY` | 44.4 дн. | `@cointok_crypto`, `@cointoknet` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 137 | `extratum.io` | $217 633 | `HEALTHY` | 44.4 дн. | `@extratum`, `@extratum_ex` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 138 | `laslobit.cc` | $422 614 | `HEALTHY` | 44.6 дн. | `@laslobitcc` | Google Tag Manager, Yandex.Metrika |
| 139 | `transfer24.pro` | $6 011 968 | `HEALTHY` | 44.7 дн. | `@Transfer24pro_exchange_bot`, `@transfer24_NEWS`, `@transfer24_cash` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 140 | `atchange.net` | $1 341 159 | `HEALTHY` | 44.8 дн. | `@atchangenet` | PremiumExchanger |
| 141 | `monetkins.com` | $8 409 865 | `HEALTHY` | 44.9 дн. | `@Monetkins_News_Channel`, `@Monetkins_supp_bot`, `@monetkins_exchange_bot` | — |
| 142 | `5min.pro` | $586 | `HEALTHY` | 45.1 дн. | `@Operator5Min` | — |
| 143 | `juno.cash` | crypto_exchanger | `HEALTHY` | 45.2 дн. | `@JunoCash` | — |
| 144 | `sapsanex.cc` | $321 080 883 | `HEALTHY` | 45.4 дн. | `@sapsansup` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 145 | `absolutexchange.com` | $26 633 734 | `HEALTHY` | 45.7 дн. | `@absolutexchange1` | PremiumExchanger, Google Tag Manager |
| 146 | `cryptodot.org` | $2 095 139 706 | `HEALTHY` | 45.8 дн. | `@cryptodot_support`, `@cryptodotchannel` | — |
| 147 | `paytiz.com` | $5 472 577 | `HEALTHY` | 46.1 дн. | `@PaytizBot` | Google Tag Manager |
| 148 | `gummy.exchange` | $22 018 486 | `HEALTHY` | 46.3 дн. | `@gummy_ex` | Google Tag Manager |
| 149 | `trustex.exchange` | $93 238 481 | `HEALTHY` | 46.4 дн. | `@TRUSTEXKV`, `@TRUST_OPERATOR_bot`, `@wallet` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 150 | `izzi-ex.com` | crypto_exchanger | `HEALTHY` | 46.4 дн. | `@Izi_ex` | Yandex.Metrika |
| 151 | `auraexchange.pro` | $3 238 115 760 856 | `CONFIRMED_OUTAGE` | 46.6 дн. | `@auraexchange_bot` | — |
| 152 | `staff-obmen.com` | $358 288 | `HEALTHY` | 46.8 дн. | `@staffobmencom` | Google Tag Manager |
| 153 | `bitrix-trades.com` | ecommerce | `HEALTHY` | 46.9 дн. | `@Bitrix_admin2` | — |
| 154 | `cryptorub.exchange` | crypto_exchanger | `HEALTHY` | 47.0 дн. | `@CryptoRUBex`, `@cryptorubexchangebot` | PremiumExchanger, Google Tag Manager |
| 155 | `uzcash.online` | crypto_exchanger | `HEALTHY` | 47.1 дн. | `@Uzcashadm1n` | Google Tag Manager, Yandex.Metrika |
| 156 | `axent.exchange` | crypto_exchanger | `HEALTHY` | 47.4 дн. | `@Axentsupport`, `@axentexchange` | BoxExchanger |
| 157 | `monetago.exchange` | $34 650 410 | `HEALTHY` | 47.6 дн. | `@monetago_support` | PremiumExchanger |
| 158 | `unomoney.net` | crypto_exchanger | `HEALTHY` | 47.7 дн. | `@Unomoney_Exchange` | — |
| 159 | `coincraddle.com` | $112 479 995 | `HEALTHY` | 47.8 дн. | `@coincraddle_change_bot`, `@coincraddle_en` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 160 | `misterbit.pro` | crypto_exchanger | `HEALTHY` | 47.9 дн. | `@misterbitpro` | Google Tag Manager, Yandex.Metrika |
| 161 | `staffobmen.com` | $4 106 391 | `HEALTHY` | 48.3 дн. | `@staffobmencom` | Google Tag Manager |
| 162 | `cryptofusion.pro` | crypto_exchanger | `HEALTHY` | 48.3 дн. | `@Cryptofusiontg` | PremiumExchanger |
| 163 | `cryptomat.cc` | crypto_exchanger | `HEALTHY` | 48.5 дн. | `@CryptomatSupport` | PremiumExchanger |
| 164 | `vipchanger.com` | $149 215 | `HEALTHY` | 49.1 дн. | `@VIPchangerNews`, `@vipchanger` | Google Tag Manager |
| 165 | `fundex.cc` | $462 509 | `HEALTHY` | 49.4 дн. | `@thefundex` | PremiumExchanger, Google Tag Manager |
| 166 | `volna.money` | $212 132 063 | `HEALTHY` | 49.4 дн. | `@vvvollnaBot` | Yandex.Metrika |
| 167 | `thecrypto.expert` | $68 560 287 091 | `HEALTHY` | 49.8 дн. | `@qwas_dev`, `@thecryptoexpert_bot` | Google Tag Manager |
| 168 | `qemzalo26br.com` | ecommerce | `HEALTHY` | 49.8 дн. | `@brazino777chile` | Google Tag Manager |
| 169 | `obmin.me` | $97 683 442 | `HEALTHY` | 49.9 дн. | `@obmin_me` | BoxExchanger, Facebook Pixel, Google Tag Manager |
| 170 | `cashersgroup.io` | crypto_exchanger | `HEALTHY` | 50.0 дн. | `@cashers_io`, `@cashers_io_bot`, `@cashers_manager` | PremiumExchanger, Yandex.Metrika |
| 171 | `shineex.cc` | crypto_exchanger | `HEALTHY` | 50.1 дн. | `@shine_exchange` | PremiumExchanger |
| 172 | `1tab.co` | crypto_exchanger | `HEALTHY` | 50.1 дн. | `@onetab_operate`, `@paperkartuli` | BoxExchanger, Facebook Pixel, Google Tag Manager |
| 173 | `fixbiz.ru` | ecommerce | `HEALTHY` | 50.6 дн. | `@Mrgenerator888`, `@fixbiz_cosmo` | — |
| 174 | `cryptabar.com` | crypto_exchanger | `HEALTHY` | 50.7 дн. | `@AMLsupportCryptaBar`, `@cryptabar_news`, `@excryptabar_bot` | Google Tag Manager |
| 175 | `znak.cash` | crypto_exchanger | `HEALTHY` | 50.7 дн. | `@znakcash_support` | Google Tag Manager, Yandex.Metrika |
| 176 | `99francs.pro` | $1 980 844 | `HEALTHY` | 51.1 дн. | `@francs99pro` | PremiumExchanger, Yandex.Metrika |
| 177 | `exchangecluster.co` | crypto_exchanger | `HEALTHY` | 51.1 дн. | `@exchange_cluster_support` | PremiumExchanger |
| 178 | `cosmochanger.cc` | $10 557 941 | `HEALTHY` | 51.4 дн. | `@Cosmochangervip` | Google Tag Manager, Yandex.Metrika |
| 179 | `bitality.cc` | $70 387 430 | `HEALTHY` | 51.5 дн. | `@BitalitySupport` | — |
| 180 | `money-exchange-sefina.com` | $51 055 | `HEALTHY` | 51.6 дн. | `@moneyexchangesefina` | — |
| 181 | `100btc.kiev.ua` | $1 031 094 | `HEALTHY` | 51.8 дн. | `@btckiev100` | PremiumExchanger, Facebook Pixel, Google Tag Manager |
| 182 | `btcconvertix.com` | $14 938 425 | `HEALTHY` | 52.0 дн. | `@btcconvertix_news` | Google Tag Manager |
| 183 | `mafincash.com` | $97 447 241 998 | `HEALTHY` | 52.1 дн. | `@MafinCashSupport` | — |
| 184 | `rubycash.org` | $6 131 618 331 608 | `HEALTHY` | 52.3 дн. | `@RubyCash_org`, `@rubycash_sup`, `@rubycashorgbot` | PremiumExchanger, Google Tag Manager |
| 185 | `2rbina.net` | $173 134 863 | `HEALTHY` | 52.4 дн. | `@Exchange_2rbina_bot` | Google Tag Manager |
| 186 | `magicbitcoins.com` | crypto_exchanger | `HEALTHY` | 52.4 дн. | `@magicbitcoins_manager` | Google Tag Manager |
| 187 | `in1go.cc` | crypto_exchanger | `HEALTHY` | 52.6 дн. | `@FTF6969`, `@in1go_news`, `@in1go_support` | PremiumExchanger, Yandex.Metrika |
| 188 | `cryptomus.com` | high_risk_pay | `HEALTHY` | 53.2 дн. | `@cryptomus`, `@cryptomus_support_bot`, `@toncoin` | Cryptomus, WooCommerce |
| 189 | `100dollars.exchange` | $21 934 622 | `HEALTHY` | 53.3 дн. | `@stoDollars_support_bot`, `@sto_dollars_exchanger` | Google Tag Manager |
| 190 | `monopriz.com` | $74 131 870 | `HEALTHY` | 53.3 дн. | `@Monoprizz` | PremiumExchanger, Yandex.Metrika |
| 191 | `ving.exchange` | $7 086 806 | `HEALTHY` | 53.4 дн. | `@vingobmen` | PremiumExchanger, Yandex.Metrika |
| 192 | `teddy.exchange` | $20 948 555 | `HEALTHY` | 53.4 дн. | `@teddy_exchanger` | Google Tag Manager |
| 193 | `lidos.exchange` | crypto_exchanger | `HEALTHY` | 53.8 дн. | `@lidos_exchangers` | — |
| 194 | `moneto4ka.com` | $20 848 772 | `HEALTHY` | 53.8 дн. | `@moneto4ka_exchange`, `@moneto4ka_support` | Google Tag Manager |
| 195 | `loancryptobank.com` | crypto_exchanger | `HEALTHY` | 54.3 дн. | `@LoanCryptoBank` | Google Tag Manager |
| 196 | `steambalance.ru` | ecommerce | `HEALTHY` | 54.3 дн. | `@steambalancesupport` | — |
| 197 | `4ange.com` | $9 185 792 | `HEALTHY` | 54.3 дн. | `@Supp_4ange_bot`, `@change_tg_news` | — |
| 198 | `eezy.cash` | $107 603 679 | `HEALTHY` | 54.6 дн. | `@eezy_cash` | PremiumExchanger, Google Tag Manager |
| 199 | `swapsfera.com` | crypto_exchanger | `HEALTHY` | 54.8 дн. | `@SwapSfera`, `@SwapSferaNews`, `@SwapSfera_Support_bot` | PremiumExchanger |
| 200 | `bazonix.com` | crypto_exchanger | `HEALTHY` | 55.1 дн. | `@bazonix_bot` | BoxExchanger |
| 201 | `amgchange.com` | $4 930 992 271 | `HEALTHY` | 55.1 дн. | `@AMGapp_exchangebot` | Google Tag Manager |
| 202 | `bitkovskiy.io` | $32 878 993 | `HEALTHY` | 55.3 дн. | `@Bitkovskiy`, `@bitkovskiy` | Google Tag Manager |
| 203 | `xpoint.pro` | $352 202 | `HEALTHY` | 55.7 дн. | `@XpointSupportBot` | Google Tag Manager |
| 204 | `astroproxy.com` | saas_infra | `HEALTHY` | 55.7 дн. | `@ASTROPROXY`, `@astroproxy`, `@astroproxy_support_bot` | Google Tag Manager, Yandex.Metrika |
| 205 | `cryex.pro` | $7 411 184 | `HEALTHY` | 56.1 дн. | `@CRYEX_REVIEWS`, `@cryex_support` | — |
| 206 | `moonchanger.com` | crypto_exchanger | `HEALTHY` | 56.2 дн. | `@MoonChanger` | — |
| 207 | `alpinaex.com` | $11 928 974 | `HEALTHY` | 56.3 дн. | `@SuppAlpina` | PremiumExchanger |
| 208 | `bastionx.cc` | crypto_exchanger | `HEALTHY` | 56.3 дн. | `@bastionxsupport` | PremiumExchanger |
| 209 | `papa-change.com` | $178 171 420 | `HEALTHY` | 56.5 дн. | `@PapaChangeBot`, `@papachange` | — |
| 210 | `sever101.ru` | ecommerce | `HEALTHY` | 56.6 дн. | `@sever101` | Google Tag Manager, Yandex.Metrika |
| 211 | `swaply.ltd` | $25 749 056 | `HEALTHY` | 56.8 дн. | `@swaplyltd` | BoxExchanger |
| 212 | `starpay24.com` | $134 272 | `CONFIRMED_OUTAGE` | 56.9 дн. | `@starpay24_bot`, `@starpay24_com` | — |
| 213 | `cryptogin.cc` | $201 785 764 | `HEALTHY` | 56.9 дн. | `@CryptoginPartners` | Google Tag Manager, Yandex.Metrika |
| 214 | `cryptoyes.ru` | $203 282 446 | `HEALTHY` | 57.0 дн. | `@CryptoyesSupport` | PremiumExchanger |
| 215 | `unionxbit.com` | $353 521 | `HEALTHY` | 57.4 дн. | `@newsunionxbit`, `@unionxbit` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 216 | `priamex.com` | crypto_exchanger | `HEALTHY` | 57.5 дн. | `@priamex_swap` | — |
| 217 | `banknota.pro` | crypto_exchanger | `HEALTHY` | 58.0 дн. | `@banknota_pro` | PremiumExchanger |
| 218 | `domsputnik.ru` | ecommerce | `HEALTHY` | 58.0 дн. | `@sputnikhouse` | Tilda, Facebook Pixel, Yandex.Metrika |
| 219 | `masons.exchange` | $79 841 372 | `HEALTHY` | 58.2 дн. | `@MasonsExchangeSupport` | — |
| 220 | `yzex.co` | $123 746 724 | `HEALTHY` | 58.3 дн. | `@yzexco` | PremiumExchanger, Yandex.Metrika |
| 221 | `24bitbank.io` | $48 202 343 | `HEALTHY` | 58.3 дн. | `@bitbankout_bot`, `@helponline24bb_bot`, `@news24bitbank` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 222 | `grumbot.net` | $34 509 964 | `HEALTHY` | 58.9 дн. | `@grumbotcom` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 223 | `onemoment.cc` | $42 261 047 | `HEALTHY` | 58.9 дн. | `@OneMoment_app_bot`, `@Onemoment_cc`, `@onemoment_fiat` | BoxExchanger, Yandex.Metrika |
| 224 | `murex.exchange` | $7 572 250 | `HEALTHY` | 59.1 дн. | `@Murex24`, `@murex_exchange` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 225 | `letschange.biz` | $127 349 817 | `HEALTHY` | 59.2 дн. | `@letschange_official`, `@letschange_operator` | PremiumExchanger |
| 226 | `tetchange.com` | $389 013 | `HEALTHY` | 59.3 дн. | `@TETChangechannel`, `@tetchange` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 227 | `cashout.biz` | crypto_exchanger | `HEALTHY` | 59.7 дн. | `@Cashoutbizbtckyiv`, `@cashoutbizbtc` | PremiumExchanger, Google Tag Manager |
| 228 | `koralchange.com` | $4 580 551 | `HEALTHY` | 59.7 дн. | `@koralchange_support` | PremiumExchanger |
| 229 | `top-exchange.com` | $428 591 | `HEALTHY` | 60.1 дн. | `@top_exchange_robot` | PremiumExchanger, Yandex.Metrika |
| 230 | `stealthex.io` | $552 672 350 950 | `HEALTHY` | 60.3 дн. | `@StealthEX`, `@StealthEX_io` | PremiumExchanger |
| 231 | `ecash.expert` | $266 018 184 | `HEALTHY` | 60.5 дн. | `@ecashexpert` | Google Tag Manager |
| 232 | `quickxchange.net` | $256 892 553 | `HEALTHY` | 60.9 дн. | `@Quick_change_support`, `@quick_X_change` | Google Tag Manager |
| 233 | `novobitex.com` | crypto_exchanger | `HEALTHY` | 61.0 дн. | `@novobitex_com` | PremiumExchanger, Yandex.Metrika |
| 234 | `7ex11.exchange` | $30 517 | `HEALTHY` | 61.2 дн. | `@seven_exchanger`, `@sevenexeleven`, `@sevenexeleven_bot` | PremiumExchanger, Google Tag Manager |
| 235 | `bitox.net` | $48 114 096 | `HEALTHY` | 61.3 дн. | `@bitox`, `@bitox_payments_bot` | PremiumExchanger |
| 236 | `carlos-exchange.com` | $3 639 144 | `HEALTHY` | 61.3 дн. | `@CarlosExchange24`, `@aml_carlos_exchange_bot` | PremiumExchanger |
| 237 | `clinlicarural.ru` | ecommerce | `HEALTHY` | 61.3 дн. | `@ClinlicarUral`, `@clinlicar`, `@salecar_ru` | Tilda, Facebook Pixel, Yandex.Metrika |
| 238 | `altyn.exchange` | $4 719 | `CONFIRMED_OUTAGE` | 61.3 дн. | `@altyn_bot`, `@altyn_exchange`, `@altynremont` | — |
| 239 | `fury-exchange.com` | $381 412 065 | `HEALTHY` | 61.4 дн. | `@Fury_exchange` | — |
| 240 | `alfabit.org` | $5 543 671 | `HEALTHY` | 61.4 дн. | `@AlfaBit_news` | BoxExchanger, Yandex.Metrika |
| 241 | `myxa.cc` | $206 419 | `HEALTHY` | 61.4 дн. | `@Myxa_cc`, `@myxa_cc` | Google Tag Manager |
| 242 | `top-obmenka.com` | $16 961 536 | `HEALTHY` | 62.3 дн. | `@MTobmenka`, `@TopObmenka`, `@ToppObmenka` | Google Tag Manager |
| 243 | `keychanger.pro` | $5 630 741 | `HEALTHY` | 62.4 дн. | `@keychanger`, `@keychangerpro` | PremiumExchanger, Yandex.Metrika |
| 244 | `octopuscash.online` | $112 510 | `HEALTHY` | 62.8 дн. | `@Octopus_Exchange`, `@Octopus_cash_bot` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 245 | `cryptomonitor.info` | $1 415 359 528 | `HEALTHY` | 62.8 дн. | `@cryptomonitor_info` | BoxExchanger, PremiumExchanger, Google Tag Manager |
| 246 | `dram.exchange` | $20 945 870 | `HEALTHY` | 63.1 дн. | `@dram_exchange_global`, `@dram_exchange_support_bot` | Google Tag Manager |
| 247 | `shapebtc.com` | $91 683 463 | `HEALTHY` | 63.1 дн. | `@shapebtc_support` | Yandex.Metrika |
| 248 | `coincat.in` | crypto_exchanger | `HEALTHY` | 63.3 дн. | `@coincatexchange` | — |
| 249 | `abcobmen.net` | $90 145 927 | `HEALTHY` | 63.7 дн. | `@abcobmen`, `@bot_abcobmen_bot`, `@news_abcobmen` | — |
| 250 | `itez.com` | $4 242 | `HEALTHY` | 64.1 дн. | `@itezofficial` | Google Tag Manager |
| 251 | `plannex.org` | $8 206 345 | `HEALTHY` | 64.4 дн. | `@PlanneXN`, `@PlannexEx` | Yandex.Metrika |
| 252 | `bitmonese.com` | $11 751 698 | `HEALTHY` | 64.9 дн. | `@bitmonese` | PremiumExchanger |
| 253 | `kubex.me` | crypto_exchanger | `HEALTHY` | 64.9 дн. | `@kubex_support` | PremiumExchanger |
| 254 | `blummsk.ru` | ecommerce | `HEALTHY` | 65.0 дн. | `@Aleksey_blummsk` | Yandex.Metrika |
| 255 | `gogobit.cc` | $1 325 221 | `HEALTHY` | 65.4 дн. | `@gogobit_support` | PremiumExchanger |
| 256 | `swapka.online` | crypto_exchanger | `HEALTHY` | 65.5 дн. | `@swapka_news`, `@swapkasupport` | PremiumExchanger |
| 257 | `prime-exchange.io` | $4 639 216 | `HEALTHY` | 65.6 дн. | `@Operator_obmen_prime`, `@https` | PremiumExchanger |
| 258 | `brazino777alternativo.com` | ecommerce | `HEALTHY` | 65.7 дн. | `@brazino777chile` | Google Tag Manager |
| 259 | `roketx.exchange` | crypto_exchanger | `HEALTHY` | 65.8 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 260 | `rockex.exchange` | crypto_exchanger | `HEALTHY` | 65.9 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 261 | `cream.hosting` | saas_infra | `CONFIRMED_OUTAGE` | 66.0 дн. | `@creamsupport` | — |
| 262 | `rockrtx.exchange` | crypto_exchanger | `HEALTHY` | 66.1 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 263 | `rockwtx.exchange` | crypto_exchanger | `HEALTHY` | 66.1 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 264 | `rockeyx.exchange` | crypto_exchanger | `HEALTHY` | 66.2 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 265 | `rockstx.exchange` | crypto_exchanger | `HEALTHY` | 66.2 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 266 | `rockdtx.exchange` | crypto_exchanger | `HEALTHY` | 66.3 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 267 | `rocketc.exchange` | crypto_exchanger | `HEALTHY` | 66.3 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 268 | `rofketx.exchange` | crypto_exchanger | `HEALTHY` | 66.3 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 269 | `rocektx.exchange` | crypto_exchanger | `HEALTHY` | 66.3 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 270 | `rocmetx.exchange` | crypto_exchanger | `HEALTHY` | 66.4 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 271 | `roccketx.exchange` | crypto_exchanger | `HEALTHY` | 66.4 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 272 | `rocjetx.exchange` | crypto_exchanger | `HEALTHY` | 66.4 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 273 | `rocoetx.exchange` | crypto_exchanger | `HEALTHY` | 66.5 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 274 | `rocketz.exchange` | crypto_exchanger | `HEALTHY` | 66.6 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 275 | `rrocketx.exchange` | crypto_exchanger | `HEALTHY` | 66.6 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 276 | `rockftx.exchange` | crypto_exchanger | `HEALTHY` | 66.6 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 277 | `rokcetx.exchange` | crypto_exchanger | `HEALTHY` | 66.7 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 278 | `rockegx.exchange` | crypto_exchanger | `HEALTHY` | 66.7 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 279 | `datanomix.pro` | ecommerce | `HEALTHY` | 66.7 дн. | `@datanomika` | Tilda, Facebook Pixel, Google Tag Manager, Yandex.Metrika |
| 280 | `rockketx.exchange` | crypto_exchanger | `HEALTHY` | 66.8 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 281 | `coinfusion.one` | $89 383 | `HEALTHY` | 67.0 дн. | `@CoinFusion_exchange_bot` | PremiumExchanger |
| 282 | `easybit.com` | $87 421 236 | `HEALTHY` | 67.0 дн. | `@easybit_official` | Google Tag Manager |
| 283 | `rockehx.exchange` | crypto_exchanger | `HEALTHY` | 67.0 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 284 | `rocletx.exchange` | crypto_exchanger | `HEALTHY` | 67.0 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 285 | `roocketx.exchange` | crypto_exchanger | `HEALTHY` | 67.2 дн. | `@RocketXexchange` | PremiumExchanger, Google Tag Manager |
| 286 | `capital.cash` | $258 986 108 | `HEALTHY` | 67.3 дн. | `@capitalcash_exchange` | PremiumExchanger |
| 287 | `zoex.ru` | crypto_exchanger | `HEALTHY` | 67.3 дн. | `@zoex_samara` | PremiumExchanger, Yandex.Metrika |
| 288 | `bitcash.cc` | $4 100 095 | `HEALTHY` | 67.4 дн. | `@In4Cash`, `@bitcash_service` | — |
| 289 | `terminal.cash` | $15 451 695 | `HEALTHY` | 67.4 дн. | `@terminal_info` | PremiumExchanger, Google Tag Manager, Yandex.Metrika |
| 290 | `coinyard.net` | crypto_exchanger | `HEALTHY` | 67.5 дн. | `@Spasatel_CoinYard` | PremiumExchanger, Google Tag Manager |
| 291 | `whitex.cash` | $3 706 820 | `HEALTHY` | 67.9 дн. | `@WhiteXnews`, `@WhiteXsupport`, `@WhiteXsupportbot` | — |
| 292 | `amateur.cash` | crypto_exchanger | `HEALTHY` | 68.2 дн. | `@amateurtvcash` | — |
| 293 | `sageswap.io` | crypto_exchanger | `HEALTHY` | 68.4 дн. | `@SageSwap` | — |
| 294 | `plati.market` | ecommerce | `HEALTHY` | 68.4 дн. | `@platiru` | Yandex.Metrika |
| 295 | `novachange.cc` | $18 900 139 | `HEALTHY` | 68.7 дн. | `@novachange` | BoxExchanger, Google Tag Manager |
| 296 | `xchange.fund` | $182 822 377 | `CONFIRMED_OUTAGE` | 68.7 дн. | `@xchange_bot`, `@xchange_fund`, `@xchangesupport` | — |
| 297 | `ftcash.cc` | $85 849 789 | `HEALTHY` | 68.9 дн. | `@ftCashSupport` | — |
| 298 | `flexy69.cc` | $457 068 373 | `HEALTHY` | 69.0 дн. | `@flexy69supbot` | BoxExchanger, Google Tag Manager |
| 299 | `omegacrypto.exchange` | $382 185 324 | `HEALTHY` | 69.0 дн. | `@OmegaExchange_bot`, `@exchangeomegacrypto`, `@omega_cryptoexchange` | — |
| 300 | `unicash.pro` | $21 628 210 | `HEALTHY` | 69.3 дн. | `@unicash`, `@unicashh` | PremiumExchanger |