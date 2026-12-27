/* Book content + per-page mood: accent colour, particle style, ambience bed, which nigun plays,
   and `cry`: what someone in the street calls out when the page lands (names in js/voices.js).
   Page 0 is the front cover, 1..6 are the story, the last one is the back cover. */
(function () {
  'use strict';
  const RCB = (window.RCB = window.RCB || {});

  const pad = (n) => String(n).padStart(2, '0');

  const pages = [
    {
      title: 'המסע לבני ברק',
      loc: 'סיפורו האמיתי של עומר',
      synopsis: 'סיפורו האמיתי של עומר בעקבות התרבות היהודית-אשכנזית. הוא יצא לקנות גמרא ונעלי שבת. זה הסתבך.',
      theme: { accent: '#f7a63b', fx: 'dust', bed: 'street', music: 'street' }
    },
    {
      title: 'משימה פשוטה',
      cry: 'nu',
      loc: 'בת ים',
      synopsis: 'יום שישי, ולעומר יש רשימה של שני דברים: גמרא ונעלי שבת אלגנט. בכל בת ים אין גמרא, והנעליים מכוערות. ביום ראשון הוא מרים ידיים ונוסע לרבי עקיבא.',
      theme: { accent: '#5fb4d9', fx: 'dust', bed: 'street', music: 'street' }
    },
    {
      title: 'הכניסה לרחוב רבי עקיבא',
      cry: 'oyvey',
      loc: 'רחוב רבי עקיבא, בני ברק',
      synopsis: 'הרחוב מפוצץ, חניה אין, ועומר כבר מתחרט. אבל בחנות של ספרי קודש הגמרא נמצאת מהר, ויש וי ראשון ברשימה.',
      theme: { accent: '#f2c14e', fx: 'bokeh', bed: 'street', music: 'street' }
    },
    {
      title: 'נעלי אלגנט',
      cry: 'gevald',
      loc: 'חנויות הנעליים, רבי עקיבא',
      synopsis: 'כמה קשה כבר יכול להיות למצוא נעלי אלגנט? מתברר שמאוד. דגם אחרי דגם, חנות אחרי חנות, עד שעומר מתייאש.',
      theme: { accent: '#e07a4b', fx: 'dust', bed: 'street', music: 'street' }
    },
    {
      title: "מנחה באיצקוביץ'",
      cry: 'shkoyach',
      loc: "השטיבלך של איצקוביץ'",
      synopsis: "עומר רק רוצה להתפלל מנחה ולעוף הביתה. הוא נכנס לשטיבלך של איצקוביץ', מתפלל עם כולם, ובדרך החוצה קולט ריח של משהו.",
      theme: { accent: '#ffc46b', fx: 'embers', bed: 'shul', music: 'nigun' }
    },
    {
      title: 'הקיגל הראשון',
      cry: 'geshmak',
      loc: 'חנות של אוכל מוכן',
      synopsis: 'חנות של מאכלים אשכנזיים, ועומר טועם קיגל וקניידלך בפעם הראשונה בחיים. וואלה, לא רע בכלל.',
      theme: { accent: '#f4b942', fx: 'steam', bed: 'kitchen', music: 'simcha' }
    },
    {
      title: 'יצאתי עם חוויה',
      cry: 'shkoyach2',
      loc: 'הדרך הביתה',
      synopsis: 'נעליים אין, אבל יש גמרא, יש שקית עם אוכל, ויש הודעה קולית אחת שמסבירה הכול. יום מצחיק. סוף.',
      theme: { accent: '#ff8f5a', fx: 'embers', bed: 'street', music: 'nigun' }
    },
    {
      title: 'הכריכה האחורית',
      cry: 'mazltov',
      loc: 'מחיר: שעה של חיפוש חניה',
      synopsis: 'הוא רק רצה גמרא ונעלי שבת. הוא חזר עם קיגל, קניידלך ותובנות לחיים.',
      theme: { accent: '#f7a63b', fx: 'steam', bed: null, music: 'simcha' }
    }
  ].map((p, num) => ({ ...p, num, src: `assets/web/page_${pad(num)}.webp`, thumb: `assets/web/thumb_${pad(num)}.webp` }));

  const LAST = pages.length - 1;
  const TOTAL_PAGES = LAST - 1;   // story pages only, without the two covers

  /** Short name of a page for badges, the scrubber and the grid. */
  const label = (i) => (i === 0 ? 'שער' : i === LAST ? 'כריכה אחורית' : `עמוד ${i}`);

  RCB.data = { pages, LAST, TOTAL_PAGES, label };
})();
