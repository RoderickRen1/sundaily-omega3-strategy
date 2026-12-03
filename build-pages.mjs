import { mkdir,writeFile } from 'node:fs/promises';
import { routes,legacyPaths } from './routes.js';

const origin='https://roderickren1.github.io/sundaily-omega3-strategy/';
const styles=['style.css?v=8','strategy-v2.css?v=8','growth-conversion.css?v=8','experience-lab.css?v=8',
  'growth-lab.css?v=8','growth-workbenches.css?v=8','keynote.css?v=1','platform.css?v=1'];
const shell=(route,relative)=>`<!doctype html>
<html lang="zh-CN" data-page="${route.id}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="${route.id==='top'?'#211b16':'#fbfaf7'}">
  <meta name="description" content="圣迪乐消费者经营战略平台。探索会员战略体系、转化与周期购深化及交互实验室。">
  <meta property="og:title" content="${route.label} · SUNDaily Membership">
  <meta property="og:type" content="website">
  <meta property="og:url" content="${origin}${route.path?route.path+'/':''}">
  <meta property="og:image" content="${origin}assets/hero-egg.jpg">
  <link rel="canonical" href="${origin}${route.path?route.path+'/':''}">
  <title>${route.id==='top'?'圣迪乐消费者经营战略平台':route.label+' · 圣迪乐 '+route.version.toUpperCase()+'.0'} | SUNDaily Membership</title>
  <link rel="icon" href="${relative}assets/mark.svg">
  ${styles.map(style=>`<link rel="stylesheet" href="${relative}${style}">`).join('\n  ')}
  <script type="module" src="${relative}app.js?v=10"></script>
</head>
<body>
  <a class="skip" href="#main">跳至主内容</a>
  <header class="site-header">
    <div class="nav-shell">
      <a class="brand" href="${relative}"><img src="${relative}assets/mark.svg" width="33" height="33" alt=""><strong>SUNDaily</strong></a>
      <nav class="platform-nav" aria-label="全站导航" id="nav">
        <a href="${relative}">首页</a><a href="${relative}v1/">V1.0 <span>战略体系</span></a><a href="${relative}v2/">V2.0 <span>经营深化</span></a>
      </nav>
      <div class="nav-actions"><button id="present" type="button" class="button button-small">汇报模式</button><button id="menu-button" type="button" class="button button-small" aria-expanded="false" aria-controls="mobile-nav" hidden>章节目录</button></div>
    </div>
    <nav id="mobile-nav" class="mobile-nav" aria-label="当前工作空间目录" hidden></nav>
    <div class="progress-track" aria-hidden="true"><div id="reading-progress"></div></div>
  </header>
  <noscript><p class="wrap">请启用 JavaScript 以使用战略工作空间的交互内容。</p></noscript>
  <div id="platform" class="platform-layout"><aside id="workspace-nav" hidden></aside><main id="main" tabindex="-1"><div id="chapters"></div></main></div>
  <footer class="site-footer"><div class="wrap"><span>圣迪乐 Omega-3 · 战略展示与交互原型</span><a href="${relative}">返回首页</a></div></footer>
  <div id="present-controls" class="present-controls" role="group" aria-label="汇报控制" hidden>
    <div class="present-position"><strong>汇报模式</strong><select id="slide-jump" aria-label="当前章节与跳转"></select><output id="slide-label" aria-label="章节进度" aria-live="polite"></output></div>
    <div class="present-actions">
      <button type="button" class="button button-small" id="prev-slide">上一章</button><button type="button" class="button button-small" id="next-slide">下一章</button>
      <button type="button" class="button button-small" id="fullscreen">全屏</button><button type="button" class="button button-small" id="exit-present">退出汇报</button>
    </div>
    <p id="present-shortcuts" class="present-shortcuts">← / → 切换章节 · Esc 退出汇报</p>
    <p id="present-feedback" class="present-feedback" role="status" hidden>无法启用全屏，仍可继续汇报。</p>
  </div>
  <dialog id="detail-dialog" aria-labelledby="dialog-title"><header><p class="eyebrow">行业机制参考</p><form method="dialog"><button class="button button-small" aria-label="关闭案例详情">关闭</button></form></header><div id="dialog-body"></div></dialog>
</body>
</html>
`;

for(const route of Object.values(routes)){
  if(route.id==='top')continue; // 首页与家庭补给主线由 build_focus.py 生成
  const dir=route.path||'.';
  await mkdir(dir,{recursive:true});
  await writeFile(dir+'/index.html',shell(route,route.path?'../'.repeat(route.path.split('/').length):'./'));
}
for(const [alias,id] of Object.entries(legacyPaths)){
  const target='../'+routes[id].path+'/';
  await mkdir(alias,{recursive:true});
  await writeFile(alias+'/index.html',`<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>${routes[id].label} · 圣迪乐</title><link rel="canonical" href="${target}"><script>location.replace(${JSON.stringify(target)}+location.search+location.hash)</script><a href="${target}">前往${routes[id].label}</a></html>\n`);
}
console.log(`Generated ${Object.keys(routes).length} pages and ${Object.keys(legacyPaths).length} compatibility entries.`);
