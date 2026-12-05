<?php
// Execute actual wrapper and real ZIP reads with a minimal WordPress shim.
// Not a live WordPress, cache, or IONOS test.
error_reporting(E_ALL);
set_error_handler(function($s,$m,$f,$l) { if (error_reporting() & $s) { throw new ErrorException($m,0,$s,$f,$l); } return false; });
function check($ok,$msg) { if (!$ok) { throw new RuntimeException($msg); } }
class Denied extends RuntimeException {}
function wp_die($m,$title='',$args=array()) { throw new Denied($m, $args['response'] ?? 0); }
function nocache_headers() {}
function add_action($name,$callback) { $GLOBALS['hooks'][]=$name; }
function wp_get_environment_type() { return $GLOBALS['env']; }
function home_url($path) { return $GLOBALS['home'].$path; }
function site_url($path) { return $GLOBALS['site'].$path; }
function admin_url($path) { return $GLOBALS['site'].'/wp-admin/'.$path; }
function is_user_logged_in() { return $GLOBALS['logged']; }
function current_user_can($cap) { return $cap==='manage_options' && $GLOBALS['admin']; }
function wp_unslash($s) { return $s; }
function wp_verify_nonce($n,$a) { return $n==='valid' && $a==='atlas_clarus_ci04_preview'; }
function invoke($name) { $m=new ReflectionMethod('ATLAS_Clarus_CI04_Private',$name); $m->setAccessible(true); return $m->invoke(null); }
function deny_test() { try { invoke('authorize'); } catch (Denied $e) { check($e->getCode()===403,'wrong denial status'); return; } throw new RuntimeException('access was not denied'); }
define('ABSPATH', __DIR__.'/');
define('ATLAS_CLARUS_CI04_STAGING_ORIGIN','https://staging.example.test');
$env='staging'; $home=$site='https://staging.example.test'; $logged=$admin=true; $hooks=array();
$_GET['_wpnonce']='valid';
$root=$argv[1];
require $root.'/atlas-clarus-ci04-private.php';
check($hooks===array('admin_menu','admin_post_atlas_clarus_ci04_preview','admin_post_nopriv_atlas_clarus_ci04_preview'),'unexpected public/mutation hook');
check(ATLAS_Clarus_CI04_Private::staging_allowed(),'staging rejected');
invoke('authorize');
$env='production'; deny_test(); $env='staging';
$home='https://arbe-lambda-star.com'; deny_test(); $home='https://staging.example.test';
$site='https://other.example.test'; deny_test(); $site=$home;
$logged=false; deny_test(); $logged=true;
$admin=false; deny_test(); $admin=true;
$_GET['_wpnonce']='wrong'; deny_test(); unset($_GET['_wpnonce']); deny_test();
$_GET['_wpnonce']=array('valid'); deny_test(); $_GET['_wpnonce']='valid'; invoke('authorize');
$html=invoke('read_html');
check(strpos($html,'v0.2.1-rc1-acms-navigation')!==false,'version missing');
check(substr_count($html,'href="https://arbe-lambda-star.com/atlas-clarus-acms/"')===1,'link mismatch');
check(hash('sha256',$html)===trim(file_get_contents($argv[2])),'served HTML differs from bundle');
$path=$root.'/payload.php'; $original=file_get_contents($path);
try {
    file_put_contents($path, "<?php return 'broken';");
    $failed=false;
    try { invoke('read_html'); } catch (RuntimeException $e) { $failed=true; }
    check($failed,'tampered payload accepted');
} finally { file_put_contents($path,$original); }
echo "PASS: real PHP ZIP extraction, pinned HTML bytes, staging/production/anonymous/non-admin/nonce guards, tamper rejection, no public or mutation hooks\n";
