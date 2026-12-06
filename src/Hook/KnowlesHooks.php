<?php

namespace Drupal\knowles\Hook;

use Drupal\Core\Url;
use Drupal\Component\Utility\Xss;
use Drupal\Core\Render\Markup;
use Drupal\Core\Hook\Attribute\Hook;
use Drupal\Core\StringTranslation\StringTranslationTrait;

/**
 * Hook implementations for knowles.
 */
class KnowlesHooks {
  use StringTranslationTrait;

  /**
   * Implements hook_page_attachments_alter().
   *
   * Attaches the web fonts (unless turned off), preconnects to the font and
   * CDN hosts, adds theme-color meta tags, and prints the custom palette.
   */
  #[Hook('page_attachments_alter')]
  public function pageAttachmentsAlter(array &$attachments): void {
    $attachments['#cache']['tags'] = [...$attachments['#cache']['tags'] ?? [], ...knowles_settings_cache_tags()];
    $hosts = [
      'https://cdn.jsdelivr.net' => TRUE,
    ];
    if (knowles_setting('web_fonts')) {
      $attachments['#attached']['library'][] = 'knowles/fonts';
      $hosts = [
        'https://fonts.googleapis.com' => FALSE,
        'https://fonts.gstatic.com' => TRUE,
      ] + $hosts;
    }
    foreach ($hosts as $href => $crossorigin) {
      $link = [
        'rel' => 'preconnect',
        'href' => $href,
      ];
      if ($crossorigin) {
        $link['crossorigin'] = 'anonymous';
      }
      $attachments['#attached']['html_head_link'][] = [
        $link,
      ];
    }
    // Browser chrome (such as the mobile address bar) follows the scheme. In
    // "auto" mode that depends on the visitor, so add one tag per scheme.
    $scheme = knowles_color_scheme();
    $theme_colors = [
      'dark' => '#1c1816',
      'light' => '#f4f0ea',
    ];
    foreach ($theme_colors as $name => $color) {
      if ($scheme !== 'auto' && $scheme !== $name) {
        continue;
      }
      $meta = [
        'name' => 'theme-color',
        'content' => $color,
      ];
      if ($scheme === 'auto') {
        $meta['media'] = '(prefers-color-scheme: ' . $name . ')';
      }
      $attachments['#attached']['html_head'][] = [
        [
          '#tag' => 'meta',
          '#attributes' => $meta,
        ],
        'knowles_theme_color_' . $name,
      ];
    }
    $css = knowles_custom_colors_css();
    if ($css !== '') {
      $attachments['#attached']['html_head'][] = [
        [
          '#tag' => 'style',
          '#value' => Markup::create($css),
        ],
        'knowles_custom_colors',
      ];
    }
  }

  /**
   * Implements hook_preprocess_HOOK() for html.html.twig.
   *
   * Html.html.twig writes the color scheme onto <html data-theme>. In "auto"
   * mode, tokens.css resolves it from prefers-color-scheme, so no scheme is
   * picked server-side and the page cache is not split per visitor.
   */
  #[Hook('preprocess_html')]
  public function preprocessHtml(array &$variables): void {
    $variables['color_scheme'] = knowles_color_scheme();
    $variables['#cache']['tags'] = [...$variables['#cache']['tags'] ?? [], ...knowles_settings_cache_tags()];
  }

