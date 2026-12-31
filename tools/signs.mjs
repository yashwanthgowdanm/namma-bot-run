// Draws the bilingual sign atlas and the silk pattern with Chrome's text shaping (needed for Kannada).
import puppeteer from 'puppeteer-core'; import fs from 'fs';
const F='node_modules/@fontsource/baloo-tamma-2/files/baloo-tamma-2-';
const face=(sub,w)=>`@font-face{font-family:Baloo;font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(F+sub+'-'+w+'-normal.woff2').toString('base64')});${sub=='kannada'?'unicode-range:U+0964-0965,U+0C80-0CFF,U+200C-200D':'unicode-range:U+0000-00FF,U+2013-2026,U+20B9'}}`;
// id,w,h,kannada,english,bg,fg,style
const S=[
['tiffin',512,128,'ನಂದಿ ಟಿಫಿನ್ ರೂಮ್','NANDI TIFFIN ROOM','#b3261e','#ffe9b8','shop'],
['coffee',512,128,'ಮಲೆನಾಡು ಕಾಫಿ ವರ್ಕ್ಸ್','MALENADU COFFEE WORKS','#4b2a18','#ffd98a','shop'],
['silks',512,128,'ಕಮಲ ರೇಷ್ಮೆ ಸೀರೆಗಳು','KAMALA SILK SAREES','#7a0f45','#ffd36b','shop'],
['books',512,128,'ಮಳೆಗಾಲ ಪುಸ್ತಕ ಅಂಗಡಿ','MALEGAALA BOOK SHOP','#0f4c5c','#fff3d6','shop'],
['bakery',512,128,'ಅಯ್ಯಂಗಾರ್ ಬೇಕರಿ','IYENGAR BAKERY','#f2b632','#6b1410','shop'],
['medical',512,128,'ಆರೋಗ್ಯ ಮೆಡಿಕಲ್ಸ್','AROGYA MEDICALS','#ffffff','#0c7a43','shop'],
['mobile',512,128,'ಮೊಬೈಲ್ ಲೋಕ','MOBILE LOKA','#1746a2','#ffffff','shop'],
['flower',512,128,'ಮಲ್ಲಿಗೆ ಹೂವಿನ ಅಂಗಡಿ','MALLIGE FLOWERS','#1f7a3d','#fff6c9','shop'],
['fruit',512,128,'ತಾಜಾ ಹಣ್ಣುಗಳು','FRESH FRUITS','#e4572e','#fff7e0','shop'],
['hotel',512,128,'ಉಡುಪಿ ಊಟದ ಮನೆ','UDUPI OOTA MANE','#145c3a','#ffe27a','shop'],
['sweets',512,128,'ಮೈಸೂರು ಪಾಕ್ ಭವನ','MYSORE PAK BHAVAN','#d81b60','#fff1c7','shop'],
['cinema',512,128,'ಕಾವೇರಿ ಚಿತ್ರಮಂದಿರ','CAUVERY TALKIES','#1b1030','#ff9f43','shop'],
['darshini',512,128,'ಬಿಸಿ ಬಿಸಿ ದರ್ಶಿನಿ','BISI BISI DARSHINI','#ff7a1a','#ffffff','shop'],
['robots',512,128,'ರೋಬೋ ರಿಪೇರಿ','ROBO REPAIR','#111827','#5ef2ff','shop'],
['s_mg',512,160,'ಎಂ.ಜಿ. ರಸ್ತೆ','MG ROAD','#0b7a3b','#ffffff','road'],
['s_metro',512,160,'ನಮ್ಮ ಮೆಟ್ರೋ','NAMMA METRO','#5b2a86','#ffffff','road'],
['s_park',512,160,'ಕಬ್ಬನ್ ಉದ್ಯಾನ','CUBBON PARK','#0b7a3b','#ffffff','road'],
['s_market',512,160,'ಕೆ.ಆರ್. ಮಾರುಕಟ್ಟೆ','KR MARKET','#0b7a3b','#ffffff','road'],
['s_tech',512,160,'ಹೊರ ವರ್ತುಲ ರಸ್ತೆ','OUTER RING ROAD','#0b7a3b','#ffffff','road'],
['s_stn',768,128,'ಮಹಾತ್ಮ ಗಾಂಧಿ ರಸ್ತೆ','MAHATMA GANDHI ROAD','#5b2a86','#ffffff','shop'],
['b_dosa',512,256,'ಗರಿ ಗರಿ ದೋಸೆ!','CRISPY SINCE FOREVER','#ffb703','#7a1c0a','bill'],
['b_robot',512,256,'ಭವಿಷ್ಯ ಇಲ್ಲಿದೆ','THE FUTURE IS HERE, SWALPA LATE','#1d1147','#7df9ff','bill'],
['b_coffee',512,256,'ಕಾಫಿ ಆಯ್ತಾ?','COFFEE AAYTHA?','#5b2c14','#ffe0a3','bill'],
['b_rain',512,256,'ಮಳೆ ಬಂತು, ಓಡು!','RAIN IS COMING. RUN!','#0e4d64','#d9fbff','bill'],
['b_silk',512,256,'ಮೈಸೂರು ರೇಷ್ಮೆ','DRESS YOUR CHASSIS','#7a0f45','#ffd36b','bill'],
['b_startup',512,256,'ಹೊಸ ಸ್ಟಾರ್ಟ್‌ಅಪ್','WE DELIVER DELIVERY','#00a884','#ffffff','bill'],
['work',512,128,'ಕೆಲಸ ಪ್ರಗತಿಯಲ್ಲಿದೆ','WORK IN PROGRESS','#ffd500','#111111','shop'],
['bus500',512,96,'','500-D  HEBBAL - SILK BOARD','#0a0a0a','#ffb52e','led'],
['busmkt',512,96,'ಕರ್ನಾಟಕ ದರ್ಶನ','KARNATAKA DARSHANA','#0a0a0a','#ffb52e','led'],
['dabba',384,192,'ಡಬ್ಬ','DABBA','#ff7a1a','#ffffff','logo'],
['dabba2',384,192,'ಬಿಸಿ ಬಿಸಿ ಊಟ','HOT FOOD, COLD WHEELS','#fff3e0','#d8430a','bill'],
['taxi',256,64,'','TAXI','#ffd500','#111111','led2'],
['water',384,96,'ಕುಡಿಯುವ ನೀರು','DRINKING WATER','#ffffff','#0b57a4','shop'],
['tender',384,128,'ಎಳನೀರು','TENDER COCONUT','#1f7a3d','#ffffff','shop'],
['dosacart',384,128,'ಬೆಣ್ಣೆ ದೋಸೆ','BENNE DOSE','#b3261e','#ffe9b8','shop'],
['chai',384,128,'ಫಿಲ್ಟರ್ ಕಾಫಿ','FILTER COFFEE','#4b2a18','#ffd98a','shop'],
['s_mysuru',512,160,'ಮೈಸೂರು','MYSURU','#0b57a4','#ffffff','road'],['s_hampi',512,160,'ಹಂಪಿ','HAMPI','#7a4a1e','#ffffff','road'],['s_mlr',512,160,'ಮಂಗಳೂರು','MANGALURU','#0b57a4','#ffffff','road'],
['sandal',512,128,'ಶ್ರೀಗಂಧ ಮಳಿಗೆ','SANDALWOOD STORE','#6b3f1d','#ffe2b0','shop'],['mysilk',512,128,'ಮೈಸೂರು ರೇಷ್ಮೆ ಮಳಿಗೆ','MYSURU SILK HOUSE','#0c5a4a','#ffd98a','shop'],['icecream',512,128,'ಐಸ್ ಕ್ರೀಮ್ ಪಾರ್ಲರ್','ICE CREAM PARLOUR','#ff5f8f','#ffffff','shop'],['boat',512,128,'ದೋಣಿ ವಿಹಾರ','BOAT RIDES','#0d6e8c','#ffffff','shop'],['banana',384,128,'ಹಂಪಿ ಬಾಳೆಹಣ್ಣು','HAMPI BANANAS','#f2c21a','#2f5a12','shop'],['coast',512,128,'ಕರಾವಳಿ ಊಟ','COASTAL MEALS','#10506b','#ffe9b0','shop'],
['s_malles',512,160,'ಮಲ್ಲೇಶ್ವರಂ','MALLESHWARAM','#0b7a3b','#ffffff','road'],
['s_basava',512,160,'ಬಸವನಗುಡಿ','BASAVANAGUDI','#0b7a3b','#ffffff','road'],
['s_lalbagh',512,160,'ಲಾಲ್‌ಬಾಗ್','LALBAGH','#0b7a3b','#ffffff','road'],
['s_majestic',512,160,'ಮೆಜೆಸ್ಟಿಕ್','MAJESTIC','#0b7a3b','#ffffff','road'],
['s_indira',512,160,'ಇಂದಿರಾನಗರ','INDIRANAGAR','#0b7a3b','#ffffff','road'],
['s_koram',512,160,'ಕೋರಮಂಗಲ','KORAMANGALA','#0b7a3b','#ffffff','road'],
['s_church',512,160,'ಚರ್ಚ್ ಸ್ಟ್ರೀಟ್','CHURCH STREET','#0b7a3b','#ffffff','road'],
['s_silk',512,160,'ಸಿಲ್ಕ್ ಬೋರ್ಡ್','SILK BOARD','#0b7a3b','#ffffff','road'],
['s_hmys',512,160,'ಮೈಸೂರು ರಸ್ತೆ','MYSURU ROAD','#0b57a4','#ffffff','road'],
['s_htum',512,160,'ತುಮಕೂರು ರಸ್ತೆ','TUMAKURU ROAD','#0b57a4','#ffffff','road'],
['s_hhas',512,160,'ಹಾಸನ ರಸ್ತೆ','HASSAN ROAD','#0b57a4','#ffffff','road'],
['s_ram',512,160,'ರಾಮನಗರ','RAMANAGARA','#0b57a4','#ffffff','road'],
['s_cha',512,160,'ಚನ್ನಪಟ್ಟಣ','CHANNAPATNA','#0b57a4','#ffffff','road'],
['s_man',512,160,'ಮಂಡ್ಯ','MANDYA','#0b57a4','#ffffff','road'],
['s_srp',512,160,'ಶ್ರೀರಂಗಪಟ್ಟಣ','SRIRANGAPATNA','#0b57a4','#ffffff','road'],
['s_nel',512,160,'ನೆಲಮಂಗಲ','NELAMANGALA','#0b57a4','#ffffff','road'],
['s_tum',512,160,'ತುಮಕೂರು','TUMAKURU','#0b57a4','#ffffff','road'],
['s_chi',512,160,'ಚಿತ್ರದುರ್ಗ','CHITRADURGA','#0b57a4','#ffffff','road'],
['s_hos',512,160,'ಹೊಸಪೇಟೆ','HOSAPETE','#0b57a4','#ffffff','road'],
['s_has',512,160,'ಹಾಸನ','HASSAN','#0b57a4','#ffffff','road'],
['s_skl',512,160,'ಸಕಲೇಶಪುರ','SAKLESHPUR','#0b57a4','#ffffff','road'],
['s_shi',512,160,'ಶಿರಾಡಿ ಘಾಟ್','SHIRADI GHAT','#0b57a4','#ffffff','road'],
['s_hebbal',512,160,'ಹೆಬ್ಬಾಳ','HEBBAL','#0b7a3b','#ffffff','road'],
['s_kia',512,160,'ಕೆಂಪೇಗೌಡ ವಿಮಾನ ನಿಲ್ದಾಣ','KEMPEGOWDA AIRPORT','#0b57a4','#ffffff','road'],
['s_white',512,160,'ವೈಟ್‌ಫೀಲ್ಡ್','WHITEFIELD','#0b7a3b','#ffffff','road'],
['s_yesh',512,160,'ಯಶವಂತಪುರ','YESHWANTHPUR','#0b7a3b','#ffffff','road'],
['s_jaya',512,160,'ಜಯನಗರ','JAYANAGAR','#0b7a3b','#ffffff','road'],
['s_ecity',512,160,'ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಸಿಟಿ','ELECTRONIC CITY','#0b7a3b','#ffffff','road'],
['s_hsr',512,160,'ಎಚ್.ಎಸ್.ಆರ್. ಲೇಔಟ್','HSR LAYOUT','#0b7a3b','#ffffff','road'],
['s_banner',512,160,'ಬನ್ನೇರುಘಟ್ಟ','BANNERGHATTA','#0b7a3b','#ffffff','road'],
['s_rve',512,160,'ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಸಿಟಿ','ELECTRONIC CITY, VIA RV ROAD','#0b7a3b','#ffffff','road'],
['s_dav',512,160,'ದಾವಣಗೆರೆ','DAVANAGERE','#0b57a4','#ffffff','road'],
['s_hub',512,160,'ಹುಬ್ಬಳ್ಳಿ','HUBBALLI','#0b57a4','#ffffff','road'],
['s_dwd',512,160,'ಧಾರವಾಡ','DHARWAD','#0b57a4','#ffffff','road'],
['s_bel',512,160,'ಬೆಳಗಾವಿ','BELAGAVI','#0b57a4','#ffffff','road'],
['s_kolh',512,160,'ಕೊಲ್ಹಾರ','KOLHAR','#0b57a4','#ffffff','road'],
['s_vij',512,160,'ವಿಜಯಪುರ','VIJAYAPURA','#0b57a4','#ffffff','road'],
['s_yel',512,160,'ಯಲ್ಲಾಪುರ ಘಾಟ್','YELLAPURA GHAT','#0b57a4','#ffffff','road'],
['s_kar',512,160,'ಕಾರವಾರ','KARWAR','#0b57a4','#ffffff','road'],
['s_gok',512,160,'ಗೋಕರ್ಣ','GOKARNA','#0b57a4','#ffffff','road'],
['s_mur',512,160,'ಮುರುಡೇಶ್ವರ','MURUDESHWARA','#0b57a4','#ffffff','road'],
['s_udu',512,160,'ಉಡುಪಿ','UDUPI','#0b57a4','#ffffff','road'],
['s_ulsoor',512,160,'ಹಲಸೂರು','ULSOOR','#0b7a3b','#ffffff','road'],
['s_raja',512,160,'ರಾಜಾಜಿನಗರ','RAJAJINAGAR','#0b7a3b','#ffffff','road'],
['s_bell',512,160,'ಬೆಳ್ಳಂದೂರು','BELLANDUR','#0b7a3b','#ffffff','road'],
['s_jp',512,160,'ಜೆ.ಪಿ. ನಗರ','JP NAGAR','#0b7a3b','#ffffff','road'],
['s_kush',512,160,'ಕುಶಾಲನಗರ','KUSHALNAGAR','#0b57a4','#ffffff','road'],
['s_mad',512,160,'ಮಡಿಕೇರಿ, ಕೊಡಗು','MADIKERI, COORG','#0b57a4','#ffffff','road'],
['s_blu',512,160,'ಬೇಲೂರು','BELUR','#0b57a4','#ffffff','road'],
['s_ckm',512,160,'ಚಿಕ್ಕಮಗಳೂರು','CHIKKAMAGALURU','#0b57a4','#ffffff','road'],
['s_smg',512,160,'ಶಿವಮೊಗ್ಗ','SHIVAMOGGA','#0b57a4','#ffffff','road'],
['s_jog',512,160,'ಜೋಗ ಜಲಪಾತ','JOG FALLS','#0b57a4','#ffffff','road'],
['s_kus',512,160,'ಕುಷ್ಟಗಿ','KUSHTAGI','#0b57a4','#ffffff','road'],
['s_bad',512,160,'ಬಾದಾಮಿ','BADAMI','#0b57a4','#ffffff','road'],
['s_jev',512,160,'ಜೇವರ್ಗಿ','JEVARGI','#0b57a4','#ffffff','road'],
['s_klb',512,160,'ಕಲಬುರಗಿ','KALABURAGI','#0b57a4','#ffffff','road'],
['s_hum',512,160,'ಹುಮನಾಬಾದ್','HUMNABAD','#0b57a4','#ffffff','road'],
['s_bid',512,160,'ಬೀದರ್','BIDAR','#0b57a4','#ffffff','road'],
['s_dvh',512,160,'ದೇವನಹಳ್ಳಿ','DEVANAHALLI','#0b57a4','#ffffff','road'],
['s_nandi',512,160,'ನಂದಿ ಬೆಟ್ಟ','NANDI HILLS','#0b57a4','#ffffff','road'],
['s_hsk',512,160,'ಹೊಸಕೋಟೆ','HOSKOTE','#0b57a4','#ffffff','road'],
['s_kol',512,160,'ಕೋಲಾರ','KOLAR','#0b57a4','#ffffff','road'],
['theatre',512,128,'ರಂಗಮಂದಿರ','JP NAGAR THEATRE','#1b1030','#ffd36b','shop'],
['benne',512,128,'ದಾವಣಗೆರೆ ಬೆಣ್ಣೆ ದೋಸೆ','DAVANAGERE BENNE DOSE','#f2b632','#6b1410','shop'],
['pedha',512,128,'ಧಾರವಾಡ ಪೇಡ','DHARWAD PEDHA','#6b3f1d','#ffe2b0','shop'],
['kunda',512,128,'ಬೆಳಗಾವಿ ಕುಂದಾ','BELAGAVI KUNDA','#7a0f45','#ffd98a','shop'],
['ilkal',512,128,'ಇಳಕಲ್ ಸೀರೆಗಳು','ILKAL SAREES','#1d3a78','#ffd36b','shop'],
['jolada',512,128,'ಜೋಳದ ರೊಟ್ಟಿ ಊಟ','JOLADA ROTTI MEALS','#1f7a3d','#ffe27a','shop'],
['hubstn',512,128,'ಎಸ್‌ಎಸ್‌ಎಸ್ ಹುಬ್ಬಳ್ಳಿ','SSS HUBBALLI JUNCTION','#f2c21a','#111111','shop'],
['yeshstn',512,128,'ಯಶವಂತಪುರ ಜಂಕ್ಷನ್','YESVANTPUR JUNCTION','#f2c21a','#111111','shop'],
['jncom',512,128,'ಜಯನಗರ ೪ನೇ ಬ್ಲಾಕ್','JAYANAGAR 4TH BLOCK','#0f4c5c','#fff3d6','shop'],
['stad',512,128,'ಕ್ರಿಕೆಟ್ ಕ್ರೀಡಾಂಗಣ','CRICKET STADIUM','#0f172a','#ffd36b','shop'],
['bfly',512,128,'ಚಿಟ್ಟೆ ಉದ್ಯಾನ','BUTTERFLY PARK','#1f7a3d','#fff6c9','shop'],
['bpark',512,128,'ಬನ್ನೇರುಘಟ್ಟ ಜೈವಿಕ ಉದ್ಯಾನ','BANNERGHATTA BIOLOGICAL PARK','#3b2414','#ffe9b8','shop'],
['lib',512,128,'ಕೇಂದ್ರ ಗ್ರಂಥಾಲಯ','STATE CENTRAL LIBRARY','#7a1c1c','#fff1dc','shop'],
['cowork',512,128,'ಕೆಲಸದ ಗೂಡು','THE WORK NEST','#1d1147','#7df9ff','shop'],
['ppark',512,128,'ಬಡಾವಣೆ ಉದ್ಯಾನ','NEIGHBOURHOOD PARK','#0b7a3b','#ffffff','shop'],
['checkin',512,128,'ಚೆಕ್-ಇನ್','CHECK-IN','#f2c21a','#111111','shop'],
['ecexp',512,128,'ಎತ್ತರಿಸಿದ ಹೆದ್ದಾರಿ','ELEVATED EXPRESSWAY','#0b57a4','#ffffff','shop'],
['tow',256,64,'','TOWING','#ffd500','#111111','led2'],
['lab',384,96,'ನಮ್ಮ ರೋಬೋ ಲ್ಯಾಬ್','NAMMA ROBO LAB','#1b1147','#7df9ff','shop'],
['dnd',384,96,'ಮೀಟಿಂಗ್ ನಡೀತಿದೆ','IN A MEETING, DO NOT DISTURB','#c3121f','#ffffff','shop'],
['s_rvc',512,160,'ಹಸಿರು ಮಾರ್ಗಕ್ಕೆ ಇಲ್ಲಿ ಬದಲಿಸಿ','RV ROAD, CHANGE FOR GREEN LINE','#5b2a86','#ffffff','road'],
['s_rvs',512,160,'ಸಿಲ್ಕ್ ಬೋರ್ಡ್','SILK BOARD, VIA RV ROAD','#0b7a3b','#ffffff','road'],
['s_hpt',512,160,'ಹೊಸಪೇಟೆ ಜಂಕ್ಷನ್ ಬಸ್','BUS TO HOSAPETE JUNCTION','#0b57a4','#ffffff','road'],
['s_train',512,160,'ಬೆಂಗಳೂರು ರೈಲು','TRAIN TO BENGALURU','#0b57a4','#ffffff','road'],
['nuts',512,128,'ಕಡಲೆಕಾಯಿ','GROUNDNUTS','#8a4f1d','#ffe9b8','shop'],
['gandhi',512,128,'ಗಾಂಧಿ ಬಜಾರ್ ಹೂಗಳು','GANDHI BAZAAR FLOWERS','#1f7a3d','#fff6c9','shop'],
['lodge',512,128,'ವಸತಿ ಗೃಹ','MAJESTIC LODGE','#1746a2','#ffffff','shop'],
['citystn',512,128,'ಕೆಎಸ್‌ಆರ್ ಬೆಂಗಳೂರು','KSR BENGALURU','#f2c21a','#111111','shop'],
['cafe',512,128,'ಮೋಡ ಕೆಫೆ','MODA CAFE','#143d33','#ffe9c8','shop'],
['boutq',512,128,'ನಮ್ಮ ಬೊಟಿಕ್','NAMMA BOUTIQUE','#f7f1e6','#7a0f45','shop'],
['startup',512,128,'ಕೋಡ್ ಕೋರಮಂಗಲ','CODE KORAMANGALA','#1d1147','#7df9ff','shop'],
['beedi',512,128,'ತಿಂಡಿ ಬೀದಿ','THINDI BEEDI','#ff7a1a','#ffffff','shop'],
['truck',512,128,'ರುಚಿ ಗಾಡಿ','RUCHI FOOD TRUCK','#00a884','#ffffff','shop'],
['music',512,128,'ಲೈವ್ ಮ್ಯೂಸಿಕ್ ಕೆಫೆ','LIVE MUSIC CAFE','#1b1030','#ff5fd2','shop'],
['oldbk',512,128,'ಹಳೆ ಪುಸ್ತಕಗಳು','SECOND-HAND BOOKS','#6b1410','#ffe9b8','shop'],
['campus',512,128,'ಎಲೆಕ್ಟ್ರಾನಿಕ್ ಸಿಟಿ','ELECTRONIC CITY','#0f172a','#7df9ff','shop'],
['toys',512,128,'ಚನ್ನಪಟ್ಟಣ ಗೊಂಬೆಗಳು','CHANNAPATNA TOYS','#ffd500','#b3261e','shop'],
['vada',512,128,'ಮದ್ದೂರು ವಡೆ','MADDUR VADA','#b3261e','#ffe9b8','shop'],
['dhaba',512,128,'ಹೆದ್ದಾರಿ ಊಟ','HIGHWAY MEALS','#1f7a3d','#ffe27a','shop'],
['estate',512,128,'ಕಾಫಿ ಎಸ್ಟೇಟ್','COFFEE ESTATE','#3b2414','#ffd98a','shop'],
['bend',512,128,'ತಿರುವು, ಎಚ್ಚರ','SHARP BEND AHEAD','#ffd500','#111111','shop'],
['slow',256,256,'ನಿಧಾನ','SLOW','#ffffff','#111111','tri'],
['arrowL',256,256,'','','#ffd500','#111111','al'],['arrowR',256,256,'','','#ffd500','#111111','ar'],
['up',256,256,'','','#00b7ff','#ffffff','up'],
['busstop',384,128,'ಬಸ್ ನಿಲ್ದಾಣ','BUS STOP','#1746a2','#ffffff','shop'],
['itpark',512,160,'ನಮ್ಮ ಟೆಕ್ ಪಾರ್ಕ್','NAMMA TECH PARK','#0f172a','#7df9ff','shop'],
['vidhana',512,128,'ವಿಧಾನ ಸೌಧ','VIDHANA SOUDHA','#4a3a22','#ffe6b0','shop'],
['plate',192,64,'','KA 01 BOT 7','#ffffff','#111111','led2'],['platey',192,64,'','KA 05 AUTO','#ffd500','#111111','led2'],
['autoback',384,128,'ಸ್ವಲ್ಪ ಅಡ್ಜಸ್ಟ್ ಮಾಡಿ','SWALPA ADJUST MAADI','#0b7a3b','#ffd500','shop'],
['chev',512,64,'','','#ffd500','#111','chev'],['chevb',512,64,'','','#1746a2','#fff','chev'],
['gully',512,128,'ಸಣ್ಣ ಓಣಿ','SIDE STREET','#7a3b8f','#ffffff','shop'],['h_hall',512,128,'ಮಾರುಕಟ್ಟೆ','MARKET HALL','#7a1f2b','#ffe2a8','shop'],['h_mall',512,128,'ಮಾಲ್','CITY MALL','#1d1630','#ffd27a','shop'],['h_term',512,128,'ನಿರ್ಗಮನ','DEPARTURES','#14202c','#ffc56a','shop'],
// later signs: each has a fixed empty spot (last two numbers), so that no other sign moves and no model has to be made again
['ug_krm',436,122,'ಕೆ.ಆರ್. ಮಾರುಕಟ್ಟೆ','KR MARKET','#0b6b38','#ffffff','shop',1607,423],['ug_ckp',416,104,'ಚಿಕ್ಕಪೇಟೆ','CHICKPETE','#0b6b38','#ffffff','shop',792,4616],['ug_maj',384,104,'ಮೆಜೆಸ್ಟಿಕ್','MAJESTIC','#0b6b38','#ffffff','shop',5,1200],['s_tube',396,88,'ಹಸಿರು ಮಾರ್ಗ','GREEN LINE','#0a8f4a','#ffffff','shop',5,4328],['ug_exit',352,88,'ನಿರ್ಗಮನ','WAY OUT','#ffcf1a','#17191d','shop',820,4503],
['s_mdr',384,120,'ಮದ್ದೂರು','MADDUR','#0b57a4','#ffffff','road',2,4606],['vadas',384,120,'ಮದ್ದೂರು ವಡೆ','MADDUR VADA','#7a1f2b','#ffe9b8','shop',398,4606],['bella',384,120,'ಆಲೆಮನೆ ಬೆಲ್ಲ','FRESH JAGGERY','#5a3414','#ffd98a','shop',1610,4590],['stork',384,120,'ಕೊಕ್ಕರೆ ಬೆಳ್ಳೂರು','KOKKARE BELLUR','#1f6b3a','#ffffff','road',1214,4590],
];
const W=2048; let x=0,y=0,rh=0; const rects={}; const P=5;
const SMALL=new Set('medical theatre robots fruit hotel cinema lodge campus icecream coast mysilk sandal startup beedi work citystn cafe benne pedha kunda ilkal jolada hubstn yeshstn jncom stad bfly bpark lib cowork ppark checkin ecexp water tender dosacart chai nuts truck banana boat oldbk music toys vada dhaba estate bend'.split(' '));for(const s of S){if(s[7]=='road'){s[1]=398;s[2]=125}else if(s[7]=='bill'&&s[1]==512){s[1]=398;s[2]=199}else if(s[1]==512&&SMALL.has(s[0])){s[1]=398;s[2]=100}else if(s[1]==512)s[1]=500}const LATE=new Set(['gully','h_hall','h_mall','h_term']); /* added later: packed last, so the older signs keep their places */ for(const s of S)if(LATE.has(s[0])){s[1]=398;s[2]=100} const list=[...S].sort((a,b)=>LATE.has(a[0])-LATE.has(b[0])||b[2]-a[2]||b[1]-a[1]); let html='';
const sky=[[0,0,W]]; const place=(w,h)=>{let b=null;for(let i=0;i<sky.length;i++){const x0=sky[i][0];if(x0+w>W)break;let yy=0;for(let j=i;j<sky.length&&sky[j][0]<x0+w;j++)yy=Math.max(yy,sky[j][1]);if(!b||yy+h<b[1]+h&&yy<b[1])b=[x0,yy]}const [x0,y0]=b;const n=[];for(const [a,t,e] of sky){if(e<=x0||a>=x0+w){n.push([a,t,e]);continue}if(a<x0)n.push([a,t,x0]);if(e>x0+w)n.push([x0+w,t,e])}n.push([x0,y0+h,x0+w]);n.sort((p,q)=>p[0]-q[0]);sky.length=0;sky.push(...n);return b};
list.sort((a,b)=>(a.length>8)-(b.length>8)); for(const s of list){const [id,w,h,kn,en,bg,fg,st]=s; const [px,py]=s.length>8?[s[8]-P+2,s[9]-P]:place(w+P*2,h+P*2); const X=px+P,Y=py+P; y=Math.max(y,py+h+P*2);
 rects[id]=[X,Y,w,h];
 const txt=(k,e,ks,es,al='center')=>`<div style="display:flex;flex-direction:column;align-items:${al};justify-content:center;height:100%;line-height:1">${k?`<div class=fit style="font-size:${ks}px;font-weight:800;padding-top:.12em">${k}</div>`:''}${e?`<div class=fit style="font-size:${es}px;font-weight:700;letter-spacing:.04em;margin-top:${k?.045*h:0}px;padding-top:.1em">${e}</div>`:''}</div>`;
 let inner='',extra='';
 if(st=='shop')inner=txt(kn,en,h*.42,h*.215),extra=`box-shadow:inset 0 0 0 ${h*.045}px ${fg}cc`;
 if(st=='road')inner=txt(kn,en,h*.4,h*.28),extra=`box-shadow:inset 0 0 0 5px ${bg},inset 0 0 0 9px ${fg}`;
 if(st=='bill')inner=txt(kn,en,h*.3,h*.13),extra=`background:radial-gradient(circle at 18% 120%,#ffffff40 0 28%,transparent 29%),radial-gradient(circle at 95% -10%,#ffffff30 0 34%,transparent 35%),${bg}`;
 if(st=='logo')inner=txt(kn,en,h*.42,h*.24);
 if(st=='led')inner=txt('',kn?kn+'  '+en:en,0,h*.5),extra=`background-image:radial-gradient(${bg} 35%,transparent 36%);background:${bg}`;
 if(st=='led2')inner=txt('',en,0,h*.7),extra=`box-shadow:inset 0 0 0 3px ${fg}`;
 const svg=(b)=>`<svg viewBox="0 0 100 100" width=100% height=100%>${b}</svg>`;
 if(st=='tri')inner=svg(`<path d="M50 8L95 88H5Z" fill="#fff" stroke="#d11" stroke-width="9" stroke-linejoin="round"/>`)+`<div style="position:absolute;inset:44% 0 0 0;text-align:center;font-weight:800;font-size:38px;line-height:1">${kn}<br>${en}</div>`;
 if(st=='al')inner=svg(`<path d="M62 14L26 50L62 86V64H86V36H62Z" fill="${fg}"/>`);
 if(st=='ar')inner=svg(`<path d="M38 14L74 50L38 86V64H14V36H38Z" fill="${fg}"/>`);
 if(st=='up')inner=svg(`<path d="M50 12L86 48H64V88H36V48H14Z" fill="${fg}"/>`);
 if(st=='chev')extra=`background:repeating-linear-gradient(115deg,${bg} 0 34px,${fg} 34px 68px)`;
 html+=`<div class=s style="left:${X}px;top:${Y}px;width:${w}px;height:${h}px;background:${bg};color:${fg};${extra}">${inner}</div>`;}
