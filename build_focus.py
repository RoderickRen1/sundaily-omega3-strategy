#!/usr/bin/env python3
"""生成「家庭补给」主线页面：首页 + 4 个主题页 + 战略底座存档。
运行：python3 build_focus.py（不影响 V1/V2 存档页面）
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
ORIGIN = "https://roderickren1.github.io/sundaily-omega3-strategy/"
V = 2

# 从 routes.js 解析路由表，保证与 V1/V2 存档完全同步
routes_src = (ROOT / "routes.js").read_text(encoding="utf-8")
entries = re.findall(
    r"\['([^']+)','([^']*)','([^']+)','([^']*)'(?:,'([^']*)')?\]",
    routes_src,
)
ROUTES = {
    id_: {"id": id_, "path": path, "label": label, "version": ver, "group": grp}
    for id_, path, label, ver, grp in entries
}
V1_IDS = [r["id"] for r in ROUTES.values() if r["version"] == "v1" and not r["group"]]
V2_GROUPS = [
    ("overview", "升级总览"),
    ("conversion", "转化引擎"),
    ("replenishment", "周期购引擎"),
    ("intelligence", "智能经营中枢"),
    ("labs", "体验与验证"),
]

PAGES = [
    {"id": "top", "path": "", "nav": "首页", "no": "", "title": "家里的鸡蛋，还够吃吗？"},
    {"id": "kidswant", "path": "kidswant", "nav": "孩子王启示", "no": "01", "title": "孩子王启示：真正的竞争发生在购买之前"},
    {"id": "rhythm", "path": "rhythm", "nav": "Rhythm 产品", "no": "02", "title": "Rhythm 家庭补给"},
    {"id": "mechanism", "path": "mechanism", "nav": "补货机制", "no": "03", "title": "补货提醒如何运作"},
    {"id": "validation", "path": "validation", "nav": "验证路径", "no": "04", "title": "第一步怎么走"},
]
ARCHIVE = {"id": "archive", "path": "archive", "nav": "战略底座存档", "no": "", "title": "战略底座存档"}

TAG = {
    "fact": '<span class="tag tag--fact">公开事实</span>',
    "hyp": '<span class="tag tag--hyp">圣迪乐 · 拟验证</span>',
    "model": '<span class="tag tag--model">模拟示例</span>',
    "plan": '<span class="tag tag--hyp">拟议方案</span>',
}


def rel(p: str) -> str:
    return "../" * len(p.split("/")) if p else "./"


def href(from_p: str, to_p: str) -> str:
    return rel(from_p) + (to_p + "/" if to_p else "")


def h_route(from_p: str, route_id: str) -> str:
    tp = ROUTES[route_id]["path"]
    return rel(from_p) + (tp + "/" if tp else "")


def shell(page: dict, body: str) -> str:
    idx = next((i for i, p in enumerate(PAGES) if p["id"] == page["id"]), -1)
    prev_p = PAGES[idx - 1] if idx > 0 else None
    next_p = PAGES[idx + 1] if 0 <= idx < len(PAGES) - 1 else None
    r = rel(page["path"])
    nav_parts = []
    for p in PAGES:
        cur = ' aria-current="page"' if p["id"] == page["id"] else ""
        no_tag = f'<small>{p["no"]}</small>' if p["no"] else ""
        nav_parts.append(f'<a href="{href(page["path"], p["path"])}"{cur}>{no_tag}{p["nav"]}</a>')
    nav_html = "".join(nav_parts)
    if idx >= 0:
        prev_link = (
            f'<a class="prev" href="{href(page["path"], prev_p["path"])}">'
            f'<span>← 上一页</span><strong>{prev_p["nav"]}</strong></a>'
            if prev_p
            else ""
        )
        next_link = (
            f'<a class="next" href="{href(page["path"], next_p["path"])}">'
            f'<span>下一页 →</span><strong>{next_p["nav"]}</strong></a>'
            if next_p
            else f'<a class="next" href="{href(page["path"], "")}">'
            f'<span>回到起点 →</span><strong>首页</strong></a>'
        )
        pager = f'<nav class="pager" aria-label="翻页">\n      {prev_link}\n      {next_link}\n    </nav>'
    else:
        pager = ""

    url = ORIGIN + (page["path"] + "/" if page["path"] else "")
    data_prev = f' data-prev="{href(page["path"], prev_p["path"])}"' if prev_p else ""
    data_next = f' data-next="{href(page["path"], next_p["path"])}"' if next_p else ""
    arch_cur = ' aria-current="page"' if page["id"] == "archive" else ""
    kbd_hint = "<kbd>←</kbd> <kbd>→</kbd> 翻页" if idx >= 0 else ""

    return f"""<!doctype html>
