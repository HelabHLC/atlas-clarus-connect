<?php
/**
 * Plugin Name: ATLAS Clarus CI04C Yamato Acceptance
 * Description: Administrator-only preview on the confirmed Yamato staging clone.
 * Version: 0.1.2-beta1
 * Requires PHP: 7.4
 * License: GPL-2.0-or-later
 * Update URI: false
 */
if (!defined('ABSPATH')) { exit; }

final class ATLAS_Clarus_CI04C_Yamato {
    const VERSION = '0.1.2-beta1';
    const BUNDLE_VERSION = '0.2.1-rc1-acms-navigation';
    const BUNDLE_SIZE = 3912552;
    const BUNDLE_SHA256 = '8ee0ce78f6f64a38663dac4dffca525fe52b3ce0ebc0f8b01b56e865e8cbf7e6';
    const MASTER = '8283ab91b10f89ac758d09ecf5fb4d6343536600a06dd468b1cc1ecf4ec747c4';
    const ACTION = 'atlas_clarus_ci04c_yamato_preview';
    const PAGE = 'atlas-clarus-ci04c-yamato';

    public static function boot() {
        add_action('admin_menu', array(__CLASS__, 'menu'));
        add_action('admin_post_' . self::ACTION, array(__CLASS__, 'serve'));
        add_action('admin_post_nopriv_' . self::ACTION, array(__CLASS__, 'deny'));
        // No activation mutation, rewrite, shortcode, public route or production option.
    }

    const STAGING_BASE = 'https://arbe-lambda-star.com/yamato';
    const STAGING_PREFIX = 'wpstg1_';

    public static function yamato_allowed() {
        global $wpdb;
        // Exact full installation URLs, not only the shared web origin.
        // Match the database table prefix confirmed in WP Staging as a second guard.
        return isset($wpdb->prefix) && $wpdb->prefix === self::STAGING_PREFIX &&
            rtrim(home_url('/'), '/') === self::STAGING_BASE &&
            rtrim(site_url('/'), '/') === self::STAGING_BASE &&
            admin_url('admin-post.php') === self::STAGING_BASE . '/wp-admin/admin-post.php';
    }

    private static function preview_url() {
        return wp_nonce_url(admin_url('admin-post.php?action=' . self::ACTION), self::ACTION);
    }

    public static function menu() {
        if (!self::yamato_allowed()) { return; }
        add_management_page('ATLAS Clarus CI04C', 'ATLAS Clarus CI04C', 'manage_options',
            self::PAGE, array(__CLASS__, 'page'));
    }

    public static function page() {
        if (!is_user_logged_in() || !current_user_can('manage_options')) { self::deny(); }
        echo '<div class="wrap"><h1>ATLAS Clarus CI04C · Private Browser Acceptance</h1>';
        echo '<p>Research candidate ' . esc_html(self::BUNDLE_VERSION) . '. Synthetic test data only. No public activation.</p>';
        if (!self::yamato_allowed()) {
            echo '<p><strong>Blocked:</strong> Only the exact Yamato staging installation (URL and table prefix) is authorized.</p></div>';
            return;
        }
        $url = self::preview_url();
        echo '<p><a class="button button-primary" target="_blank" rel="noopener noreferrer" href="' .
            esc_url($url) . '">Open private browser candidate</a></p>';
        echo '<p>Rollback: deactivate and remove this separate plugin. No runtime switch is made.</p></div>';
    }

    public static function deny() {
        nocache_headers();
        wp_die('Private Yamato access denied.', 'Forbidden', array('response' => 403));
        exit;
    }

    private static function authorize() {
        if (!self::yamato_allowed() || !is_user_logged_in() || !current_user_can('manage_options')) {
            self::deny();
        }
        $nonce = isset($_GET['_wpnonce']) && is_string($_GET['_wpnonce']) ? wp_unslash($_GET['_wpnonce']) : '';
        if (!wp_verify_nonce($nonce, self::ACTION)) { self::deny(); }
    }