const H=y; console.log('atlas height',H); const AH=4736; if(H>AH)throw 'too tall';
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}); const p=await b.newPage(); await p.setViewport({width:W,height:AH});
await p.setContent(`<style>${['kannada','latin'].flatMap(s=>[500,700,800].map(w=>face(s,w))).join('')}body{margin:0;background:#888;font-family:Baloo}.s{position:absolute;overflow:hidden;box-sizing:border-box}.fit{white-space:nowrap}</style>${html}`);
await p.evaluate(async()=>{await document.fonts.ready;for(const s of document.querySelectorAll('.s'))for(const f of s.querySelectorAll('.fit')){const m=s.clientWidth*.9;if(f.scrollWidth>m)f.style.fontSize=parseFloat(f.style.fontSize)*m/f.scrollWidth+'px'}});
await new Promise(r=>setTimeout(r,400));
await p.screenshot({path:'docs/assets/signs.webp',type:'webp',quality:92}); await p.screenshot({path:'/tmp/signs.png'});
// silk: butas and zari stripes. R = base tint mask, drawn neutral so skins can tint it; gold stays gold via the G/B channel trick in-game
await p.setViewport({width:512,height:512});
const buta=(x,y,r,s)=>`<g transform="translate(${x} ${y}) rotate(${r}) scale(${s})"><path d="M0-30C16-22 22-2 12 14C4 26-16 24-18 8C-19-4-8-10-2-4C3 2-2 9-7 7" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="0" cy="9" r="4" fill="#fff"/></g>`;
let bt='';for(let i=0;i<4;i++)for(let j=0;j<4;j++)bt+=buta(64+i*128+(j%2)*64-(j%2&&i==3?512:0),110+j*96,0,.95)+(j%2&&i==3?buta(64+i*128+64,110+j*96,0,.95):'');
await p.setContent(`<body style="margin:0;background:#000"><svg width=512 height=512>${bt}<rect y=0 width=512 height=44 fill="#fff"/><rect y=468 width=512 height=44 fill="#fff"/>${[...Array(16)].map((_,i)=>`<path d="M${i*32} 44l16 22l16-22z M${i*32} 468l16-22l16 22z" fill="#fff"/><path d="M${i*32+16} 6l10 16l-10 16l-10-16z M${i*32+16} 474l10 16l-10 16l-10-16z" fill="#000"/>`).join('')}</svg>`);
await p.screenshot({path:'docs/assets/silk.webp',type:'webp',quality:90}); await b.close();
const R={};for(const k in rects){const [X,Y,w,h]=rects[k];R[k]=[X/W,1-(Y+h)/AH,(X+w)/W,1-Y/AH]}
fs.mkdirSync('build',{recursive:true});fs.writeFileSync('build/signs.json',JSON.stringify(R));
