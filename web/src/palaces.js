// The palaces, in the order of the doors between them. To add one: a line here,
// its export in assets/<id>/, and (optional) its accent colours in style.css.
// sound: the room tone's low-pass cutoff (Hz) and level, how far the wind
// sweeps the cutoff, and the extra layers (methods of Sound).
export const PALACES = [
  {
    id: 'archive', name: 'The Archive', blurb: 'A dusty hall of books, lit through the roof',
    sound: { cutoff: 380, level: 0.035, sweep: 120, layers: ['drone'] },
  },
  {
    id: 'garden', name: 'The Garden', blurb: 'A walled Japanese garden in afternoon sun',
    sound: { cutoff: 900, level: 0.05, sweep: 500, layers: ['windChimes'] },
  },
  {
    id: 'station', name: 'The Station', blurb: 'A mountain railway in the snow, at blue hour',
    sound: { cutoff: 620, level: 0.055, sweep: 380, layers: ['idlingEngine', 'farWhistle'] },
  },
  {
    id: 'harbour', name: 'The Harbour', blurb: 'A fishing port in the evening sun',
    sound: { cutoff: 760, level: 0.06, sweep: 420, layers: ['waves', 'gulls'] },
  },
  {
    id: 'ship', name: 'The Sunken Ship', blurb: 'A galleon asleep on the sea floor',
    sound: { cutoff: 260, level: 0.1, sweep: 90, layers: ['deep', 'bubbles'] },
  },
];
