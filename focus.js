import { redirectTarget } from './routes.js?v=1';

// 1. 兼容旧版锚点分享链接（如 /#strategy-v1、/#experience-lab）
const pageId = document.documentElement.dataset.page || 'top';
if (pageId === 'top' && location.hash) {
  const next = redirectTarget('top', location.hash, location.search);
  if (next) location.replace(next);
}

// 2. 渐显动效（尊重减少动态效果设置）
const reveals = [...document.querySelectorAll('.reveal')];
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
if (reduceMotion || !('IntersectionObserver' in window)) {
  reveals.forEach((el) => el.classList.add('in'));
} else {
  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.08, rootMargin: '0px 0px -30px 0px' },
  );
  reveals.forEach((el) => io.observe(el));
}

// 3. 键盘左右翻页
addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  const tag = document.activeElement?.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || document.activeElement?.isContentEditable) return;
  if (e.key === 'ArrowRight' && document.body.dataset.next) {
    location.href = document.body.dataset.next;
  } else if (e.key === 'ArrowLeft' && document.body.dataset.prev) {
    location.href = document.body.dataset.prev;
  }
});

// 4. 首页：库存环交互（30 枚装 · 每人每日约 0.9 枚 · 预留 2 天配送）
const ringDemo = document.getElementById('ring-demo');
if (ringDemo) {
  const usedCircle = ringDemo.querySelector('.used');
  const windowCircle = ringDemo.querySelector('.window');
  const daysEl = document.getElementById('ring-days');
  const stockEl = document.getElementById('ring-stock');
  const noticeEl = document.getElementById('notice-text');
  const buttons = [...ringDemo.querySelectorAll('[data-people]')];

  const rOuter = 150;
  const cOuter = 2 * Math.PI * rOuter;
  const rInner = 128;
  const cInner = 2 * Math.PI * rInner;

  usedCircle.style.strokeDasharray = `${cOuter}`;
  windowCircle.style.strokeDasharray = `${cInner}`;

  // 演示模型参数：30 枚装，每人日均 0.9 枚
  const presets = {
    1: { label: '1 人家庭', days: '第 28–31 天', remain: 4, ratio: 0.22, winStart: 0.72, winLen: 0.16 },
    2: { label: '2 人家庭', days: '第 13–15 天', remain: 5, ratio: 0.25, winStart: 0.68, winLen: 0.17 },
    3: { label: '3 人家庭', days: '第 8–10 天', remain: 6, ratio: 0.28, winStart: 0.64, winLen: 0.18 },
    4: { label: '4 人家庭', days: '第 6–8 天', remain: 7, ratio: 0.30, winStart: 0.60, winLen: 0.20 },
    5: { label: '5+ 人家庭', days: '第 4–6 天', remain: 8, ratio: 0.32, winStart: 0.56, winLen: 0.22 },
  };

  function updateRing(n) {
    const p = presets[n] || presets[3];
    // 外环：当前剩余鸡蛋占比（从满环消耗到提醒窗口前夕）
    usedCircle.style.strokeDashoffset = `${cOuter * (1 - p.ratio)}`;
    // 内环：建议提醒窗口弧段
    const arcLen = cInner * p.winLen;
    windowCircle.style.strokeDasharray = `${arcLen} ${cInner - arcLen}`;
    windowCircle.style.strokeDashoffset = `${-cInner * p.winStart}`;

    daysEl.textContent = p.days;
    stockEl.textContent = `30 枚装 · ${p.label}`;
    noticeEl.textContent = `按 ${p.label}食用估计，剩余约 ${p.remain} 枚。`;
    buttons.forEach((b) => b.setAttribute('aria-pressed', String(Number(b.dataset.people) === Number(n))));
  }

  buttons.forEach((b) => b.addEventListener('click', () => updateRing(b.dataset.people)));
  requestAnimationFrame(() => updateRing(3));
}

