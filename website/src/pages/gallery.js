import React from 'react';
import Layout from '@theme/Layout';
import useBaseUrl from '@docusaurus/useBaseUrl';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
const text={
  en:{
    title:"Walk through Shabbat Flow",
    intro:"Explore visual home review from the 0.41.0 milestone, then follow the lighting and rehearsal workflow from 0.39.0.",
    open:"Open full-size screenshot",
    note:"Actual local app screens with fictional data, individually labeled by capture version.",
    items:[
      ["visual-floorplan-en.png", "See the plan on a floorplan", "An optional fictional layout shows named rooms, planned states, device markers, layer controls and the playback timeline.", "0.41.0 · Development capture", 1265, 1250],
      ["visual-rooms-en.png", "Inspect scheduled room states", "Room tiles work without a layout. Open a room to see heating or cooling thresholds, fan commands and the next scheduled changes.", "0.41.0 · Development capture", 1265, 1250],
      ["visual-hvac-en.png", "Review climate across the whole period", "Heating and cooling arrows show start and stop thresholds beside the dated control windows and the thermostat target reading time.", "0.41.0 · Development capture", 1046, 364],
      ["lighting-review-en.jpg", "Review lighting before arming", "Filter room groups and dated windows. Inspect a time without changing devices.", "0.39.0 · Fictional example", 1280, 900],
      ["lighting-saved-en.jpg", "Check the exact saved schedule", "Source and armed status stay visible. Temporary sleeping use explains the commands at its end.", "0.39.0 · Fictional example", 1280, 900],
      ["lighting-rehearsal-en.jpg", "Carry room and time into rehearsal", "Preview and explicitly confirm selected devices before any real change.", "0.39.0 · Fictional example", 1280, 900],
    ]
  },
  he:{
    title:"מסלול ב־Shabbat Flow",
    intro:"סוקרים את הבית בתצוגה החזותית של גרסת 0.41.0, ואז עוברים למסלול בדיקת התאורה והחזרה מגרסה 0.39.0.",
    open:"פתיחת צילום בגודל מלא",
    note:"מסכים אמיתיים של היישום המקומי עם נתונים בדיוניים וגרסה לכל צילום.",
    items:[
      ["visual-floorplan-he.png", "סקירת התוכנית בתרשים קומה", "שרטוט בדיוני לבחירה מציג שמות חדרים, מצבים מתוכננים, סמני מכשירים, שכבות וציר זמן לניגון.", "0.41.0 · צילום פיתוח", 1265, 1250],
      ["visual-rooms-he.png", "בדיקת מצבים מתוכננים בחדר", "כרטיסי חדרים עובדים גם ללא שרטוט. פותחים חדר לצפייה בספי חימום או קירור, בפקודות המאוורר ובשינויים הבאים.", "0.41.0 · צילום פיתוח", 1265, 1250],
      ["visual-hvac-he.png", "סקירת המיזוג לכל התקופה", "חצי חימום וקירור מציגים ספי הפעלה ועצירה לצד חלונות הבקרה המתוארכים וזמן קריאת יעדי התרמוסטטים.", "0.41.0 · צילום פיתוח", 1046, 367],
      ["lighting-review-he.jpg", "בדיקת התאורה לפני דריכה", "מסננים קבוצות חדרים וטווחים ובודקים שעה ללא שינוי מכשירים.", "0.39.0 · דוגמה בדיונית", 1280, 900],
      ["lighting-saved-he.jpg", "בדיקת התוכנית השמורה", "המקור ומצב הדריכה גלויים. שימוש זמני לשינה מסביר את פקודות הסיום.", "0.39.0 · דוגמה בדיונית", 1280, 900],
      ["lighting-rehearsal-he.jpg", "העברת חדר ושעה לחזרה", "בודקים ומאשרים מכשירים במפורש לפני שינוי אמיתי.", "0.39.0 · דוגמה בדיונית", 1280, 900],
      ["lighting-mobile-he.jpg", "בדיקה גם בטלפון", "מסננים ופירוט נפתחים בנגיעה או במקלדת.", "0.39.0 · 390px · RTL", 390, 1978],
    ]
  },
};
function Shot({item,open}){
  const [file,title,caption,version,width,height]=item;
  const url=useBaseUrl('/img/gallery/'+file);
  return <figure className="gallery-shot">
    <a href={url} target="_blank" rel="noopener noreferrer" aria-label={open+': '+title}>
      <img src={url} alt={title+' — '+caption} loading="lazy" width={width} height={height}/>
    </a>
    <figcaption><small>{version}</small><h2>{title}</h2><p>{caption}</p>
      <a href={url} target="_blank" rel="noopener noreferrer">{open}</a>
    </figcaption>
  </figure>;
}
export default function Gallery(){const {i18n}=useDocusaurusContext(),c=text[i18n.currentLocale]??text.en;return <Layout title={c.title} description={c.intro}><main className="gallery-page"><header><h1>{c.title}</h1><p>{c.intro}</p><small>{c.note}</small></header><div className="gallery-grid">{c.items.map(item=><Shot key={item[0]} item={item} open={c.open}/>)}</div></main></Layout>;}