  /**
   * Implements hook_preprocess_HOOK() for page.html.twig.
   */
  #[Hook('preprocess_page')]
  public function preprocessPage(array &$variables): void {
    $site = \Drupal::config('system.site');
    $variables['site_name'] = $site->get('name');
    $variables['#cache']['tags'][] = 'config:system.site';
    $variables['#cache']['tags'] = [...$variables['#cache']['tags'] ?? [], ...knowles_settings_cache_tags()];
    $variables['content_font'] = knowles_setting('content_font') === 'serif' ? 'serif' : 'sans';
    // Footer.
    $variables['theme_credit'] = (bool) knowles_setting('theme_credit');
    if ($variables['theme_credit']) {
      $info = \Drupal::service('extension.list.theme')->getExtensionInfo('knowles');
      $variables['theme_label'] = $info['name'] ?? 'Knowles';
      $variables['theme_version'] = $info['version'] ?? '';
    }
    $copyright = trim((string) knowles_setting('footer_copyright'));
    $variables['footer_copyright'] = NULL;
    if ($copyright !== '') {
      // The year changes once a year; the page cache is cleared far more often.
      $copyright = strtr(Xss::filterAdmin($copyright), [
        '@year' => date('Y'),
        '@site_name' => htmlspecialchars((string) $site->get('name'), ENT_QUOTES, 'UTF-8'),
      ]);
      $variables['footer_copyright'] = Markup::create($copyright);
    }
    // Search.
    $variables['search_label'] = knowles_setting('search_label') ?: $this->t('Search');
    $style = knowles_setting('search_button_style');
    $variables['search_button_style'] = in_array($style, ['plate', 'plain', 'icon'], TRUE) ? $style : 'plate';
    $size = knowles_setting('search_button_icon_size');
    $variables['search_button_icon_size'] = in_array($size, ['small', 'medium', 'large'], TRUE) ? $size : 'medium';
    $variables['search_title'] = knowles_setting('search_title') ?: $this->t('Search');
    $variables['search_url'] = NULL;
    $path = trim((string) knowles_setting('search_path'));
    if (str_starts_with($path, '/')) {
      $variables['search_url'] = Url::fromUserInput($path)->toString();
    }
    $variables['search_modal'] = knowles_setting('search_modal') && !empty($variables['page']['search_modal']);
    $variables['search_button'] = knowles_setting('search_button') && ($variables['search_modal'] || $variables['search_url']);
  }

  /**
   * Implements hook_preprocess_HOOK() for maintenance-page.html.twig.
   *
   * The wording around core's maintenance message comes from the theme
   * settings. The page is a bare page, so hook_page_attachments_alter()
   * never runs for it: attach the web fonts here too.
   */
  #[Hook('preprocess_maintenance_page')]
  public function preprocessMaintenancePage(array &$variables): void {
    $variables['#cache']['tags'] = [...$variables['#cache']['tags'] ?? [], ...knowles_settings_cache_tags()];
    $variables['maintenance_eyebrow'] = trim((string) knowles_setting('maintenance_eyebrow'));
    $variables['maintenance_heading'] = trim((string) knowles_setting('maintenance_heading')) ?: ($variables['title'] ?? $this->t('Site under maintenance'));
    $variables['maintenance_signoff'] = trim((string) knowles_setting('maintenance_signoff'));
    $variables['#attached']['library'][] = 'knowles/maintenance';
    if (knowles_setting('web_fonts')) {
      $variables['#attached']['library'][] = 'knowles/fonts';
    }
  }

  /**
   * Implements hook_preprocess_HOOK() for block--system-branding-block.html.twig.
   *
   * Adds the logo style and the optional light scheme logo. Both logos are
   * printed and CSS shows the one for the scheme in use, so the same markup
   * serves every visitor in "auto" mode.
   */
  #[Hook('preprocess_block__system_branding_block')]
  public function preprocessBlockSystemBrandingBlock(array &$variables): void {
    $variables['#cache']['tags'] = [...$variables['#cache']['tags'] ?? [], ...knowles_settings_cache_tags()];
    $variables['logo_style'] = knowles_setting('logo_style') === 'plain' ? 'plain' : 'roundel';
    $variables['site_logo_light'] = NULL;
    $path = trim((string) knowles_setting('logo_light_path'));
    if ($path !== '') {
      $variables['site_logo_light'] = \Drupal::service('file_url_generator')->generateString($path);
    }
  }

  /**
   * Implements hook_preprocess_HOOK() for html-mail.html.twig.
   *
   * Passes the palette to the html_mail module's template override, so
   * emails match the site. The module supplies the logo and site name.
   */
  #[Hook('preprocess_html_mail')]
  public function preprocessHtmlMail(array &$variables): void {
    $colors = knowles_colors();
    // Email clients don't support color-mix(), so darken the accent here for
    // link text on white. The default palette has a hand-picked shade.
    $colors['accent_ink'] = $colors['accent'] === knowles_default_colors()['accent'] ? '#7a5a1e' : vsprintf('#%02x%02x%02x', array_map(static fn(string $channel): int => (int) round(hexdec($channel) * 0.6), str_split(substr($colors['accent'], 1), 2)));
    $variables['knowles_colors'] = $colors;
    $variables['#cache']['tags'] = [...$variables['#cache']['tags'] ?? [], ...knowles_settings_cache_tags()];
  }

}