// 5. Rhythm 产品页：手机原型交互
const phone = document.getElementById('phone');
if (phone) {
  const homeBtns = [...phone.querySelectorAll('[data-home]')];
  const fbBtns = [...phone.querySelectorAll('[data-fb]')];
  const winEl = document.getElementById('ph-window');
  const barEl = document.getElementById('ph-bar');
  const metaEl = document.getElementById('ph-meta');
  const replyEl = document.getElementById('ph-reply');

  const homes = {
    mine: {
      window: '第 8–10 天',
      bar: '47%',
      meta: '3 人食用 · 预计剩余 14 枚 · Omega-3 日常装',
      prompt: '选择一个反馈，看看系统如何回应。',
    },
    parents: {
      window: '第 12–15 天',
      bar: '34%',
      meta: '2 人食用 · 预计剩余 10 枚 · 爸妈的家独立授权',
      prompt: '已切换至“爸妈的家”：独立库存、独立配送地址与提醒节奏。',
    },
    other: {
      window: '按需开启',
      bar: '0%',
      meta: '可为亲友或第二居所单独建档，不混用消耗记录',
      prompt: '新增家庭仅在本人确认后开启提醒，随时可单独暂停。',
    },
  };

  const replies = {
    need: '已确认需求 → 弹出常购规格“Omega-3 30 枚装”一键续购，由您确认后下单。',
    stock: '已记录“还有库存” → 本次提醒结束，消耗模型放慢，延后 4 天再评估。',
    bought: '已记录“已在其他渠道购买” → 重置本周期起算日，避免重复打扰。',
    pause: '已立即暂停本家庭补货提醒 → 保持静默，直到您主动重新开启。',
  };

  let currentHome = 'mine';

  homeBtns.forEach((b) => {
    b.addEventListener('click', () => {
      currentHome = b.dataset.home;
      const h = homes[currentHome] || homes.mine;
      winEl.textContent = h.window;
      barEl.style.width = h.bar;
      metaEl.textContent = h.meta;
      replyEl.textContent = h.prompt;
      homeBtns.forEach((btn) => btn.setAttribute('aria-pressed', String(btn === b)));
      fbBtns.forEach((btn) => btn.setAttribute('aria-pressed', 'false'));
    });
  });

  fbBtns.forEach((b) => {
    b.addEventListener('click', () => {
      replyEl.textContent = replies[b.dataset.fb] || '';
      fbBtns.forEach((btn) => btn.setAttribute('aria-pressed', String(btn === b)));
    });
  });
}

// 6. 机制页：消费者反馈 → 系统决策演示
const fbDemo = document.getElementById('fb-demo');
if (fbDemo) {
  const btns = [...fbDemo.querySelectorAll('[data-k]')];
  const readEl = document.getElementById('fb-read');
  const actEl = document.getElementById('fb-act');
  const learnEl = document.getElementById('fb-learn');

  const cases = {
    need: {
      read: '消耗估计准确，该家庭正处于真实补货窗口。',
      act: '推送常购商品一键续购入口，同时提供弹性周期购选项（按期确认，无自动扣款）。',
      learn: '记录“命中一次真实需求”，维持当前家庭日耗估计权重。',
    },
    stock: {
      read: '实际消耗慢于预期（例如近期外出、聚餐或人数变化）。',
      act: '立即结束本次提醒，按频控规则顺延 3–5 天后再重新评估。',
      learn: '调低该家庭的日均消耗估计，放宽下一次补货窗口。',
    },
    bought: {
      read: '该家庭已在商超或其他渠道完成补货，短期内无需求。',
      act: '立刻停止本轮催促，不重复推荐同规格商品。',
      learn: '以当天作为新一轮库存起点，标记“多渠道采购型”特征，避免误判流失。',
    },
    pause: {
      read: '消费者明确表达“暂不希望被打扰”。',
      act: '触达许可立即切换为暂停，后续所有主动补货提醒保持静默。',
      learn: '将“退出率 / 暂停率”回流为护栏指标，用于复盘提醒时机与频次是否过密。',
    },
  };

  function selectCase(k) {
    const c = cases[k] || cases.need;
    readEl.textContent = c.read;
    actEl.textContent = c.act;
    learnEl.textContent = c.learn;
    btns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.k === k)));
  }

  btns.forEach((b) => b.addEventListener('click', () => selectCase(b.dataset.k)));
  selectCase('need');
}
