/** Rescue missions: carry something precious across the city, through real neighbouring areas. Stumbles and knocks shake it. */
export const JOBS = [
  { id: 'med', n: 'Medicine for Ajji', m: 'pc_med', r: ['market', 'lalbagh', 'jaya'], say: 'Ajji in Jayanagar has run out of her tablets.', who: 'Ajji\'s grandson', kn: ['ತುಂಬಾ ಥ್ಯಾಂಕ್ಸ್!', 'Thank you so much!'] },
  { id: 'flower', n: 'Garlands for the Temple', m: 'pc_flower', r: ['majestic', 'market', 'basava'], say: 'The evening garlands are still at the market.', who: 'The garland maker', kn: ['ಹೂವು ಫ್ರೆಶ್ ಆಗಿದೆ!', 'The flowers are still fresh!'] },
  { id: 'plant', n: 'A Sapling for the Park', m: 'pc_plant', r: ['lalbagh', 'market', 'park'], say: 'A young tree from Lalbagh has a new home in Cubbon Park.', who: 'The gardener', kn: ['ಒಂದು ಮರ ಜಾಸ್ತಿ ಆಯ್ತು!', 'One more tree for the city!'] },
  { id: 'violin', n: 'A Violin for the Concert', m: 'pc_violin', r: ['basava', 'jaya', 'jp'], say: 'The curtain is about to go up, and the violin is in Basavanagudi.', who: 'The violinist', kn: ['ಕಚೇರಿ ಶುರು ಮಾಡೋಣ!', 'Let the concert begin!'] },
  { id: 'cell', n: 'Power for a Stranded Bot', m: 'pc_cell', r: ['koram', 'silk', 'ecity'], say: 'A cleaning robot has stopped on the way to Electronic City.', who: 'The stranded bot\'s engineer', kn: ['ಮತ್ತೆ ಆನ್ ಆಯ್ತು!', 'It is running again!'] },
  { id: 'rocket', n: 'The Science Fair Rocket', m: 'pc_rocket', r: ['ulsoor', 'indira', 'white'], say: 'Somebody left their rocket at home on the day of the science fair.', who: 'A young scientist', kn: ['ಫಸ್ಟ್ ಪ್ರೈಜ್ ಬರತ್ತೆ!', 'It will win first prize!'] },
  { id: 'sweets', n: 'Sweets for the Wedding', m: 'pc_sweets', r: ['raja', 'yesh', 'malles'], say: 'Two hundred guests, and not one Mysore pak in the hall.', who: 'The bride\'s uncle', kn: ['ಮದುವೆ ಊಟ ಪೂರ್ತಿ ಆಯ್ತು!', 'Now the wedding lunch is complete!'] },
  { id: 'bag', n: 'The Forgotten Passport', m: 'pc_bag', r: ['majestic', 'malles', 'hebbal', 'kia'], say: 'The flight leaves soon, and the passport is still at the bus stand.', who: 'The traveller', kn: ['ಫ್ಲೈಟ್ ಸಿಗತ್ತೆ!', 'I will make the flight!'] },
];
export const starsOf = (care) => care >= 85 ? 3 : care >= 50 ? 2 : 1;
/** The first delivery and each extra star pay; repeats pay a little. */
export const payOf = (i, st, had) => had ? 30 * st + Math.max(0, st - had) * 60 : 60 * st + i * 10;
