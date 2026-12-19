'use strict';
/* 语法与静态资源检查（无网络依赖） */
var fs = require('node:fs');
var path = require('node:path');
var root = path.resolve(__dirname, '..');

function fail(msg) {
  console.error('FAIL ' + msg);
  process.exit(1);
}

var html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
var m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) fail('index.html 中未找到内联脚本');
try {
  new Function(m[1]);
  console.log('OK 内联 JS 语法正确 (' + m[1].split('\n').length + ' 行)');
} catch (e) {
  fail('内联 JS 语法错误: ' + e.message);
}

['sw.js', 'server.js'].forEach(function (f) {
  try {
    new Function(fs.readFileSync(path.join(root, f), 'utf8'));
    console.log('OK ' + f + ' 语法正确');
  } catch (e) {
    fail(f + ' 语法错误: ' + e.message);
  }
});

var refs = [
  'manifest.webmanifest', 'favicon.svg',
  'icon-192.png', 'icon-512.png',
  'icon-maskable-512.png', 'apple-touch-icon.png',
  'server.py', 'start.bat', 'README.md'
];
refs.forEach(function (f) {
  if (!fs.existsSync(path.join(root, f))) fail('缺少文件: ' + f);
});
console.log('OK 所有引用文件存在');

try {
  JSON.parse(fs.readFileSync(path.join(root, 'manifest.webmanifest'), 'utf8'));
  console.log('OK manifest 是合法 JSON');
} catch (e) {
  fail('manifest 解析失败: ' + e.message);
}
console.log('全部检查通过');
