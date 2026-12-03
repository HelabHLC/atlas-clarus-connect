<?php
/**
 * Plugin Name: ATLAS Clarus — UBE03 Runtime Switch
 * Description: Visual spectral catalogue and fixed-reference handoff; reversible UBE02 update.
 * Version: 1.0.0
 * Requires at least: 6.0
 * Requires PHP: 7.4
 * License: GPL-2.0-or-later
 */
if (!defined('ABSPATH')) exit;
final class Atlas_UBE03_Switch {
    const STATE='atlas_ube03_switch_state_v1';
    const PATH='atlas_clarus_browser_edition_runtime_path';
    const SHA='atlas_clarus_browser_edition_runtime_sha256';
    const AT='atlas_clarus_browser_edition_installed_at';
    const PREVIOUS='atlas_clarus_browser_edition_previous_runtime';
    private static function config() {
        $c=json_decode(file_get_contents(__DIR__.'/patches.json'),true);
        if (!is_array($c) || ($c['version']??'')!=='UBE03-1.0.0') throw new RuntimeException('Invalid UBE03 configuration.');
        return $c;
    }
    private static function check($condition,$message) { if (!$condition) throw new RuntimeException($message); }
    private static function checked_file($file,$hash) {
        self::check(is_file($file)&&!is_link($file)&&is_readable($file)&&hash_equals($hash,hash_file('sha256',$file)),'File verification failed: '.basename($file));
    }
    private static function patch($s,$p) {
        self::check(hash_equals($p['before'],hash('sha256',$s)),'Unexpected source version.');
        foreach ($p['ops'] as $op) {
            list($mode,$old,$new)=$op;
            if ($mode==='one') { self::check(substr_count($s,$old)===1,'Patch anchor mismatch.'); $s=str_replace($old,$new,$s); }
            else { self::check($mode==='last'&&($pos=strrpos($s,$old))!==false,'Missing final body anchor.'); $s=substr_replace($s,$new,$pos,strlen($old)); }
        }
        self::check(hash_equals($p['after'],hash('sha256',$s)),'Patched file verification failed.');
        return $s;
    }
    private static function save($path,$bytes) { self::check(file_put_contents($path,$bytes,LOCK_EX)===strlen($bytes),'Could not write staged file.'); }
    private static function acms_dir() { return WP_PLUGIN_DIR.'/atlas-clarus-acms-public/runtime'; }
    public static function activate() {
        try { self::switch_runtime(); } catch (Throwable $e) { wp_die(esc_html('UBE03 not activated. Existing runtime retained. '.$e->getMessage())); }
    }
    public static function switch_runtime() {
        self::check(class_exists('ATLAS_Clarus_Browser_Edition') && class_exists('Atlas_UBE02_Switch'),'Existing Browser Edition and UBE02 Switch plugins are required.');
        $c=self::config(); $uploads=wp_upload_dir();
        self::check(empty($uploads['error']),'Uploads unavailable.');
        $base=realpath($uploads['basedir'].'/atlas-clarus-browser-edition');
        $old=get_option(self::PATH,''); $source=realpath($old);
        self::check($base&&$source&&strpos($source.DIRECTORY_SEPARATOR,$base.DIRECTORY_SEPARATOR)===0&&$source!==$base,'Original runtime directory unavailable.');
        $existing=get_option(self::STATE,[]);
        if (is_array($existing)&&($existing['new_path']??null)===$old) { self::check(is_readable($source.'/index.html'),'Previously activated UBE03 unavailable.'); return; }
        self::check(get_option(self::SHA,'')===$c['base_manifest_sha256'],'Wrong original runtime release; no switch performed.');
        self::checked_file($source.'/SHA256SUMS.txt',$c['base_manifest_sha256']);
        $lines=file($source.'/SHA256SUMS.txt',FILE_IGNORE_NEW_LINES|FILE_SKIP_EMPTY_LINES);
        self::check(is_array($lines)&&count($lines)===$c['base_files'],'Unexpected source manifest size.');
        $files=[];
        foreach ($lines as $line) {
            self::check(preg_match('/^([a-f0-9]{64})\s+([^\r\n]+)$/D',$line,$m)===1,'Invalid manifest entry.');
            $rel=$m[2]; self::check($rel!==''&&$rel[0]!=='/'&&strpos($rel,'\\')===false&&!preg_match('#(^|/)\.\.?(/|$)#',$rel)&&!isset($files[$rel]),'Invalid manifest path.');
            $f=realpath($source.'/'.$rel); self::check($f&&strpos($f,$source.DIRECTORY_SEPARATOR)===0,'Manifest file outside runtime.');
            self::checked_file($source.'/'.$rel,$m[1]); $files[$rel]=$m[1];
        }
        $ad=self::acms_dir(); self::checked_file($ad.'/ACMS_Public_Research_Beta.html',$c['patches']['acms']['before']);
        $gzip=$ad.'/library/ACMS_Open_Reference_RC1.csv.gz'; self::check(is_file($gzip)&&filesize($gzip)===$c['acms_gzip_size'],'Existing ACMS extension unavailable.');
        self::checked_file($gzip,$c['acms_gzip_sha256']);
        // Validate the ACMS adapter before switching, without storing another copy of its data.
        self::patch(file_get_contents($ad.'/ACMS_Public_Research_Beta.html'),$c['patches']['acms']);
        $dest=$base.'/UBE03-1.0.0-'.wp_generate_uuid4();
        self::check(wp_mkdir_p($dest),'Cannot create staged runtime.');
        foreach ($files as $rel=>$h) {
            $out=$dest.'/'.$rel; self::check(wp_mkdir_p(dirname($out)),'Cannot create staged directory.');
            if (isset($c['patches'][$rel])) { self::save($out,self::patch(file_get_contents($source.'/'.$rel),$c['patches'][$rel])); $files[$rel]=$c['patches'][$rel]['after']; }
            else { self::check(copy($source.'/'.$rel,$out),'Cannot copy verified runtime file.'); }
            self::checked_file($out,$files[$rel]);
        }
        // The base manifest is kept byte-exact for legacy consumers; separate versioned extension manifest and updated checksums describe this runtime.
        $metadata=json_encode(['version'=>$c['version'],'base_manifest_sha256'=>$c['base_manifest_sha256'],'base_files_verified'=>count($lines),'acms_gzip_sha256'=>$c['acms_gzip_sha256'],'shared_catalogue'=>'171658_OPTIONAL','base_master_rows'=>13283,'physical_proof'=>false],JSON_PRETTY_PRINT|JSON_UNESCAPED_SLASHES)."\n";
        self::save($dest.'/UBE03_MANIFEST.json',$metadata); $files['UBE03_MANIFEST.json']=hash('sha256',$metadata); ksort($files);
        $sum=''; foreach($files as $rel=>$h) $sum.=$h.'  '.$rel."\n"; self::save($dest.'/SHA256SUMS.txt',$sum);
        $snapshot=['path'=>$old,'sha'=>get_option(self::SHA,''),'at'=>get_option(self::AT,''),'previous'=>get_option(self::PREVIOUS,false),'new_path'=>$dest,'new_sha'=>hash('sha256',$sum)];
        self::check(get_option(self::PATH,'')===$old && get_option(self::SHA,'')===$snapshot['sha'],'Runtime changed during staging.');
        update_option(self::STATE,$snapshot,false); self::check(get_option(self::STATE,[])===$snapshot,'Could not save rollback state.');
        // All validation is complete. Switch the path last; original files never edited.
        try {
            update_option(self::PREVIOUS,['path'=>$old,'sha'=>$snapshot['sha'],'at'=>$snapshot['at']],false);
            update_option(self::SHA,$snapshot['new_sha'],false); update_option(self::AT,gmdate('c'),false);
            self::check(get_option(self::SHA,'')===$snapshot['new_sha'],'Could not save runtime identity.');
            update_option(self::PATH,$dest,false); self::check(get_option(self::PATH,'')===$dest,'Could not switch runtime.');
        } catch(Throwable $e) { self::restore($snapshot); throw $e; }
    }
    private static function restore($s) {
        update_option(self::PATH,$s['path'],false); update_option(self::SHA,$s['sha'],false); update_option(self::AT,$s['at'],false);
        if ($s['previous']===false) delete_option(self::PREVIOUS); else update_option(self::PREVIOUS,$s['previous'],false);
    }
    public static function deactivate() {
        $s=get_option(self::STATE,[]);
        if (is_array($s)&&isset($s['new_path'],$s['path'])&&get_option(self::PATH,'')===$s['new_path']&&is_readable($s['path'].'/index.html')) self::restore($s);
        // Keep both versions on disk; never delete existing data or user palettes.
    }
    public static function serve_adapter() {
        if (get_query_var('atlas_clarus_browser_asset',null)!=='ube02/acms.html') return;
        $s=get_option(self::STATE,[]); if (!isset($s['new_path'])||get_option(self::PATH,'')!==$s['new_path']) return;
        try { $c=self::config(); $f=self::acms_dir().'/ACMS_Public_Research_Beta.html'; self::checked_file($f,$c['patches']['acms']['before']); $html=self::patch(file_get_contents($f),$c['patches']['acms']); }
        catch(Throwable $e) { status_header(503); nocache_headers(); header('Content-Type: text/plain; charset=utf-8'); echo 'ACMS UBE03 adapter unavailable. Use the existing ACMS page.'; exit; }
        while(ob_get_level()) ob_end_clean(); status_header(200); header('Content-Type: text/html; charset=utf-8'); header('X-Content-Type-Options: nosniff'); header('Cache-Control: no-cache, must-revalidate'); header('Content-Length: '.strlen($html)); echo $html; exit;
    }
}
register_activation_hook(__FILE__,['Atlas_UBE03_Switch','activate']);
register_deactivation_hook(__FILE__,['Atlas_UBE03_Switch','deactivate']);
add_action('template_redirect',['Atlas_UBE03_Switch','serve_adapter'],-20);
