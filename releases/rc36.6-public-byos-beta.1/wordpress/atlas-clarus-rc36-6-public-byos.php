<?php
/**
 * Plugin Name: ATLAS Clarus RC36.6 – Public BYOS Beta
 * Description: Independent BYOS Beta; administrator preview and explicit public enable; existing Browser Edition unchanged.
 * Version: 0.1.0-beta1
 * Requires at least: 6.0
 * Requires PHP: 7.4
 * Author: ATLAS Clarus
 * License: GPL-2.0-or-later
 */
if (!defined('ABSPATH')) exit;
final class Atlas_Clarus_RC366_Public_BYOS {
    const ROUTE = 'atlas-clarus-rc36-6-public-byos';
    const OPTION = 'atlas_clarus_rc366_public_byos_active_sha256';
    const PUBLIC_OPTION = 'atlas_clarus_rc366_public_byos_public_sha256';
    const SHA = 'eb68f5ecb441dbc489126e117037b07cd24741febc739cceeb92aef9cda85753';
    const SIZE = 3867656;
    const FILES = 45;
    public static function bundle() { return __DIR__.'/runtime/rc36-6-public-byos.php'; }
    // The ZIP is stored behind a PHP guard, not as a directly downloadable static ZIP.
    // Copy only the exact ZIP payload to an ephemeral file; no persistent extracted runtime.
    const GUARD = "<?php http_response_code(404); exit; __halt_compiler();";
    private static function open_bundle() {
        if (!class_exists('ZipArchive')) throw new RuntimeException('PHP ZipArchive missing.');
        $p=self::bundle();
        if (!is_file($p)||filesize($p)!==self::SIZE+strlen(self::GUARD)) throw new RuntimeException('Runtime size mismatch.');
        $in=fopen($p,'rb');$tmp=tmpfile();
        if (!$in||!$tmp){if($in)fclose($in);if($tmp)fclose($tmp);throw new RuntimeException('Temporary file unavailable.');}
        try{
            if(fread($in,strlen(self::GUARD))!==self::GUARD)throw new RuntimeException('Guard mismatch.');
            if(stream_copy_to_stream($in,$tmp)!==self::SIZE)throw new RuntimeException('Runtime read mismatch.');
            fflush($tmp);$meta=stream_get_meta_data($tmp);$name=$meta['uri'];
            if(!hash_equals(self::SHA,hash_file('sha256',$name)))throw new RuntimeException('Runtime fingerprint mismatch.');
            $z=new ZipArchive();if($z->open($name)!==true)throw new RuntimeException('ZIP unavailable.');
            return [$z,$tmp];
        }catch(Throwable $e){fclose($tmp);throw $e;}
        finally{fclose($in);}
    }
    public static function boot() {
        add_action('parse_request',[__CLASS__,'serve'],0);
        add_action('admin_menu',[__CLASS__,'menu']);
        add_action('admin_post_atlas_rc366_public_byos_enable',[__CLASS__,'enable']);
        add_action('admin_post_atlas_rc366_public_byos_disable',[__CLASS__,'disable']);
        add_action('admin_post_atlas_rc366_public_byos_publish',[__CLASS__,'publish']);
        add_action('admin_post_atlas_rc366_public_byos_unpublish',[__CLASS__,'unpublish']);
        register_deactivation_hook(__FILE__,[__CLASS__,'reset']);
    }
    public static function active() { return hash_equals(self::SHA,(string)get_option(self::OPTION,'')); }
    public static function is_public() { return self::active() && hash_equals(self::SHA,(string)get_option(self::PUBLIC_OPTION,'')); }
    public static function reset() { delete_option(self::PUBLIC_OPTION); delete_option(self::OPTION); }
    public static function verify() {
        [$z,$tmp]=self::open_bundle();
        try {
            $raw=$z->getFromName('SHA256SUMS.txt');
            if ($raw===false) throw new RuntimeException('Missing checksum list.');
            $listed=[];
            foreach (explode("\n",trim($raw)) as $line) {
                if (!preg_match('/^([a-f0-9]{64})  ([A-Za-z0-9_.\/-]+)$/D',$line,$m) || !self::valid_path($m[2]) || isset($listed[$m[2]])) throw new RuntimeException('Invalid checksum entry.');
                $listed[$m[2]]=$m[1];
            }
            if (count($listed)!==self::FILES || $z->numFiles!==self::FILES+1) throw new RuntimeException('File count mismatch.');
            $seen=[];
            for($i=0;$i<$z->numFiles;$i++){
                $n=$z->getNameIndex($i);
                if (!self::valid_path($n)||isset($seen[$n])) throw new RuntimeException('Invalid archive path.');
                $seen[$n]=true;
                if ($n==='SHA256SUMS.txt') continue;
                if (!isset($listed[$n])) throw new RuntimeException('Unlisted asset.');
                $stream=$z->getStream($n);
                if (!$stream) throw new RuntimeException('Unreadable asset.');
                $ctx=hash_init('sha256');hash_update_stream($ctx,$stream);fclose($stream);
                if (!hash_equals($listed[$n],hash_final($ctx))) throw new RuntimeException('Asset hash mismatch: '.$n);
            }
            $m=json_decode($z->getFromName('MANIFEST.json'),true);
            if (!is_array($m)||($m['status']??'')!=='PUBLIC_BYOS_BETA_CANDIDATE'||($m['version']??'')!=='RC36.6-public-byos-beta.1'||($m['public_cxf_reference_count']??0)!==13283||($m['deployment_allowed']??true)!==false||($m['public_release_authorized']??true)!==false||($m['private_extension_bundled']??true)!==false||($m['icc_profile_binaries_bundled']??-1)!==0||($m['private_import_expected_total']??0)!==20115) throw new RuntimeException('Wrong verified beta manifest.');
        } finally { $z->close(); fclose($tmp); }
        return true;
    }
    public static function valid_path($n) {
        return is_string($n)&&preg_match('/^[A-Za-z0-9_.\/-]+$/D',$n)&&$n[0]!=='/'&&!in_array('..',explode('/',$n),true)&&!in_array('.',explode('/',$n),true)&&strpos($n,'//')===false&&!preg_match('/\.(php[0-9]*|phtml|phar|cgi|pl|htaccess)$/i',$n);
    }
    public static function menu() { add_management_page('ATLAS Clarus RC36.6 – Public BYOS Beta','ATLAS Clarus RC36.6 – Public BYOS Beta','manage_options','atlas-clarus-rc36-6-public-byos',[__CLASS__,'admin']); }
    public static function admin() {
        if(!current_user_can('manage_options')) return;
        echo '<div class="wrap"><h1>ATLAS Clarus RC36.6 – Public BYOS Beta</h1><p>Eigenständige Beta. Die bisherige Browser Edition bleibt unverändert. Profile und Referenzimporte bleiben im Browser-Arbeitsspeicher. Erst die Vorschau prüfen, dann bewusst öffentlich freischalten. Die private Erweiterung und ICC-Profile sind nicht enthalten. Neue Medienempfehlung mit Herstellerlinks.</p><p>Status: '.(self::is_public()?'Öffentlich aktiv':(self::active()?'Nur Admin-Vorschau':'Inaktiv')).'</p>';
        foreach(['enable'=>'Runtime prüfen und Admin-Vorschau aktivieren','publish'=>'Beta öffentlich freischalten','unpublish'=>'Öffentlichen Zugang abschalten','disable'=>'Beta vollständig abschalten / Rückfall'] as $action=>$label){
            echo '<form method="post" action="'.esc_url(admin_url('admin-post.php')).'"><input type="hidden" name="action" value="atlas_rc366_public_byos_'.$action.'">';
            wp_nonce_field('atlas_rc366_public_byos_'.$action);
            submit_button($label);echo '</form>';
        }
        if(self::active())echo '<p><a target="_blank" rel="noopener" href="'.esc_url(home_url('/'.self::ROUTE.'/')).'">Beta öffnen</a></p>';
        echo '</div>';
    }
    public static function enable() {
        if(!current_user_can('manage_options')) wp_die('Forbidden','',['response'=>403]);
        check_admin_referer('atlas_rc366_public_byos_enable');
        try { self::verify();delete_option(self::PUBLIC_OPTION);update_option(self::OPTION,self::SHA,false); }
        catch(Throwable $e){wp_die(esc_html($e->getMessage()),'RC36 test verification failed',['response'=>500]);}
        wp_safe_redirect(admin_url('tools.php?page=atlas-clarus-rc36-6-public-byos'));exit;
    }
    public static function disable() {
        if(!current_user_can('manage_options')) wp_die('Forbidden','',['response'=>403]);
        check_admin_referer('atlas_rc366_public_byos_disable');
        self::reset();wp_safe_redirect(admin_url('tools.php?page=atlas-clarus-rc36-6-public-byos'));exit;
    }
    public static function publish() {
        if(!current_user_can('manage_options')) wp_die('Forbidden','',['response'=>403]);
        check_admin_referer('atlas_rc366_public_byos_publish');
        if(!self::active()) wp_die('Verify and activate preview first.','',['response'=>409]);
        try { self::verify(); update_option(self::PUBLIC_OPTION,self::SHA,false); }
        catch(Throwable $e){wp_die(esc_html($e->getMessage()),'Beta verification failed',['response'=>500]);}
        wp_safe_redirect(admin_url('tools.php?page=atlas-clarus-rc36-6-public-byos'));exit;
    }
    public static function unpublish() {
        if(!current_user_can('manage_options')) wp_die('Forbidden','',['response'=>403]);
        check_admin_referer('atlas_rc366_public_byos_unpublish');
        delete_option(self::PUBLIC_OPTION);wp_safe_redirect(admin_url('tools.php?page=atlas-clarus-rc36-6-public-byos'));exit;
    }
    public static function serve($wp) {
        $request=trim((string)$wp->request,'/');
        if($request!==self::ROUTE&&strpos($request,self::ROUTE.'/')!==0)return;
        if(!defined('DONOTCACHEPAGE'))define('DONOTCACHEPAGE',true);
        nocache_headers();header('Cache-Control: private, no-store, max-age=0');header('X-Robots-Tag: noindex, nofollow, noarchive');header('X-Content-Type-Options: nosniff');header('Referrer-Policy: no-referrer');
        if(!self::active()||(!self::is_public()&&!current_user_can('manage_options'))){status_header(404);exit;}
        if(!in_array($_SERVER['REQUEST_METHOD']??'GET',['GET','HEAD'],true)){status_header(405);exit;}
        if($request===self::ROUTE){
            $urlPath=wp_parse_url($_SERVER['REQUEST_URI']??'',PHP_URL_PATH);
            if(substr($urlPath,-1)!=='/'){wp_safe_redirect(home_url('/'.self::ROUTE.'/'));exit;}
            $asset='index.html';
        }else{$asset=substr($request,strlen(self::ROUTE)+1);}
        if(!self::valid_path($asset)){status_header(404);exit;}
        try{[$z,$tmp]=self::open_bundle();}catch(Throwable $e){status_header(503);exit;}
        $stat=$z->statName($asset);
        if($stat===false){$z->close();fclose($tmp);status_header(404);exit;}
        $stream=$z->getStream($asset);
        if(!$stream){$z->close();fclose($tmp);status_header(404);exit;}
        $ext=strtolower(pathinfo($asset,PATHINFO_EXTENSION));
        $types=['html'=>'text/html; charset=utf-8','js'=>'application/javascript; charset=utf-8','css'=>'text/css; charset=utf-8','json'=>'application/json; charset=utf-8','png'=>'image/png','jpg'=>'image/jpeg','jpeg'=>'image/jpeg','webp'=>'image/webp','svg'=>'image/svg+xml','gif'=>'image/gif','wasm'=>'application/wasm','woff'=>'font/woff','woff2'=>'font/woff2','ttf'=>'font/ttf','txt'=>'text/plain; charset=utf-8','csv'=>'text/csv; charset=utf-8','md'=>'text/plain; charset=utf-8','pdf'=>'application/pdf','gz'=>'application/gzip','zip'=>'application/zip'];
        status_header(200);header('Content-Type: '.($types[$ext]??'application/octet-stream'));header('Content-Length: '.$stat['size']);
        if(($_SERVER['REQUEST_METHOD']??'GET')!=='HEAD')fpassthru($stream);
        fclose($stream);$z->close();fclose($tmp);exit;
    }
}
Atlas_Clarus_RC366_Public_BYOS::boot();