<html lang="zh-CN" data-page="{page['id']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#faf7f2">
  <meta name="description" content="圣迪乐会员运营：用需求事件驱动的方法，以 Rhythm 家庭补给与补货提醒经营家庭消耗周期。">
  <meta property="og:title" content="{page['title']} · SUNDaily">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{ORIGIN}assets/hero-egg.jpg">
  <link rel="canonical" href="{url}">
  <title>{page['title']} | 圣迪乐 SUNDaily 家庭补给</title>
  <link rel="icon" href="{r}assets/mark.svg">
  <link rel="stylesheet" href="{r}focus.css?v={V}">
  <script>document.documentElement.classList.add('js')</script>
  <script type="module" src="{r}focus.js?v={V}"></script>
</head>
<body{data_prev}{data_next}>
  <a class="skip" href="#main">跳至主内容</a>
  <header class="f-header">
    <div class="wrap">
      <a class="f-brand" href="{r}"><img src="{r}assets/mark.svg" alt="" width="30" height="30">SUNDaily<small>家庭补给</small></a>
      <nav class="f-nav" aria-label="主线导航">{nav_html}</nav>
      <a class="f-archive" href="{href(page['path'], ARCHIVE['path'])}"{arch_cur}>战略底座存档</a>
    </div>
  </header>
  <main id="main" class="f-main" tabindex="-1">
    <div class="wrap">
{body}
      {pager}
    </div>
  </main>
  <footer class="f-footer"><div class="wrap"><span>圣迪乐 Omega-3 · 会员经营方案原型 · 孩子王数据标注来源，圣迪乐部分为内部假设</span><span>{kbd_hint}</span></div></footer>