    // Only the pinned self-contained HTML is served. Never unpack into public uploads.
    private static function read_html() {
        $encoded = require __DIR__ . '/payload.php';
        $bytes = is_string($encoded) ? base64_decode($encoded, true) : false;
        if ($bytes === false || strlen($bytes) !== self::BUNDLE_SIZE ||
            !hash_equals(self::BUNDLE_SHA256, hash('sha256', $bytes))) {
            throw new RuntimeException('Candidate identity mismatch.');
        }
        if (!class_exists('ZipArchive')) { throw new RuntimeException('PHP ZIP extension required.'); }
        $tmp = tmpfile();
        if ($tmp === false) { throw new RuntimeException('Temporary file unavailable.'); }
        $z = new ZipArchive();
        $opened = false;
        try {
            if (fwrite($tmp, $bytes) !== strlen($bytes) || !fflush($tmp)) {
                throw new RuntimeException('Temporary write failed.');
            }
            $path = stream_get_meta_data($tmp)['uri'];
            if ($z->open($path, ZipArchive::CHECKCONS) !== true) {
                throw new RuntimeException('Candidate ZIP invalid.');
            }
            $opened = true;
            $prefix = 'atlas-clarus-browser-bundle/';
            $manifest_raw = $z->getFromName($prefix . 'BUNDLE_MANIFEST.json');
            $manifest = is_string($manifest_raw) ? json_decode($manifest_raw, true) : null;
            if (!is_array($manifest) || ($manifest['version'] ?? null) !== self::BUNDLE_VERSION ||
                ($manifest['master_sha256'] ?? null) !== self::MASTER ||
                ($manifest['master_rows'] ?? null) !== 13283 ||
                ($manifest['deployment_allowed'] ?? null) !== false) {
                throw new RuntimeException('Candidate manifest invalid.');
            }
            $html = $z->getFromName($prefix . 'index.html');
            $sums = $z->getFromName($prefix . 'SHA256SUMS.txt');
            if (!is_string($html) || !is_string($sums) ||
                !in_array(hash('sha256', $html) . '  index.html', explode("\n", $sums), true)) {
                throw new RuntimeException('Candidate HTML checksum invalid.');
            }
            return $html;
        } finally {
            if ($opened) { $z->close(); }
            fclose($tmp);
        }
    }

    // The pinned archive is untouched. Only these three literal storage keys
    // are transformed after archive and HTML checksum verification.
    private static function yamato_html($html) {
        $map = array(
            'atlasClarusPalettesV3' => 'atlasClarusYamatoCI04BPalettesV3',
            'atlasClarusPalettesV2' => 'atlasClarusYamatoCI04BPalettesV2',
            'atlasClarusSharedPaletteV1' => 'atlasClarusYamatoCI04BSharedPaletteV1',
        );
        foreach ($map as $old => $new) {
            if (substr_count($html, $old) !== 1 || strpos($html, $new) !== false) {
                throw new RuntimeException('Unexpected storage key contract.');
            }
            $html = str_replace($old, $new, $html);
        }
        return $html;
    }

    public static function serve() {
        self::authorize();
        try { $html = self::yamato_html(self::read_html()); }
        catch (Throwable $e) {
            nocache_headers();
            wp_die('Pinned candidate unavailable or invalid.', 'Integrity failure', array('response' => 503));
            exit;
        }
        nocache_headers();
        header('Cache-Control: no-store, private, max-age=0', true);
        header('Content-Type: text/html; charset=UTF-8');
        header('X-Content-Type-Options: nosniff');
        header('X-Robots-Tag: noindex, nofollow, noarchive');
        header('Referrer-Policy: no-referrer');
        header('X-Frame-Options: DENY');
        header("Content-Security-Policy: frame-ancestors 'none'");
        echo $html;
        exit;
    }
}
ATLAS_Clarus_CI04C_Yamato::boot();
