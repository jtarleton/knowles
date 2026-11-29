/**
 * @file
 * Presentation switch for Scrapbook collections.
 *
 * Put data-knowles-presentation on an element that holds one or more
 * Scrapbook grids or cards, and attach this library plus
 * scrapbook/archival. This script adds a "Default / Archival" radio group to
 * that element, so visitors without JS never see a control that does
 * nothing. Choosing an option sets data-sbk-presentation on the element,
 * which is all Scrapbook needs to restyle the cards inside. Nothing is
 * re-rendered or moved, so content, order, links and focus stay as they
 * are.
 *
 * The control goes inside the first [data-knowles-presentation-control]
 * descendant if there is one, otherwise at the start of the element. The
 * choice lasts for this page view only.
 */
((Drupal, once) => {
  let count = 0;

  /**
   * Applies a presentation to a region and anything inside it that sets one.
   *
   * Server-rendered archival grids and cards carry their own
   * data-sbk-presentation, which would win over the region's, so those are
   * updated too and the page always shows what the control says.
   *
   * @param {HTMLElement} region
   *   The element with data-knowles-presentation.
   * @param {string} mode
   *   "default" or "archival".
   */
  function apply(region, mode) {
    region.setAttribute('data-sbk-presentation', mode);
    region.querySelectorAll('[data-sbk-presentation]').forEach((element) => {
      element.setAttribute('data-sbk-presentation', mode);
    });
  }

  /**
   * Builds the radio group.
   *
   * @param {string} id
   *   Unique prefix for the input IDs and the group name.
   * @param {string} current
   *   The mode on screen now.
   *
   * @return {HTMLFieldSetElement}
   *   The control.
   */
  function buildControl(id, current) {
    const fieldset = document.createElement('fieldset');
    fieldset.className = 'kn-presentation';

    const legend = document.createElement('legend');
    legend.className = 'kn-presentation__legend';
    legend.textContent = Drupal.t('Presentation');
    fieldset.appendChild(legend);

    const options = document.createElement('div');
    options.className = 'kn-presentation__options';
    [
      ['default', Drupal.t('Default')],
      ['archival', Drupal.t('Archival')],
    ].forEach(([value, text]) => {
      const input = document.createElement('input');
      input.type = 'radio';
      input.className = 'kn-presentation__input';
      input.name = id;
      input.id = `${id}-${value}`;
      input.value = value;
      input.checked = value === current;

      const label = document.createElement('label');
      label.className = 'kn-presentation__label';
      label.htmlFor = input.id;
      label.textContent = text;

      options.append(input, label);
    });
    fieldset.appendChild(options);
    return fieldset;
  }

  Drupal.behaviors.knowlesPresentationSwitch = {
    attach(context) {
      once(
        'knowles-presentation',
        '[data-knowles-presentation]',
        context,
      ).forEach((region) => {
        // Start from what is on screen: Default unless the server rendered
        // an archival variant.
        const current = region.querySelector(
          '[data-sbk-presentation="archival"]',
        )
          ? 'archival'
          : 'default';
        apply(region, current);

        count += 1;
        const control = buildControl(`kn-presentation-${count}`, current);
        const slot = region.querySelector(
          '[data-knowles-presentation-control]',
        );
        if (slot) {
          slot.appendChild(control);
        } else {
          region.prepend(control);
        }

        control.addEventListener('change', (event) => {
          if (event.target.matches('.kn-presentation__input')) {
            apply(region, event.target.value);
          }
        });
      });
    },
  };
})(Drupal, once);
