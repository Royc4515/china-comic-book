/* ALL THE TEXT OF THE STORY LIVES HERE. The art has empty boxes; this file writes into them.
   To change a line: edit the string, reload. Size and line breaks adjust by themselves; "\n" forces a break.
   After a change run `npm run thumbs` so the small page previews match. */
(function () {
  'use strict';
  const RCB = (window.RCB = window.RCB || {});

  // [text, x, y, width, height] - the writable area in pixels of the 864x1152 page.
  // kind: caption (default) and bubble only differ in side margins, because a bubble is rounded.
  const cap = (text, x, y, w, h) => ({ text, x, y, w, h, pad: 12 });
  const say = (text, x, y, w, h) => ({ text, x, y, w, h, pad: 24 });
  // free text on a sign or a screen: centre point, size, colour and slant
  const free = (text, cx, cy, size, fill, transform, extra) => ({ text, cx, cy, size, fill, transform, ...extra });

  const CHAT = 'rotate(-6.4)';      // the phone is held tilted
  const PAGES = {
    1: [
      cap('יום שישי. משימה פשוטה:\nגמרא ונעלי שבת אלגנט.', 492, 45, 298, 77),
      cap('גמרא? חיפשתי בכל\nבת ים. אין.', 106, 45, 235, 77),
      say('נעליים דווקא יש, אבל מה זה הדברים המכוערים האלה?!', 482, 610, 241, 95),
      cap('יום ראשון. בבני ברק יש הכול ובזול. נוסעים לרבי עקיבא.', 61, 607, 325, 77)
    ],
    2: [
      cap('אני שונא את הרחוב הזה.\nתמיד מפוצץ.', 494, 45, 293, 77),
      say('אי אפשר למצוא\nפה חניה בחיים!', 150, 64, 221, 95),
      cap('בלאגן שלם, אבל\nלפחות נכנסתי.', 537, 607, 208, 77),
      cap('את הגמרא מצאתי יחסית\nמהר. וי ראשון.', 76, 607, 294, 78)
    ],
    3: [
      cap('עכשיו נעלי אלגנט. כמה\nקשה זה כבר יכול להיות?', 495, 45, 291, 77),
      say('אחי, מה זה?!\nדגמים מזעזעים!', 165, 63, 221, 95),
      say('אין מצב שמישהו\nבאמת לובש את זה.', 511, 611, 255, 95),
      cap('הלכתי מלא, חיפשתי,\nהתייאשתי.', 96, 607, 255, 77)
    ],
    4: [
      say('יאללה, נעשה מנחה\nונעוף מפה.', 533, 61, 252, 97),
      cap("הגעתי לשטיבלך\nשל איצקוביץ'.", 120, 49, 207, 77),
      cap('עשיתי מנחה עם\nכל האשכנזים.', 538, 607, 204, 77),
      cap('יצאתי החוצה, ופתאום\nקלטתי ריח...', 89, 607, 268, 77)
    ],
    5: [
      cap('חנות של מאכלים\nאשכנזיים. אוכל מוכן.', 482, 45, 316, 77),
      say('יאללה, בוא נטעם.\nמה כבר יכול להיות?', 99, 62, 254, 96),
      say('קיגל, קניידלך. פעם ראשונה בחיים שאני אוכל את הדברים האלה.', 482, 613, 319, 97),
      say('וואלה... לא רע בכלל!\nבסדר גמור!', 97, 610, 271, 92),
      free('אוכל מוכן', 599, 175, 47, '#6b3423', 'skewY(9.6)', { font: 'Heebo', weight: 800 })
    ],
    6: [
      cap('נעליים לא מצאתי,\nאבל יצאתי עם חוויה.', 516, 45, 248, 77),
      say('שמע אחי, אתה לא מבין\nמה עשיתי היום...', 79, 59, 295, 97),
      cap('יום מצחיק. סוף.', 125, 1058, 196, 45),
      free('עומר', 661, 675, 19, '#fff', CHAT, { weight: 500, anchor: 'start' }),
      free('אני במסע היום\nאחרי התרבות\nהיהודית האשכנזית', 722, 765, 21, '#111', CHAT, { weight: 500, anchor: 'start', line: 29 }),
      free('16:01', 575, 832, 10, '#77716a', CHAT, { weight: 400 }),
      free('0:54', 616, 885, 10, '#77716a', CHAT, { weight: 400 }),
      free('16:02', 726, 873, 10, '#77716a', CHAT, { weight: 400 })
    ]
  };

  const NS = 'http://www.w3.org/2000/svg';
  const MAX = 26, MIN = 14, LINE = 1.24;
  const pen = document.createElement('canvas').getContext('2d');
  const width = (s, size) => { pen.font = `600 ${size}px Heebo, Arial`; return pen.measureText(s).width; };

  /** Splits into n lines as even as possible (tries every split; captions are short). */
  function split(words, n) {
    if (n === 1) return [words.join(' ')];
    let best = null;
    for (let i = 1; i <= words.length - n + 1; i++) {
      const lines = [words.slice(0, i).join(' '), ...split(words.slice(i), n - 1)];
      const w = Math.max(...lines.map((l) => width(l, 20)));
      if (!best || w < best.w) best = { w, lines };
    }
    return best.lines;
  }

  /** The largest size at which the text fits its box, trying forced breaks first and then 1 to 4 lines. */
  function fit(b) {
    const words = b.text.split(/\s+/);
    const options = b.text.includes('\n') ? [b.text.split('\n')] : [1, 2, 3, 4].filter((n) => n <= words.length).map((n) => split(words, n));
    let best = { size: 0 };
    options.forEach((lines) => {
      const w = Math.max(...lines.map((l) => width(l, 100))) / 100;
      const size = Math.min(MAX, (b.w - b.pad * 2) / w, (b.h - 12) / (lines.length * LINE));
      if (size > best.size) best = { size, lines };
    });
    best.size = Math.max(MIN, best.size);
    return best;
  }

  function textNode(lines, x, y, size, line, attrs) {
    const t = document.createElementNS(NS, 'text');
    // don't touch / direction is set per text: without it a trailing "?!" or "..." jumps to the wrong side
    const all = { direction: 'rtl', 'text-anchor': 'middle', 'font-size': size.toFixed(2), 'font-family': 'Heebo, Arial, sans-serif', ...attrs };
    Object.keys(all).forEach((k) => t.setAttribute(k, all[k]));
    lines.forEach((l, i) => {
      const s = document.createElementNS(NS, 'tspan');
      s.setAttribute('x', x);
      // 0.35em turns "centre of the line" into a baseline without dominant-baseline, which Safari places differently
      s.setAttribute('y', (y + (i - (lines.length - 1) / 2) * line + size * 0.35).toFixed(2));
      s.textContent = l;
      t.appendChild(s);
    });
    return t;
  }

  function render(svg, i) {
    svg.textContent = '';
    (PAGES[i] || []).forEach((b) => {
      if (b.transform) {
        const g = document.createElementNS(NS, 'g');
        g.setAttribute('transform', `translate(${b.cx} ${b.cy}) ${b.transform}`);
        g.appendChild(textNode(b.text.split('\n'), 0, 0, b.size, b.line || b.size * LINE,
          { fill: b.fill, 'font-weight': b.weight, 'text-anchor': b.anchor || 'middle' }));
        svg.appendChild(g);
        return;
      }
      const f = fit(b);
      svg.appendChild(textNode(f.lines, b.x + b.w / 2, b.y + b.h / 2, f.size, f.size * LINE, { fill: '#17110e', 'font-weight': 600 }));
    });
  }

  const live = new Map();   // svg -> page, so everything can be measured again once the font arrives
  if (document.fonts && document.fonts.load) {
    Promise.all([400, 500, 600, 800].map((w) => document.fonts.load(`${w} 20px Heebo`, 'א1')))
      .then(() => live.forEach((i, svg) => render(svg, i))).catch(() => {});
  }

  RCB.lettering = {
    /** A transparent layer that sits exactly over a page image. */
    layer() {
      const svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('viewBox', '0 0 864 1152');
      svg.setAttribute('class', 'lettering');
      svg.setAttribute('aria-hidden', 'true');   // read aloud through the image's alt text instead
      return svg;
    },
    set(svg, i) { live.set(svg, i); render(svg, i); },
    /** Plain text of a page, in reading order, for screen readers. */
    script(i) { return (PAGES[i] || []).filter((b) => !b.transform).map((b) => b.text.replace(/\n/g, ' ')).join(' '); }
  };
})();
