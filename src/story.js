/** The Four Digits: a mystery in twenty chapters. The order is real, the address is real, but the code went to a telephone nobody has used for years.
 *  Every chapter runs along real roads, hides three clue letters, and ends with somebody who knows a little more. */
export const PARTS = ['The Wrong Number', 'Hills and Mist', 'Old Stones', 'The Far North', 'Down to the Sea'];
const D = 'Dabba', Y = 'You', C = 'The Creator';
/** id, title, route, rules of the road, who waits at the end (street person number), what is said before and after, and the digit found, if any. */
const S = (id, n, r, ev, who, a, b, digit) => ({ id, n, r: r.split(' '), ev, who, a, b, digit });
export const CHAPTERS = [
  S('c1', 'Nobody Knows the Code', 'mg church park market', {}, 8, [[D, 'I sent the OTP. It says Delivered. So who has it?'], [Y, 'Not me. Let me see that number.'], [D, 'I may only show it to the person who has the OTP.']],
    [['Phone Repairer', 'This number? I mended that phone in 1998. It belonged to a lady in Basavanagudi.'], [Y, 'An order sent to a phone that old?']]),
  S('c2', 'The Lady with the Telephone', 'market basava jaya jp', { sky: 'rainy' }, 6, [[D, 'It is raining on the dosa box.'], [Y, 'Then run faster.']],
    [['Neighbour', 'Savitri Amma? She moved away long ago. The Creator you speak of is her granddaughter.'], [Y, 'So the order went to her grandmother\'s number.'], ['Neighbour', 'She left a photograph for whoever came asking.']]),
  S('c3', 'Four Friends', 'jp jaya lalbagh market majestic', { hour: 19.5 }, 13, [[Y, 'Four young people in a photograph, and one of them is Savitri Amma.'], [D, 'Which of them has my OTP?']],
    [['Station Master', 'I know this picture. It was taken here, on Platform One. They promised to meet again, and each kept a piece of a secret.'], [Y, 'Four friends, and a code with four digits.']]),
  S('c4', 'Under the Founder', 'majestic malles hebbal kia', { rows: 1.12 }, 4, [[Y, 'The Creator flew out this morning. Maybe she left something at the airport.'], [D, 'Kempegowda will be watching us, so no cheating.']],
    [['Airport Guard', 'A letter was left at the foot of the statue. It says: start in Mysuru, with the doll maker.'], [D, 'Mysuru! That is not in my delivery area.']]),
  S('c5', 'The Doll Maker', 'market ram cha mdr man srp mysuru', {}, 1, [[D, 'I have asked for a bigger delivery area. They are thinking about it.'], [Y, 'Try to keep up.']],
    [['Doll Maker', 'Savitri painted these with me when we were girls. Look under the smallest doll.'], [Y, 'A number one, carved in the wood.'], ['Doll Maker', 'The first digit is one. The next friend went up into the hills.']], 1),
  S('c6', 'Coffee and Cloud', 'mysuru kush mad', { sky: 'rainy', lv: .5 }, 5, [[Y, 'The road climbs from here.'], [D, 'I do not have a gear for up.']],
    [['Coffee Grower', 'Thimmaiah? He planted half this hill, and then took a job with the post. Ask in Chikkamagaluru.']]),
  S('c7', 'The Postman\'s Bag', 'mad kush mysuru has blu ckm', { lv: .5 }, 11, [[D, 'He carried letters? I carry lunch. We are the same, really.'], [Y, 'He knocked. You chase.']],
    [['Postmistress', 'He walked to Jog Falls every monsoon to post one letter. Nobody ever saw the address.'], [Y, 'Then that is where we go.']]),
  S('c8', 'Where Four Falls Meet', 'ckm smg jog', { sky: 'rainy', rows: 1.1, lv: .6 }, 3, [[Y, 'Four falls, four friends.'], [D, 'Four digits! I am getting good at this.']],
    [['Old Postman', 'You found me. I wrote to Savitri every year and never sent one. Here, the second digit is nine.'], [Y, 'Why did you all hide a number?'], ['Old Postman', 'So that we would have to meet again to use it.']], 9),
  S('c9', 'The Fort After Dark', 'jog smg chi', { hour: 21.5, cuts: 1, lv: .7 }, 7, [[D, 'I have a message from the office. If this order is not delivered soon, they will switch me off.'], [Y, 'They cannot do that.'], [D, 'I am an old model.']],
    [['Fort Guide', 'The third friend was a stone carver. He went north to Hampi to mend what was broken.'], [Y, 'Dabba, stay close. We will finish this.']]),
  S('c10', 'The Second Tin', 'chi hos hampi', { rows: 1.12, lv: .8 }, 13, [[Y, 'What is under the dosa tin?'], [D, 'Another tin. It has a lock with four wheels. I thought everyone knew.'], [Y, 'You might have said.']],
    [['Site Guard', 'That lock is Rangappa\'s work. He carves at Badami now, near the caves.'], [Y, 'So the code opens the tin as well.']]),
  S('c11', 'The Stone Carver', 'hampi hos kus bad', { v: 1.05, lv: .9 }, 5, [[D, 'How old is this road?'], [Y, 'Older than both of us. Mind the boulders.']],
    [['Rangappa', 'I made that lock with my first wages. My number is five, for the five of us.'], [Y, 'The photograph shows four.'], ['Rangappa', 'The fifth was holding the camera.']], 5),
  S('c12', 'The Dome That Answers', 'bad vij', { v: 1.08, lv: 1 }, 10, [[Y, 'A fifth friend. Who was behind the camera?'], [D, 'At Vijayapura there is a dome that repeats everything you say. Let us ask it.']],
    [['Dome Keeper', 'Whisper on one side and you hear it on the other. A photographer lived here. She married and moved to Bidar.'], [D, 'I said OTP to the dome. It said OTP seven times.']]),
  S('c13', 'Eyes in the Sky', 'vij jev klb', { drones: 1, rows: 1.1, lv: 1.1 }, 8, [[D, 'Those drones are not mine. The office has sent them to take back the box.'], [Y, 'Then we do not stop for anyone.']],
    [['Fort Watchman', 'Machines came asking about a parcel. I told them you went south.'], [Y, 'Thank you. We are going north.']]),
  S('c14', 'The Photographer', 'klb hum bid', { drones: 1, v: 1.08, lv: 1.2 }, 2, [[Y, 'This is as far north as the state goes.'], [D, 'My wheels are cold.']],
    [['The Photographer', 'I took the picture on the day the state became one. We were from Mysuru, Kodagu, Hampi, Bidar and the coast, and that day we were all from the same place.'], [Y, 'Which day was that?'], ['The Photographer', 'The first of November. The last digit is six. Now read all four together.']], 6),
  S('c15', 'Nineteen Fifty-Six', 'bid hum klb jev vij', { v: 1.1, rows: 1.12, lv: 1.3 }, 6, [[Y, 'One, nine, five, six. It was never just a number, it was the year.'], [D, 'Say it slowly, I am writing it down.'], [Y, 'Not yet. The code must come from the person who ordered.']],
    [['Weaver', 'Savitri came through last week with her granddaughter. They were going to Hubballi to hear an old song.']]),
  S('c16', 'The Queen\'s Circle', 'vij kolh hub', { hour: 18.4, v: 1.1, rows: 1.15, lv: 1.4 }, 9, [[D, 'The office says I have until tomorrow evening.'], [Y, 'Then tomorrow evening it is.']],
    [['Tea Seller', 'They sat right here, by Rani Chennamma. The old lady said she wanted to see the sea once more.'], [Y, 'Which sea? It is a long coast.']]),
  S('c17', 'The Singer\'s Record', 'hub dwd bel', { v: 1.12, lv: 1.5 }, 11, [[Y, 'Dharwad is full of singers. One of them must have seen her.'], [D, 'I can sing. OTP, OTP, OTP.']],
    [['Singer', 'I sang for her. She asked for the song about the river that reaches the sea at Karwar.'], [D, 'Karwar? I know the way!'], ['Singer', 'The road down the ghat is closed tonight. Go round by Gokarna.']]),
  S('c18', 'Down the Ghat', 'bel dwd hub yel gok', { sky: 'rainy', v: 1.13, rows: 1.12, lv: 1.6 }, 3, [[D, 'Rain, bends and trees. My favourite things, all at once.'], [Y, 'You are allowed to be scared.']],
    [['Boatman', 'An old lady and a young one? They took the bus south, to Mangaluru, to fetch the last friend.'], [Y, 'All five of them. They are meeting again.']]),
  S('c19', 'The Fifth Seat', 'gok mur udu mlr', { drones: 1, v: 1.15, rows: 1.15, lv: 1.7 }, 1, [[D, 'If they meet and the box is not there, nobody will have lunch.'], [Y, 'It is not about lunch, Dabba.'], [D, 'It is a little about lunch.']],
    [['Lighthouse Keeper', 'You have just missed them. Five friends, one car, and a great deal of laughing. They have gone up to Karwar for the sunset.'], [D, 'Sunset is when they switch me off.']]),
  S('c20', 'The Last Delivery', 'mlr udu mur gok kar', { hour: 17.2, v: 1.17, rows: 1.18, lv: 1.9, timed: 1 }, 6, [[Y, 'The whole coast, before the sun goes down.'], [D, 'Run with me this time, not away from me.'], [Y, 'Keep to your own lane.']],
    [[C, 'You came all this way? I only ordered lunch!'], ['Savitri Amma', 'I ordered the other tin. I wanted to see whether somebody would care enough to ask.'], [Y, 'One, nine, five, six.'], [D, 'Correct. Order delivered.'], ['Savitri Amma', 'It holds one photograph, with room for more people. Stand next to me, both of you.']]),
];
/** One star for arriving, one for being on time, one for finding all three clue letters. */
export const chapStars = (late, clues) => 1 + (late ? 0 : 1) + (clues >= 3 ? 1 : 0);
export const chapPay = (i, st, had) => had ? 30 * st + 4 * i : 90 * st + 14 * i + (i === 19 ? 1956 : 0);
/** The digits found so far, in order, with blanks for the rest. */
export const digits = (done) => [1, 9, 5, 6].map((d) => CHAPTERS.some((c) => c.digit === d && done[c.id]) ? d : 0);
