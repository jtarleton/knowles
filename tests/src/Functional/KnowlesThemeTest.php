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

}