</body>
</html>
"""


def head(eyebrow: list[str], h1: str, lead: str = "") -> str:
    eb = "".join(f"<span>{e}</span>" for e in eyebrow)
    ld = f'<p class="lead">{lead}</p>' if lead else ""
    return f"""      <header class="page-head reveal">
        <p class="eyebrow">{eb}</p>
        <h1>{h1}</h1>
        {ld}
      </header>"""


def block(title: str, note: str, html: str) -> str:
    nt = f"<p>{note}</p>" if note else ""
    return f"""      <section class="block reveal">
        <div class="block-head"><h2>{title}</h2>{nt}</div>
        {html}
      </section>"""


def insight(html: str, source: str = "") -> str:
    src = f'<p class="source">{source}</p>' if source else ""
    return f'      <section class="block reveal"><p class="insight"><span>{html}</span></p>{src}</section>'


def render_home(p: str) -> str:
    people_btns = "".join(
        f'<button type="button" data-people="{n}" aria-pressed="{"true" if n == 3 else "false"}">{n}{"+" if n == 5 else ""}</button>'
        for n in [1, 2, 3, 4, 5]
    )
    cards_data = [
        ("孩子王启示", "孩子王经营“成长事件”，圣迪乐经营“消耗事件”。同一种经营方法，不同资产结构。"),
        ("Rhythm 家庭补给", "提醒 → 一键复购 → 弹性周期购 → 长期家庭补给，由消费者自己选。"),
        ("补货提醒机制", "7 步闭环：在对的时刻出现，在不需要时保持安静。"),
        ("验证路径", "首购会员小规模对照：按消耗节点提醒 vs 固定日期触达。"),
    ]
    cards = "".join(
        f'<a class="card{" card--yolk" if k == 1 else ""}" href="{href(p, x["path"])}">'
        f'<span class="num">{x["no"]}</span><h3>{cards_data[k][0]}</h3>'
        f'<p>{cards_data[k][1]}</p><span class="go">进入 →</span></a>'
        for k, x in enumerate(PAGES[1:])
    )
    return f"""      <section class="hero">
        <div class="reveal">
          <p class="eyebrow"><span>SUNDaily Omega-3</span><span>会员经营</span></p>
          <h1>家里的鸡蛋，<br><span class="yolk">还够吃吗？</span></h1>
          <p class="lead">圣迪乐会员运营的下一步：不在品牌想卖货时推送，而在<strong>家庭鸡蛋快吃完时</strong>出现，替家庭省掉“想起来、去买、再挑选”的麻烦。<br>这和孩子王“需求事件驱动”的会员经营方法，异曲同工。</p>
          <div class="hero-actions">
            <a class="btn btn--solid" href="{href(p, 'rhythm')}">看产品 Rhythm →</a>
            <a class="btn btn--ghost" href="{href(p, 'kidswant')}">看孩子王同构逻辑</a>
          </div>
        </div>
        <div class="hero-stage reveal" id="ring-demo">
          <div class="ring-wrap">
            <svg class="ring" viewBox="0 0 340 340" aria-hidden="true">
              <circle class="track" cx="170" cy="170" r="150"/>
              <circle class="used" cx="170" cy="170" r="150"/>
              <circle class="window" cx="170" cy="170" r="128"/>
            </svg>
            <div class="ring-center">
              <img src="{rel(p)}assets/hero-egg.jpg" alt="" width="1280" height="1280">
              <div class="ring-readout" aria-live="polite">
                <small id="ring-label">预计补货窗口</small>
                <strong id="ring-days">第 8–10 天</strong>
                <small id="ring-stock">30 枚装 · 3 人家庭</small>
              </div>
            </div>
          </div>
          <div class="ring-legend"><span><i style="background:var(--yolk)"></i>家中剩余鸡蛋</span><span><i style="background:var(--cocoa)"></i>建议提醒窗口</span></div>
          <div class="people" role="group" aria-label="家庭食用人数"><span>家里几口人吃蛋？</span>
            {people_btns}
          </div>
          <div class="notice" id="ring-notice" aria-hidden="true">
            <img src="{rel(p)}assets/mark.svg" alt="">
            <b>家里的鸡蛋，还够吃吗？</b>
            <p id="notice-text">按 3 人家庭食用估计，剩余约 6 枚。</p>
            <div class="row"><span>正好需要</span><span>还有库存</span><span>已经买了</span></div>
          </div>
          <p class="model-note">演示模型：30 枚装 · 每人每日约 0.9 枚 · 预留 2 天配送 · 非经营数据</p>
        </div>
      </section>
{block("一条主线，四页讲清", "", f'<div class="grid g4">{cards}</div>')}
{insight("孩子王经营<em>成长事件</em>，圣迪乐经营<em>消耗事件</em>：不是在想卖东西时找到用户，而是在用户需要时出现。")}"""


def render_kidswant(p: str) -> str:
    return f"""{head(["01", "孩子王启示", "Kidswant"], "真正的竞争，<br>发生在购买之前", "传统零售争夺的是“已经想买”的那一刻；孩子王更早一步，在需求刚出现时就把服务送到。圣迪乐和孩子王背后是同一套<strong>“识别需求 → 及时服务 → 验证结果”</strong>的经营方法。")}
{block("孩子王做对了什么", "", f'''<div class="stats">
          <div class="stat"><strong>1,500+</strong><span>用户标签，描述家庭与需求特征 {TAG["fact"]}</span></div>
          <div class="stat"><strong>700+</strong><span>智能模型，支持精细化经营决策 {TAG["fact"]}</span></div>
          <div class="stat"><strong>26%+</strong><span>自动化精准营销的 GMV 贡献占比（2025 月均，指定口径）{TAG["fact"]}</span></div>
        </div>
        <div style="height:1.5rem"></div>
        <div class="card card--stone">
          <p class="eyebrow" style="margin-bottom:.6rem"><span>公开案例</span><span>2022 · 孩子王 CTO 分享</span></p>
          <h3 style="margin-bottom:1rem">系统怎样让育儿顾问在正确的时刻出现？</h3>
          <ol class="flow">
            <li><small>01</small><b>识别</b><span>按宝宝月龄筛出可能有转奶需求的会员</span></li>
            <li><small>02</small><b>分发</b><span>名单直接推送到店长手机</span></li>
            <li><small>03</small><b>执行</b><span>店长安排育儿顾问跟进</span></li>
            <li><small>04</small><b>服务</b><span>按真实需求沟通，而不是硬推产品</span></li>
          </ol>
          <p class="source" style="margin-top:1rem">关键不在标签多，而在于<strong>数据变成了一线能执行的任务</strong>。</p>
        </div>''')}
{block("同一种方法，换一个“事件”", "孩子王经营孩子的成长周期，圣迪乐经营家庭的消耗周期", f'''<div class="compare">
          <div class="card"><p class="eyebrow" style="margin-bottom:.4rem"><span>孩子王</span></p>{TAG["fact"]}<h3 style="margin-top:.7rem">成长事件</h3>
            <ul class="chain"><li>宝宝月龄变化</li><li>出现潜在喂养需求</li><li>育儿顾问服务</li><li>跨品类、持续消费</li></ul></div>
          <div class="bridge"><span>同一套方法</span></div>
          <div class="card card--yolk"><p class="eyebrow" style="margin-bottom:.4rem"><span>圣迪乐</span></p>{TAG["hyp"]}<h3 style="margin-top:.7rem">消耗事件</h3>
            <ul class="chain"><li>家庭鸡蛋预计快用完</li><li>发出个性化补货提醒</li><li>一键续购或弹性周期购</li><li>用真实反馈修正消耗模型</li></ul></div>
        </div>
        <div style="height:1rem"></div>
        <div class="align" role="table" aria-label="孩子王与圣迪乐的四步对照">
          <div class="h corner" role="columnheader"></div>
          <div class="h" role="columnheader"><small>01</small>识别信号</div>
          <div class="h" role="columnheader"><small>02</small>推断需求</div>
          <div class="h" role="columnheader"><small>03</small>交付服务</div>
          <div class="h" role="columnheader"><small>04</small>验证结果</div>
          <div class="r" role="rowheader">孩子王</div>
          <div data-label="01 识别信号">宝宝月龄、历史奶粉购买、会员档案</div>
          <div data-label="02 推断需求">可能出现转奶 / 喂养咨询需求</div>
          <div data-label="03 交付服务">育儿顾问一对一沟通</div>
          <div data-label="04 验证结果">咨询确认率、后续购买、满意度</div>
          <div class="r sdl" role="rowheader">圣迪乐</div>
          <div class="sdl-cell" data-label="01 识别信号">家庭人数、购蛋数量、购买时间</div>
          <div class="sdl-cell" data-label="02 推断需求">家里的鸡蛋预计快吃完</div>
          <div class="sdl-cell" data-label="03 交付服务">补货提醒、一键续购、周期购</div>
          <div class="sdl-cell" data-label="04 验证结果">30 天二购率、增量利润、退订率</div>
        </div>''')}
{block("为什么有效：四种心理机制", "会员经营不是加大优惠，而是降低决策成本、提升关系价值、减少购买摩擦", '''<div class="mtable" role="table" aria-label="心理机制迁移">
          <div class="th" role="columnheader">心理机制</div><div class="th" role="columnheader">消费者心里想</div><div class="th" role="columnheader">孩子王怎么做</div><div class="th sdl" role="columnheader">圣迪乐怎么接</div>
          <div class="mech lead-row">习惯形成<small>Habit</small></div><div class="lead-row">“下次能不能更省心？”</div><div class="lead-row">持续服务、到家履约、便捷入口</div><div class="sdl lead-row"><b>补货提醒 + 一键续购</b>：把“记得去买”变成“确认一下就好”</div>
          <div class="mech">专业信任<small>Trust</small></div><div>“怕选错、怕不新鲜”</div><div>一对一育儿顾问、试用中心</div><div class="sdl">用 Omega-3 营养与溯源信息回答“为什么值得买”，让提醒值得点开</div>
          <div class="mech">情感联结<small>Attachment</small></div><div>“希望家人被照顾”</div><div>生日礼遇、成长节点关怀</div><div class="sdl">“爸妈的家”多家庭补给：买蛋变成照顾父母</div>
          <div class="mech">社会认同<small>Social identity</small></div><div>“想要同类家庭的支持”</div><div>企微社群、亲子互动</div><div class="sdl">家庭共创与真实口碑（后期再做）</div>
        </div>''')}
{block("方法同构，资产不同", "", '''<div class="grid g2">
          <div class="card card--stone"><span class="num">不复制</span><h3>重资产与门店模式</h3><p>大面积门店、专业育儿顾问团队、全品类母婴供给。这些是母婴零售的行业条件，不是蛋品品牌的路径。</p></div>
          <div class="card card--yolk"><span class="num">同一种方法</span><h3>需求事件驱动经营</h3><p>用“事件”找时机，用系统连接执行，用结果修正规则。圣迪乐的事件更简单、更高频：家里的鸡蛋快吃完了。</p></div>
        </div>''')}
{insight("不复制重资产体系，延续同一种经营方法：<em>在对的时刻出现。</em>", "孩子王数据：2025 ESG 报告、2025 年报、CTO 何辉 2022 年公开分享；26% 为指定母婴童产品 GMV 贡献占比，不等同新增 GMV。心理机制为解释性框架，未证明因果。圣迪乐部分为内部经营假设，尚未验证。")}"""


def render_rhythm(p: str) -> str:
    return f"""{head(["02", "产品", "Rhythm 家庭补给"], "Rhythm：家里需要鸡蛋时，<br>刚好有人提醒", "四层服务，从最轻的一句提醒开始，消费者自己决定走多远。<strong>每一步都由消费者确认，不自动扣款。</strong>")}
{block("为什么鸡蛋适合做补货提醒", "", f'''<div class="grid g3">
          <div class="card"><span class="num">01 · 高频刚需</span><h3>家家每天都在消耗</h3><p>鸡蛋是持续消耗、规律采购的品类，“快吃完”这个事件天然存在，而且反复发生。</p></div>
          <div class="card"><span class="num">02 · 节奏可估</span><h3>人数 × 日耗 ≈ 用完时间</h3><p>只要知道家里几口人、买了多少枚，就能估出大概哪几天需要补货，再用消费者反馈不断校正。</p></div>
          <div class="card card--yolk"><span class="num">03 · 复购缺口</span><h3>10 天 vs 30 天</h3><p>假设一个家庭约每 10 天买一次鸡蛋，却约每 30 天才买一次圣迪乐，中间那两次补货就被别的品牌拿走了。{TAG["model"]}</p></div>
        </div>''')}
{block("四层服务：从轻承诺到深关系", "消费者可以停在任何一层", '''<div class="ladder">
          <div class="card"><span class="en">Rhythm Reminder</span><h3>智能补货提醒</h3><p>预计用完前问一句“还够吃吗？”。库存充足、已买或暂停时，本次提醒立即结束。</p><p class="gain"><b>消费者</b> 不用记着买<br><b>品牌</b> 在需要时出现</p></div>
          <div class="card"><span class="en">Rhythm Reorder</span><h3>便捷复购</h3><p>常购商品一键回购，熟悉的规格、熟悉的路径，确认后才下单。</p><p class="gain"><b>消费者</b> 少挑、少找<br><b>品牌</b> 二购摩擦降低</p></div>
          <div class="card"><span class="en">Rhythm Plan</span><h3>弹性周期购</h3><p>批次、节奏、配送都能调；每期确认订单，初期不做自动扣款。</p><p class="gain"><b>消费者</b> 节奏自己定<br><b>品牌</b> 复购可预期</p></div>
          <div class="card card--dark"><span class="en" style="color:#f3c58f">Rhythm Care</span><h3>长期家庭补给</h3><p>按每个家庭分别维护节奏与授权，包括“爸妈的家”。变化时重新确认，暂停或取消立即生效。</p><p class="gain" style="color:#fbf6ee;border-color:#5a4d42"><b style="color:#f3c58f">消费者</b> 照顾家人<br><b style="color:#f3c58f">品牌</b> 家庭份额与情感价值</p></div>
        </div>
        <div class="ladder-axis"><span>轻承诺 · 先建立信任</span><span>深关系 · 家庭长期补给</span></div>''')}
{block("产品原型：会员看到的样子", "点一点：切换家庭、选择反馈", f'''<div class="proto">
          <div class="phone" id="phone">
            <div class="screen">
              <div class="top"><img src="{rel(p)}assets/mark.svg" alt=""><div><b>家庭补给</b><small>SUNDaily · Your Family. Your Rhythm.</small></div></div>
              <div class="homes" role="group" aria-label="选择家庭">
                <button type="button" data-home="mine" aria-pressed="true">我的家</button>
                <button type="button" data-home="parents" aria-pressed="false">爸妈的家</button>
                <button type="button" data-home="other" aria-pressed="false">+ 其他家庭</button>
              </div>
              <div class="pcard hot">
                <small id="ph-label">预计补货窗口</small>
                <strong id="ph-window">第 8–10 天</strong>
                <div class="bar"><i id="ph-bar" style="width:47%"></i></div>
                <p id="ph-meta">3 人食用 · 预计剩余 14 枚 · Omega-3 日常装</p>
              </div>
              <p style="margin:.2rem 0 0;font-size:.85rem;font-weight:700">家里的鸡蛋，还够吃吗？</p>
              <div class="fb" role="group" aria-label="补货反馈">
                <button type="button" data-fb="need">正好需要补货</button>
                <button type="button" data-fb="stock">还有库存，过几天再说</button>
                <button type="button" data-fb="bought">我已经买过了</button>
                <button type="button" data-fb="pause">暂时不需要提醒</button>
              </div>
              <div class="reply" id="ph-reply" aria-live="polite">选择一个反馈，看看系统如何回应。</div>
              <div class="tabbar"><span>首页</span><span>补给</span><span>礼遇</span><span>探索</span></div>
            </div>
          </div>
          <div class="proto-notes">
            <div class="card"><span class="num">设计原则 01</span><h3>先问，不推</h3><p>提醒的第一句话是确认需求，而不是促销。消费者说“还有”，系统就往后挪。</p></div>
            <div class="card"><span class="num">设计原则 02</span><h3>一个会员，多个家</h3><p>同一个会员可能同时照顾自己和父母的家。每个家庭单独估计库存、节奏和授权。</p></div>
            <div class="card"><span class="num">设计原则 03</span><h3>随时可停</h3><p>暂停、取消、撤回授权都是一键操作，立即生效。被尊重的感觉，本身就是信任。</p></div>
            <a class="btn btn--ghost" href="{h_route(p, 'experience-lab')}" style="justify-self:start">打开完整产品体验实验室 ↗</a>
          </div>
        </div>''')}
{insight("补货提醒卖的不是鸡蛋，而是<em>“不用操心”</em>。", "周期数字均为模拟示例，非经营数据；产品为概念原型，上线前需完成用户授权、隐私与频控设计。")}"""


def render_mechanism(p: str) -> str:
    c1 = "".join(f'<i style="left:{4 + (d / 30) * 92:.2f}%"></i>' for d in [0, 8.5])
    c2 = "".join(f'<i style="left:{4 + (d / 30) * 92:.2f}%"></i>' for d in [0, 10, 20, 30])
    c3 = "".join(f'<i style="left:{4 + (d / 30) * 92:.2f}%"></i>' for d in [0, 30])
    return f"""{head(["03", "机制", "补货提醒如何运作"], "在对的时刻出现，<br>在不需要时安静", "补货提醒的难点不是“发出去”，而是判断<strong>什么时候该发、什么时候不该发</strong>。下面是一次提醒从数据到结果的完整闭环，结构与孩子王的需求事件流程一致。")}
{block("一次提醒的 7 步闭环", TAG["hyp"], '''<div class="mech-grid">
          <ol class="steps7">
            <li><b><small>01</small>数据输入</b><span>家庭人数、购买数量、历史消耗频率</span></li>
            <li><b><small>02</small>事件触发</b><span>预计鸡蛋存量接近用完</span></li>
            <li class="key"><b><small>03</small>需求推断</b><span>这个家庭可能需要补充鸡蛋</span></li>
            <li><b><small>04</small>决策生成</b><span>生成个性化补货提醒（先过信任护栏）</span></li>
            <li><b><small>05</small>组织执行</b><span>会员系统自动触达，或私域顾问跟进</span></li>
            <li class="key"><b><small>06</small>价值交付</b><span>一键续购、选择配送时间、开启周期购</span></li>
            <li><b><small>07</small>结果回流</b><span>用真实购买与反馈修正消耗模型</span></li>
          </ol>
          <div class="mech-side card">
            <div><h3>消费者心理机制</h3><p class="big">习惯形成</p><p>在真实需要时减少搜索、决策与购买摩擦，让复购更省心。</p></div>
            <hr style="border:0;border-top:1px solid var(--line);margin:0">
            <div><h3>从孩子王迁移</h3><p>从“儿童成长周期”迁移到“家庭消耗周期”，并延伸到多家庭配送。</p></div>
            <hr style="border:0;border-top:1px solid var(--line);margin:0">
            <div><h3>效果怎么看</h3><p>30 天二购率、增量贡献利润、提醒退订率。</p></div>
          </div>
        </div>''')}
{block("三个周期，别混在一起", TAG["model"], f'''<div class="card">
          <div class="cycles">
            <div class="cycle"><b>家庭消耗周期<small>一批鸡蛋多久吃完</small></b><div class="track c1">{c1}</div><em>约 7–10 天</em></div>
            <div class="cycle"><b>品类购买周期<small>多久买一次鸡蛋（任何品牌）</small></b><div class="track c2">{c2}</div><em>约每 10 天</em></div>
            <div class="cycle"><b>品牌复购周期<small>多久买一次圣迪乐</small></b><div class="track c3">{c3}</div><em>约每 30 天</em></div>
          </div>
          <p class="source" style="margin-top:1.2rem">补货提醒的目标，是让<strong>品牌复购周期向品类购买周期靠拢</strong>：家庭每次需要鸡蛋时，圣迪乐都在场。</p>
        </div>''')}
{block("消费者一句话反馈，系统怎么变", "点击左侧任一反馈", '''<div class="demo" id="fb-demo">
          <div class="demo-q" role="group" aria-label="消费者反馈">
            <button type="button" data-k="need" aria-pressed="true">正好需要补货</button>
            <button type="button" data-k="stock" aria-pressed="false">还有库存，过几天再说</button>
            <button type="button" data-k="bought" aria-pressed="false">我已经买过了</button>
            <button type="button" data-k="pause" aria-pressed="false">暂时不需要提醒</button>
          </div>
          <div class="demo-a" aria-live="polite"><dl>
            <div><dt>系统理解</dt><dd id="fb-read"></dd></div>
            <div><dt>下一步动作</dt><dd id="fb-act"></dd></div>
            <div><dt>模型修正</dt><dd id="fb-learn"></dd></div>
          </dl></div>
        </div>''')}
{block("四条信任护栏：什么时候保持安静", "按顺序检查，任一条不满足就不发", '''<div class="guards">
          <div class="card"><h3>先有授权</h3><p>未授权补货提醒的家庭保持静默；撤回授权立即停止。</p></div>
          <div class="card"><h3>不打扰在途订单</h3><p>有待履约订单或售后处理中，暂不推荐，完成后再评估。</p></div>
          <div class="card"><h3>频次有上限</h3><p>频控期内只延迟、不加推；到期后重新判断是否真的需要。</p></div>
          <div class="card"><h3>说停就停</h3><p>暂停、取消或明确拒绝后，该家庭计划下的推荐全部停止。</p></div>
        </div>''')}
{insight("真正的精准运营不是“精准推销”，而是<em>识别需求、确认需求、交付合适价值</em>。", "流程结构参考孩子王 CTO 2022 年公开案例重构；圣迪乐流程、周期与规则为内部经营假设，尚未验证。")}"""


def render_validation(p: str) -> str:
    return f"""{head(["04", "验证", "第一步怎么走"], "先用一次小实验，<br>证明提醒真的有用", "不先建大系统，也不先谈规模。用首购会员做一次小规模对照，只回答一个问题：<strong>按家庭消耗节奏提醒，是否比固定日期触达带来更多真实二购？</strong>")}
{block("实验设计", TAG["plan"], '''<div class="exp">
          <div class="card card--yolk arm"><span class="lbl" style="color:var(--yolk-deep)">A 组 · 实验组</span><h3>按预计消耗节点提醒</h3><p>根据家庭人数和购买数量估计补货窗口，在窗口内提醒一次，消费者可反馈“还有 / 已买 / 暂停”。</p></div>
          <div class="card arm"><span class="lbl" style="color:var(--muted)">B 组 · 对照组</span><h3>固定日期统一触达</h3><p>首购后固定第 N 天统一提醒，文案与权益与 A 组相同，只有<strong>提醒时机</strong>不同。</p></div>
        </div>
        <div class="exp-meta"><span><b>对象</b> 首次购买并授权提醒的会员</span><span><b>观察期</b> 首购后 30 天</span><span><b>唯一变量</b> 提醒时机</span><span><b>建议</b> 另留少量“不提醒”样本，用于计算净增量</span></div>''')}
{block("只看三个数", "", '''<div class="grid g3">
          <div class="card metric"><span class="role">主指标</span><h3>30 天二购率</h3><p>首购后 30 天内再次购买圣迪乐的会员占比。直接回答“提醒有没有用”。</p></div>
          <div class="card metric"><span class="role">价值指标</span><h3>增量贡献利润</h3><p>二购多了，是否真的多赚了钱。</p><code>（A 组人均贡献利润 − 对照组人均贡献利润）× A 组人数 − 触达与权益成本</code></div>
          <div class="card metric"><span class="role">护栏指标</span><h3>提醒退订率</h3><p>提醒是否让人反感。二购升了但退订也升，说明时机或频次还要调。</p></div>
        </div>''')}
{block("结果怎么判", "", '''<div class="decide" role="table" aria-label="决策规则">
          <div class="th">如果看到</div><div class="th">结论</div><div class="th">下一步</div>
          <div>二购率提升，退订率持平</div><div class="go-yes">扩大</div><div>扩大样本，开放便捷复购与弹性周期购</div>
          <div>二购率提升，但退订率上升</div><div class="go-adj">调整</div><div>降低频次、改文案、收窄提醒窗口后再测</div>
          <div>二购率没有明显差异</div><div class="go-no">回看</div><div>检查消耗估计是否准、提醒时点是否太早或太晚</div>
        </div>''')}
{block("开始前，我需要这些资料", "目前站内没有圣迪乐真实经营数据，以下资料到位后可以测算基线", '''<div class="card"><ul class="needs">
          <li><b>首购会员名单</b>：下单时间、渠道、是否授权接收提醒</li>
          <li><b>订单明细</b>：规格（枚数）、SKU、实付金额</li>
          <li><b>现有复购基线</b>：当前 30 天 / 60 天二购率</li>
          <li><b>家庭人数</b>：可用入会问卷或首单后一题收集</li>
          <li><b>单盒贡献毛利</b>：用于计算增量贡献利润</li>
          <li><b>触达渠道与成本</b>：小程序订阅消息、企微、短信的单次成本</li>
        </ul></div>''')}
{block("之后的三步", TAG["plan"], '''<ol class="road">
          <li class="card"><span class="num">STEP 1</span><h3>小样本对照</h3><p>首购会员 · 30 天 · 只测提醒时机。拿到第一组真实数字。</p></li>
          <li class="card"><span class="num">STEP 2</span><h3>校准与扩展</h3><p>用真实反馈修正消耗模型，逐步开放便捷复购与弹性周期购。</p></li>
          <li class="card card--dark"><span class="num">STEP 3</span><h3>家庭化经营</h3><p>多家庭补给 + 私域顾问承接：像孩子王一样，让系统连接一线执行。</p></li>
        </ol>''')}
{block("可直接上手的测算工具", "保留在战略底座中", f'''<div class="tools">
          <a class="btn btn--ghost" href="{h_route(p, 'lab-rhythm')}">家庭消费预测 ↗</a>
          <a class="btn btn--ghost" href="{h_route(p, 'lab-cohort')}">同期群与实验 ↗</a>
          <a class="btn btn--ghost" href="{h_route(p, 'lab-increment')}">增量商业价值 ↗</a>
        </div>''')}
{insight("会员运营的本质不是会员卡，而是<em>围绕一个家庭不断发生的真实需求，持续创造价值</em>。", "本页全部为拟议方案，尚无执行结果。实际执行须基于用户授权、允许退出并控制触达频率。")}"""


def render_archive(p: str) -> str:
    v1_items = "".join(f'<li><a href="{h_route(p, i)}">{ROUTES[i]["label"]}</a></li>' for i in V1_IDS)
    v2_blocks = []
    for key, title in V2_GROUPS:
        ids = [r["id"] for r in ROUTES.values() if r["group"] == key]
        lis = "".join(f'<li><a href="{h_route(p, i)}">{ROUTES[i]["label"]}</a></li>' for i in ids)
        v2_blocks.append(f'<p style="margin:.8rem 0 .3rem;font-weight:700;color:var(--ink)">{title}</p><ul style="margin:0;padding-left:1.3rem;display:grid;gap:.3rem">{lis}</ul>')
    return f"""{head(["Archive", "战略底座"], "完整战略资料", "新版只讲“家庭补给”这一条主线。原 V1.0 战略体系、V2.0 经营深化的全部章节、实验室与测算工具都保留在这里，原有链接不变。")}
{block("两个版本", "", f'''<div class="grid g2">
          <div class="card"><span class="num">V1.0 · Strategy Foundation</span><h3>会员运营战略体系</h3><p style="margin-bottom:1rem">战略定位、会员价值、六大运营体系、商业模式与组织建设。</p>
            <ol style="margin:0;padding-left:1.3rem;display:grid;gap:.35rem">{v1_items}</ol></div>
          <div class="card"><span class="num">V2.0 · Growth Intelligence</span><h3>转化与周期购深化</h3><p style="margin-bottom:1rem">转化引擎、周期购引擎、智能经营中枢、体验与验证实验室。</p>
            {"".join(v2_blocks)}</div>
        </div>''')}"""


OUTPUTS = [
    (PAGES[0], render_home),
    (PAGES[1], render_kidswant),
    (PAGES[2], render_rhythm),
    (PAGES[3], render_mechanism),
    (PAGES[4], render_validation),
    (ARCHIVE, render_archive),
]

for page, fn in OUTPUTS:
    out_dir = ROOT / page["path"] if page["path"] else ROOT
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(shell(page, fn(page["path"])), encoding="utf-8")

print(f"Generated {len(OUTPUTS)} focus pages.")
