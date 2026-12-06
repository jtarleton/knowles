<?php

declare(strict_types=1);

namespace Drupal\Tests\knowles\Functional;

use Drupal\Tests\BrowserTestBase;
use PHPUnit\Framework\Attributes\Group;
use PHPUnit\Framework\Attributes\RunTestsInSeparateProcesses;

/**
 * Renders pages with Knowles on every supported core.
 *
 * Knowles' hooks are a class that only 11.3+ registers as a service for
 * themes, so this is mostly here to catch that breaking again on 10.x and
 * early 11.x (see .gitlab-ci.yml's previous major/minor jobs).
 *
 * @group knowles
 */
#[Group('knowles')]
#[RunTestsInSeparateProcesses]
class KnowlesThemeTest extends BrowserTestBase {

  /**
   * {@inheritdoc}
   */
  protected $defaultTheme = 'knowles';

  /**
   * {@inheritdoc}
   */
  protected static $modules = ['block'];

  /**
   * Tests a front-end page and the theme settings form.
   */
  public function testPages(): void {
    $this->drupalGet('user/login');
    $session = $this->assertSession();
    $session->statusCodeEquals(200);
    // The color scheme, Pico's scope and the per-scheme browser colors all
    // come from the theme's hooks.
    $session->elementExists('css', 'html[data-theme="auto"] .page.pico');
    $session->elementsCount('css', 'meta[name="theme-color"]', 2);
    $session->elementExists('css', 'header.site-header');
    $session->elementExists('css', 'footer.site-footer');
    $session->elementExists('css', 'footer .site-footer__theme-name a[href="https://www.drupal.org/project/knowles"]');

    // A block in the sidebar turns on the sidebar layout and is printed.
    $this->drupalPlaceBlock('user_login_block', ['region' => 'sidebar']);
    $this->drupalGet('user/password');
    $session->elementExists('css', 'main.site-main--with-sidebar aside.site-main__sidebar form#user-login-form');

    $this->drupalLogin($this->drupalCreateUser(['administer themes']));
    $this->drupalGet('admin/appearance/settings/knowles');
    $session->statusCodeEquals(200);
    $session->fieldExists('color_scheme_mode');
    $this->submitForm(['color_scheme_mode' => 'dark'], 'Save configuration');
    $session->pageTextContains('The configuration options have been saved.');

    $this->drupalLogout();
    $this->drupalGet('user/login');
    $session->elementExists('css', 'html[data-theme="dark"]');
    $session->elementsCount('css', 'meta[name="theme-color"]', 1);
  }

  /**
   * Tests the maintenance page and its theme settings.
   */
  public function testMaintenancePage(): void {
    \Drupal::state()->set('system.maintenance_mode', TRUE);
    $session = $this->assertSession();

    // With no settings, the plate carries core's title and message. (The
    // testing profile's front page is the login form, which stays open
    // during maintenance.)
    $this->drupalGet('user/register');
    $session->statusCodeEquals(503);
    $session->elementExists('css', '.page.pico.kn-maintenance .kn-plate');
    $session->elementTextEquals('css', 'h1.kn-plate__title', 'Site under maintenance');
    $session->elementTextContains('css', '.kn-plate__body', 'is currently under maintenance');
    $session->elementNotExists('css', '.kn-plate__eyebrow');
    $session->elementNotExists('css', '.kn-plate__signoff');

    $this->config('knowles.settings')
      ->set('maintenance_eyebrow', 'Closed for alterations')
      ->set('maintenance_heading', 'Back shortly')
      ->set('maintenance_signoff', 'Back in a few minutes.')
      ->save();
    $this->drupalGet('user/register');
    $session->statusCodeEquals(503);
    $session->elementTextEquals('css', '.kn-plate__eyebrow', 'Closed for alterations');
    $session->elementTextEquals('css', 'h1.kn-plate__title', 'Back shortly');
    $session->elementTextEquals('css', '.kn-plate__signoff', 'Back in a few minutes.');
  }

}
