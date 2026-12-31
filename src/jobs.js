/** Rescue missions: carry something precious across the city, through real neighbouring areas. Stumbles and knocks shake it.
 *  They come in five sets of eight. Each one is a little longer, faster and busier than the one before. */
import { NEARBY, TRIPS, HOME } from './areas.js';
const J = (id, n, m, from, to, say, who, x = '') => ({ id, n, m, from, to, say, who, x });
export const JOBS = [
  // 1: around the old city
  J('med', 'Medicine for Ajji', 'pc_med', 'market', 'jaya', 'Ajji in Jayanagar has run out of her tablets.', 'Ajji\'s grandson'),
  J('flower', 'Garlands for the Temple', 'pc_flower', 'majestic', 'basava', 'The evening garlands are still at the bus stand.', 'The garland maker'),
  J('plant', 'A Sapling for the Park', 'pc_plant', 'jaya', 'park', 'A young tree from Jayanagar has a new home in Cubbon Park.', 'The gardener'),
  J('violin', 'A Violin for the Concert', 'pc_violin', 'ulsoor', 'jp', 'The curtain is about to go up, and the violin is in Ulsoor.', 'The violinist'),
  J('cell', 'Power for a Stranded Bot', 'pc_cell', 'indira', 'ecity', 'A cleaning robot has stopped on the way to Electronic City.', 'The robot\'s engineer', 'night'),
  J('rocket', 'The Science Fair Rocket', 'pc_rocket', 'church', 'white', 'Somebody left their rocket at home on the day of the science fair.', 'A young scientist'),
  J('sweets', 'Sweets for the Wedding', 'pc_sweets', 'lalbagh', 'malles', 'Two hundred guests, and not one Mysore pak in the hall.', 'The bride\'s uncle'),
  J('bag', 'The Forgotten Passport', 'pc_bag', 'market', 'kia', 'The flight leaves soon, and the passport is still at KR Market.', 'The traveller', 'clock'),
  // 2: into the evening
  J('cake', 'A Cake for Appu', 'pc_cake', 'koram', 'lalbagh', 'Appu turns six today. The candles are ready, the cake is not there.', 'Appu\'s mother', 'glass'),
  J('books', 'Books for the Library', 'pc_books', 'hsr', 'raja', 'A street library in Rajajinagar has more readers than books.', 'The librarian'),
  J('lamp', 'Brass Lamps for the Fair', 'pc_lamp', 'basava', 'ulsoor', 'The temple fair in Ulsoor needs its lamps before dark.', 'The lamp keeper', 'night'),
  J('trophy', 'The Missing Trophy', 'pc_trophy', 'malles', 'indira', 'The final is over, and the cup is still in Malleshwaram.', 'The team captain', 'clock'),
  J('saree', 'A Silk Saree for the Bride', 'pc_saree', 'jaya', 'yesh', 'She chose it months ago. The wedding is this evening.', 'The bride\'s sister', 'rain'),
  J('drum', 'The Mridangam', 'pc_drum', 'jp', 'malles', 'A concert in Malleshwaram, and the drum has only just been tuned.', 'The drummer'),
  J('frame', 'Thatha\'s Portrait', 'pc_frame', 'ecity', 'basava', 'The family photograph is back from repair, just in time for the reunion.', 'The eldest daughter', 'glass'),
  J('tiffin', 'Lunch for the Night Shift', 'pc_tiffin', 'raja', 'bell', 'Forty engineers in Bellandur, and one stack of tiffin boxes.', 'The shift manager', 'rush'),
  // 3: rain and rush hour
  J('camera', 'The Bird Watcher\'s Camera', 'pc_camera', 'mg', 'banner', 'A rare owl is sitting in Bannerghatta, and the camera is on MG Road.', 'The bird watcher'),
  J('kite', 'Kites for the Festival', 'pc_kite', 'hebbal', 'jp', 'The wind is perfect. The children are waiting on the ground.', 'The kite maker', 'rush'),
  J('post', 'Sixty Letters', 'pc_post', 'white', 'majestic', 'A bag of letters fell behind a shelf in 1998. They are going out today.', 'The postmaster', 'rain'),
  J('scope', 'The School Telescope', 'pc_scope', 'yesh', 'ecity', 'Saturn is out tonight, and the lens is freshly polished.', 'The science teacher', 'night'),
  J('med2', 'Insulin on Ice', 'pc_med', 'hsr', 'hebbal', 'It has to stay cold, and it has to be quick.', 'The nurse', 'clock'),
  J('plant2', 'The Last Jasmine', 'pc_plant', 'malles', 'ulsoor', 'One old jasmine plant, going back to the garden it came from.', 'The old gardener'),
  J('cake2', 'A Hundredth Birthday', 'pc_cake', 'white', 'jaya', 'Ajja is one hundred today, and his cake has ten layers.', 'Ajja himself', 'glass'),
  J('books2', 'Braille Books', 'pc_books', 'jp', 'indira', 'A new set for the reading room, some of it made by hand.', 'The teacher', 'rush'),
  // 4: the long roads of the city
  J('violin2', 'The Broken String', 'pc_violin', 'kia', 'basava', 'The soloist has landed, but her spare violin is still in Hebbal traffic.', 'The soloist', 'clock'),
  J('cell2', 'Power Cut at the Clinic', 'pc_cell', 'silk', 'yesh', 'The clinic is running on its last battery.', 'The doctor', 'night'),
  J('lamp2', 'Lights for the Lake', 'pc_lamp', 'market', 'bell', 'Tonight, a thousand lamps float on the water.', 'The lake warden', 'rain'),
  J('drum2', 'Drums for the Parade', 'pc_drum', 'banner', 'park', 'The parade begins at Cubbon Park, with or without its drums.', 'The band leader', 'rush'),
  J('trophy2', 'The Chess Cup', 'pc_trophy', 'ecity', 'malles', 'The youngest champion in the city, and an empty table.', 'The young champion', 'drones'),
  J('frame2', 'The Museum\'s Glass Plate', 'pc_frame', 'kia', 'market', 'A picture of the city from 1890, on glass as thin as a leaf.', 'The curator', 'glass'),
  J('saree2', 'Costumes for Opening Night', 'pc_saree', 'yesh', 'jp', 'Ranga Shankara opens in an hour. The actors have no costumes.', 'The director', 'clock'),
  J('rocket2', 'The Real Rocket Part', 'pc_rocket', 'white', 'yesh', 'One small part, for a very large rocket.', 'The rocket engineer', 'drones'),
  // 5: out of the city
  J('camera2', 'Sunrise at Nandi Hills', 'pc_camera', 'hebbal', 'nandi', 'The photographer went ahead. The camera did not.', 'The photographer', 'clock'),
  J('tiffin2', 'Breakfast for the Miners', 'pc_tiffin', 'indira', 'kol', 'The old mining families of Kolar are meeting after thirty years.', 'The organiser', 'rush'),
  J('post2', 'The Lost Love Letter', 'pc_post', 'majestic', 'banner', 'Written in Majestic in 1974, and never sent.', 'Somebody who waited', 'rain'),
  J('scope2', 'The Eclipse', 'pc_scope', 'mg', 'kia', 'Four minutes of darkness, and one telescope.', 'The astronomer', 'clock'),
  J('kite2', 'The Giant Kite', 'pc_kite', 'bell', 'raja', 'It took a whole street to build it. Mind the wires.', 'The whole street', 'rain'),
  J('sweets2', 'Mysore Pak for Mysuru', 'pc_sweets', 'market', 'mysuru', 'Somebody in Bengaluru says theirs is better. The palace would like to judge.', 'The palace cook', 'glass'),
  J('flower2', 'Coffee Blossom Honey', 'pc_flower', 'malles', 'ckm', 'A basket of blossoms has to go back to the hills that grew it.', 'The coffee grower', 'rain'),
  J('bag2', 'The First OTP', 'pc_bag', 'ecity', 'park', 'Inside is the very first OTP, printed on paper. Dabba must never see it.', 'Nobody is allowed to say', 'drones'),
];
/** Extra conditions, and what they do to the run. */
export const RULES = { '': ['', {}], glass: ['Fragile: every knock counts double', { frail: 2 }], rain: ['Pouring rain', { sky: 'rainy' }], night: ['After dark, with power cuts', { hour: 21.5, cuts: 1 }], clock: ['Against the clock: being late costs a star', { timed: 1 }], drones: ['Dabba\'s drones are out', { drones: 1 }], rush: ['Rush hour', { rows: 1.22 }] };
export const SETS = ['Old City', 'Evening', 'Rush Hour', 'Long Roads', 'Far Away'];
const seedOf = (s) => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 2147483647, 7);
/** The way there: a walk of the right length through neighbours, never twice through the same place. */
export function wayOf(j) {
  if (j.r) return j.r; const i = JOBS.indexOf(j); if (!HOME.includes(j.to)) return j.r = TRIPS[j.to]; const want = 5 + Math.floor(i / 9); let s = seedOf(j.id), best = null; const R = () => (s = s * 16807 % 2147483647) / 2147483647, ok = (z) => HOME.includes(z) && z !== 'metro';
  const go = (p, n) => { const z = p[p.length - 1]; if (p.length === n) { if (z === j.to) best = p; return !!best; } if (z === j.to) return false; for (const k of NEARBY(z).filter((k) => ok(k) && !p.includes(k)).map((k) => [R(), k]).sort((a, b) => a[0] - b[0])) if (go([...p, k[1]], n)) return true; return false; };
  for (const n of [want, want + 1, want - 1, want + 2, want - 2, want + 3, want - 3, 3, 2]) if (n > 1 && go([j.from], n)) break; return j.r = best || [j.from, j.to];
}
/** Blocks of 20 m for each area on the way. */
export const legsOf = (j) => { const r = wayOf(j), i = JOBS.indexOf(j); const mid = r.length < 6 ? Math.max(16, Math.ceil((56 + i) / (r.length - 2))) : 16; return r.map((_, k) => k === r.length - 1 ? 16 : k ? mid + (i + k) % 4 + Math.floor(i / 14) : 15); };
export const metres = (j) => Math.round(legsOf(j).reduce((a, n) => a + n * 20, 0) / 50) * 50;
/** How hard number i is, on top of the player's own difficulty setting. */
export const hard = (j) => { const d = JOBS.indexOf(j) / (JOBS.length - 1), X = RULES[j.x][1]; return { ...X, v: .97 + .23 * d, rows: (X.rows || 1) * (.95 + .27 * d), lv: 2.1 * d, early: 40 + 75 * d, shake: 14 + 10 * d }; };
export const starsOf = (care, late) => Math.max(1, (care >= 85 ? 3 : care >= 50 ? 2 : 1) - (late ? 1 : 0));
/** The first delivery and each extra star pay; repeats pay a little. Later missions pay more. */
export const payOf = (i, st, had) => had ? 25 * st + 5 * i + Math.max(0, st - had) * (50 + 5 * i) : 60 * st + i * 12;
/** What people say when it is in their hands. */
export const THANKS = [['ತುಂಬಾ ಥ್ಯಾಂಕ್ಸ್!', 'Thank you so much!'], ['ಸರಿಯಾದ ಸಮಯಕ್ಕೆ ಬಂದ್ರಿ!', 'You came just in time!'], ['ನೀವೇ ನಮ್ಮ ಹೀರೋ!', 'You are Namma Hero!'], ['ಒಂದು ಚೂರೂ ಹಾಳಾಗಿಲ್ಲ!', 'Not a scratch on it!'], ['ಎಷ್ಟು ಜೋಪಾನವಾಗಿ ತಂದ್ರಿ!', 'You carried it so carefully!'], ['ನಂಬೋಕೇ ಆಗ್ತಿಲ್ಲ!', 'I cannot believe it!'], ['ದೇವರು ಒಳ್ಳೇದು ಮಾಡ್ಲಿ!', 'Bless you!'], ['ಇನ್ನೇನು ಚಿಂತೆ ಇಲ್ಲ!', 'Nothing to worry about now!']];
