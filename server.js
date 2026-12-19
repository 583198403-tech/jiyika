'use strict';
/* 记忆卡 本地静态服务器（零依赖，Node.js） */
var http=require('http');
var fs=require('fs');
var path=require('path');
var os=require('os');

var ROOT=__dirname;
var PORT=parseInt(process.argv[2]||process.env.PORT||'8000',10);
var MIME={
  '.html':'text/html; charset=utf-8',
  '.js':'text/javascript; charset=utf-8',
  '.css':'text/css; charset=utf-8',
  '.json':'application/json; charset=utf-8',
  '.webmanifest':'application/manifest+json; charset=utf-8',
  '.png':'image/png',
  '.svg':'image/svg+xml',
  '.ico':'image/x-icon',
  '.txt':'text/plain; charset=utf-8'
};

var SYNC_FILE=path.join(ROOT,'.sync-data.json');
var syncData=null;
try{ syncData=JSON.parse(fs.readFileSync(SYNC_FILE,'utf8')); }catch(e){ syncData=null; }

function handleSync(req,res){
  if(req.method==='GET'){
    if(!syncData){
      res.writeHead(404,{'Content-Type':'application/json; charset=utf-8'});
      res.end('{"ok":false,"message":"no data"}');
      return;
    }
    res.writeHead(200,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-cache'});
    res.end(JSON.stringify(syncData));
    return;
  }
  if(req.method==='POST'){
    var chunks=[],size=0;
    req.on('error',function(){});
    req.on('data',function(c){
      size+=c.length;
      if(size>10*1024*1024){req.destroy();return;}
      chunks.push(c);
    });
    req.on('end',function(){
      var body=Buffer.concat(chunks).toString('utf8');
      try{
        var data=JSON.parse(body);
        if(!data||!Array.isArray(data.decks)){
          res.writeHead(400,{'Content-Type':'application/json; charset=utf-8'});
          res.end('{"ok":false,"message":"invalid data"}');
          return;
        }
        syncData=data;
        try{ fs.writeFileSync(SYNC_FILE,body); }catch(e){}
        var cards=0;
        data.decks.forEach(function(d){ cards+=Array.isArray(d.cards)?d.cards.length:0; });
        res.writeHead(200,{'Content-Type':'application/json; charset=utf-8'});
        res.end(JSON.stringify({ok:true,decks:data.decks.length,cards:cards}));
      }catch(e){
        res.writeHead(400,{'Content-Type':'application/json; charset=utf-8'});
        res.end('{"ok":false,"message":"bad json"}');
      }
    });
    return;
  }
  res.writeHead(405,{'Content-Type':'text/plain; charset=utf-8'});
  res.end('405 Method Not Allowed');
}

function handler(req,res){
  var u;
  try{
    u=decodeURIComponent(req.url.split('?')[0].split('#')[0]);
  }catch(e){
    res.writeHead(400,{'Content-Type':'text/plain; charset=utf-8'});
    res.end('400 Bad Request');
    return;
  }
  if(u==='/sync'){handleSync(req,res);return;}
  if(u==='/')u='/index.html';
  var file=path.normalize(path.join(ROOT,u));
  if(file!==ROOT&&file.indexOf(ROOT+path.sep)!==0){
    res.writeHead(403,{'Content-Type':'text/plain; charset=utf-8'});
    res.end('403 Forbidden');
    return;
  }
  fs.readFile(file,function(err,data){
    if(err){
      res.writeHead(404,{'Content-Type':'text/plain; charset=utf-8'});
      res.end('404 未找到: '+u);
      return;
    }
    res.writeHead(200,{
      'Content-Type':MIME[path.extname(file).toLowerCase()]||'application/octet-stream',
      'Cache-Control':'no-cache'
    });
    res.end(data);
  });
}

function lanIPs(){
  var ips=[];
  var ifs=os.networkInterfaces();
  Object.keys(ifs).forEach(function(name){
    (ifs[name]||[]).forEach(function(ni){
      if(ni.family==='IPv4'&&!ni.internal)ips.push(ni.address);
    });
  });
  return ips;
}

function printInfo(p){
  console.log('');
  console.log('==============================================');
  console.log('  记忆卡 本地服务器已启动');
  console.log('  本机访问:  http://127.0.0.1:'+p+'/');
  lanIPs().forEach(function(ip){
    console.log('  手机访问:  http://'+ip+':'+p+'/   (手机需连接同一 Wi-Fi)');
  });
  console.log('  按 Ctrl+C 停止服务器');
  console.log('==============================================');
  console.log('');
}

function tryListen(p){
  if(p>PORT+10){
    console.error('端口 '+PORT+'~'+(PORT+10)+' 均被占用，请关闭占用程序后重试。');
    process.exit(1);
    return;
  }
  var srv=http.createServer(handler);
  srv.once('error',function(e){
    if(e.code==='EADDRINUSE'){
      console.log('端口 '+p+' 被占用，尝试端口 '+(p+1)+' …');
      tryListen(p+1);
    }else{
      console.error(e);
      process.exit(1);
    }
  });
  srv.listen(p,function(){printInfo(p);});
}

tryListen(PORT);
