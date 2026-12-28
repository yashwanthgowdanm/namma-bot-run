/** One new rule every week, the same for everyone. Weeks start on Monday. */
export const EVENTS = [
  { id: 'moon', n: 'Moon Gravity', d: 'Jumps are long and slow, and tricks score three times.', g: .55, trick: 3 },
  { id: 'monsoon', n: 'Monsoon Week', d: 'The rain never stops, and every coin counts twice.', sky: 'rainy', coins: 2 },
  { id: 'coffee', n: 'Coffee Festival', d: 'Every power-up on the road is a Filter Coffee.', only: 'coffee' },
  { id: 'night', n: 'Night Owl', d: 'The sun has the week off. Power cuts are common, and points count one and a half times.', hour: 21.5, pts: 1.5, cuts: 1 },
  { id: 'gold', n: 'Golden Week', d: 'Twice as many coin trails.', gold: 1 },
  { id: 'drone', n: 'Drone Week', d: 'Dabba sends his drones from the start. Points count one and a half times.', drones: 1, pts: 1.5 },
  { id: 'rush', n: 'Rush Hour', d: 'A third more traffic, and points count one and a half times.', rows: 1.32, pts: 1.5 },
  { id: 'express', n: 'Express Week', d: 'Everything is a fifth faster, and points count one and a half times.', v: 1.2, pts: 1.5 },
];
/** Weeks since Monday, 5 January 1970, by the player's own calendar. */
export const weekNo = (d = new Date()) => Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5 - 4) / 7);
export const eventNow = (d) => EVENTS[((weekNo(d) % EVENTS.length) + EVENTS.length) % EVENTS.length];
export const daysLeft = (d = new Date()) => 7 - (d.getDay() + 6) % 7;
/** Three goals each week: points in one run, and what they pay. */
export const GOALS = [[5000, 60], [15000, 120], [40000, 250]];
