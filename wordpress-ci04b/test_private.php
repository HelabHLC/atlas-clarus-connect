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
function get_page_by_path($slug,$type,$post_type) { return $GLOBALS['has_page'] && $slug==='yamato' && $post_type==='page' ? (object) array('ID'=>41,'post_status'=>'private') : null; }
function get_permalink($id) { return $GLOBALS['permalink']; }
function is_page($slug) { return $GLOBALS['on_yamato'] && $slug==='yamato'; }
function wp_nonce_url($url,$action) { return $url.'&_wpnonce=valid'; }
class TestBar { public $nodes=array(); function add_node($node) { $this->nodes[]=$node; } }
function home_url($path) { return $GLOBALS['home'].$path; }
function site_url($path) { return $GLOBALS['site'].$path; }
function admin_url($path) { return $GLOBALS['site'].'/wp-admin/'.$path; }
function is_user_logged_in() { return $GLOBALS['logged']; }
function current_user_can($cap) { return $cap==='manage_options' && $GLOBALS['admin']; }
function wp_unslash($s) { return $s; }
function wp_verify_nonce($n,$a) { return $n==='valid' && $a==='atlas_clarus_ci04b_yamato_preview'; }
function invoke($name) { $m=new ReflectionMethod('ATLAS_Clarus_CI04B_Yamato',$name); $m->setAccessible(true); return $m->invoke(null); }
function deny_test() { try { invoke('authorize'); } catch (Denied $e) { check($e->getCode()===403,'wrong denial status'); return; } throw new RuntimeException('access was not denied'); }
define('ABSPATH', __DIR__.'/');
define('OBJECT','OBJECT');
$home=$site='https://arbe-lambda-star.com'; $permalink=$home.'/yamato/'; $has_page=$on_yamato=true;
$logged=$admin=true; $hooks=array();
$_GET['_wpnonce']='valid';
$root=$argv[1];
require $root.'/atlas-clarus-ci04b-yamato.php';
check($hooks===array('admin_menu','admin_bar_menu','admin_post_atlas_clarus_ci04b_yamato_preview','admin_post_nopriv_atlas_clarus_ci04b_yamato_preview'),'unexpected public/mutation hook');
check(ATLAS_Clarus_CI04B_Yamato::yamato_allowed(),'Yamato rejected');
invoke('authorize');
$home='https://other.example.test'; deny_test(); $home='https://arbe-lambda-star.com';
$site='https://other.example.test'; deny_test(); $site=$home;
$has_page=false; deny_test(); $has_page=true;
$permalink=$home.'/wrong/'; deny_test(); $permalink=$home.'/yamato/';
$bar=new TestBar(); ATLAS_Clarus_CI04B_Yamato::yamato_admin_link($bar); check(count($bar->nodes)===1,'missing Yamato admin link');
$on_yamato=false; ATLAS_Clarus_CI04B_Yamato::yamato_admin_link($bar); check(count($bar->nodes)===1,'link leaked outside Yamato'); $on_yamato=true;
$logged=false; deny_test(); $logged=true;
$admin=false; deny_test(); $admin=true;
$_GET['_wpnonce']='wrong'; deny_test(); unset($_GET['_wpnonce']); deny_test();
$_GET['_wpnonce']=array('valid'); deny_test(); $_GET['_wpnonce']='valid'; invoke('authorize');
$html=invoke('read_html');
check(strpos($html,'v0.2.1-rc1-acms-navigation')!==false,'version missing');
check(substr_count($html,'href="https://arbe-lambda-star.com/atlas-clarus-acms/"')===1,'link mismatch');
check(hash('sha256',$html)===trim(file_get_contents($argv[2])),'served HTML differs from bundle');
$derived=(new ReflectionMethod('ATLAS_Clarus_CI04B_Yamato','yamato_html')); $derived->setAccessible(true);
$yamato=$derived->invoke(null,$html);
$map=array('atlasClarusPalettesV3'=>'atlasClarusYamatoCI04BPalettesV3','atlasClarusPalettesV2'=>'atlasClarusYamatoCI04BPalettesV2','atlasClarusSharedPaletteV1'=>'atlasClarusYamatoCI04BSharedPaletteV1');
foreach ($map as $old=>$new) { check(strpos($yamato,$old)===false && substr_count($yamato,$new)===1,'storage key mismatch'); }
check(str_replace(array_values($map),array_keys($map),$yamato)===$html,'unexpected HTML changes');
file_put_contents($argv[3],$yamato);
$path=$root.'/payload.php'; $original=file_get_contents($path);
try {
    file_put_contents($path, "<?php return 'broken';");
    $failed=false;
    try { invoke('read_html'); } catch (RuntimeException $e) { $failed=true; }
    check($failed,'tampered payload accepted');
} finally { file_put_contents($path,$original); }
echo "PASS: real PHP ZIP extraction, pinned HTML bytes, Yamato/site/anonymous/non-admin/nonce guards and exact storage transform, tamper rejection, no public or mutation hooks\n";
