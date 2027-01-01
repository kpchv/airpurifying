(() => {
  const panel = document.querySelector('[data-room-panel]');
  if (!panel) return;
  const [length, width, ceiling] = panel.querySelectorAll('input');
  const output = panel.querySelector('output');
  const list = panel.querySelector('[data-matches]');
  const choices = [...panel.querySelectorAll('[data-room-area]')];
  panel.querySelector('[data-room-fields]').hidden = false;
  function show() {
    list.hidden = true;
    if ([length,width,ceiling].some(field => !field.validity.valid || !(field.valueAsNumber > 0))) {
      output.textContent = 'Enter a length, width and ceiling height in feet within the limits shown.';
      return;
    }
    const area = length.valueAsNumber * width.valueAsNumber;
    const volume = area * ceiling.valueAsNumber;
    const cfm = Math.ceil(volume * 4.8 / 60);
    // Compare the equivalent floor area with an 8 ft ceiling, rounding up.
    const options = choices.filter(link => +link.dataset.roomArea >= Math.ceil(volume / 8)).slice(0,2);
    output.textContent = Math.round(area * 10) / 10 + ' ft² · About ' + cfm + ' CFM for 4.8 air changes per hour. ' +
      (options.length ? 'Start with these models and check the pollutant-specific CADR.' :
        'This exceeds the coverage of the models compared here. Consider a larger unit or compare multiple units.');
    for (const link of choices) link.hidden = !options.includes(link);
    list.hidden = options.length === 0;
  }
  panel.addEventListener('input',show);
  show();
})();

(() => {
  const panel = document.querySelector('[data-filter-cost]');
  if (!panel) return;
  const fields = [...panel.querySelectorAll('input')];
  const output = panel.querySelector('output');
  const usd = new Intl.NumberFormat('en-US', {style: 'currency', currency: 'USD'});
  const show = () => {
    if (fields.some(input => !input.validity.valid || !(input.valueAsNumber > 0))) {
      output.textContent = 'Enter a positive price, 1 to 60 months and a whole number of purifiers (1 to 100).';
      return;
    }
    const [set, months, units] = fields.map(input => input.valueAsNumber);
    const annual = set * 12 * units / months;
    output.textContent = usd.format(annual) + ' per year · ' + usd.format(annual / 12) + ' per month on average';
  };
  panel.querySelector('[data-filter-fields]').hidden = false;
  panel.addEventListener('input', show);
  show();
})();

(() => {
  const panel = document.querySelector('[data-supplement]');
  if (!panel) return;
  const fields = [...panel.querySelectorAll('input')];
  const output = panel.querySelector('output');
  function show() {
    if (fields.some(field => !field.validity.valid || !Number.isFinite(field.valueAsNumber))) {
      output.textContent = 'Enter a positive floor area and ceiling height, and 0 to 60 additional air changes per hour.';
      return;
    }
    const [area, height, changes] = fields.map(field => field.valueAsNumber);
    const cfm = Math.ceil(area * height * changes / 60);
    output.textContent = area + ' ft² × ' + height + ' ft × ' + changes +
      ' extra ACH ÷ 60 → ' + cfm.toLocaleString('en-US') + ' CFM of additional clean air (rounded up).';
  }
  panel.querySelector('[data-room-fields]').hidden = false;
  panel.addEventListener('input', show);
  show();
})();
