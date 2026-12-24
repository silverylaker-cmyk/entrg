// 귀코목 알지 — 첫 화면 질문 상자
// 서버나 외부 API 없이 브라우저 안에서만 낱말을 대조합니다. 입력한 문장은 저장하지 않습니다.
// 답이 맞으면 아래 지도에서 해당 길(귀·코·목)을 켭니다.
(function () {
  var form = document.getElementById("ask-form");
  if (!form) return;
  var input = document.getElementById("ask-input");
  var send = form.querySelector("button[type=submit]");
  var out = document.getElementById("ask-answer");

  var REGION = { ear: "귀", nose: "코", throat: "목" };

  // 답변 문장 중 귀·머리목 문장은 원장 확인 문장, 나머지는 검토 전 초안입니다.
  var TOPICS = {
    nose: {
      region: "nose",
      label: "코 증상 안내",
      title: "코막힘·콧물·재채기가 반복되나요?",
      answer: "코막힘·콧물·재채기가 반복된다면 코 탐험로의 비염·부비동 글을 먼저 살펴보세요. 증상이 언제, 얼마나 자주 생기는지 메모해 두면 이비인후과 진료 때 도움이 됩니다.",
      links: [{ href: "/nose/", label: "코 탐험로 보기" }],
      extra: [{ when: /축농|축녹|부비동|누런코|누런콧물|콧물이누|코가목뒤|콧물이목|목으로넘어/, href: "/nose/chronic-sinusitis/", label: "만성 부비동염(축농증) 글" }],
      keywords: [["코막힘"], ["코가막"], ["코막"], ["콧물"], ["재채기"], ["비염"], ["알레르기"], ["축농"], ["부비동"],
        ["코가간지"], ["코간지"], ["후비루"], ["냄새"], ["코피"], ["콧믈"], ["비엽"], ["축녹"], ["꽃가루"], ["코에"], ["코안"], ["향기를못"], ["향이안"], ["목으로넘어"], ["코", 0.5]]
    },
    ear: {
      region: "ear",
      label: "귀 증상 안내",
      title: "잘 안 들리거나 귀에서 소리가 나나요?",
      answer: "듣기 어렵거나 귀울림이 있다면 귀 탐험로의 난청·이명 글을 살펴보세요. 갑자기 한쪽 귀가 잘 안 들리면 기다리지 말고 가능한 빨리 진료를 받으세요.",
      links: [{ href: "/ear/", label: "귀 탐험로 보기" }],
      extra: [
        { when: /이명|이멍|귀울림|귀울음|삐소리|삐-|윙소리|쉬소리|소리가나|매미|(귀|귓속|귓가)(에서|안에서|속에서)(소리|.{0,4}(삐|윙|쉬|매미)|소리가(들|계속))/, href: "/ear/tinnitus-high-frequency-trt/", label: "고음 쪽 이명 글" },
        { when: /귀앞|귓바퀴앞|귀옆|구멍|누공/, href: "/ear/preauricular-fistula/", label: "전이개 누공 글" }
      ],
      keywords: [["이명"], ["난청"], ["귀울림"], ["먹먹"], ["안들"], ["잘안들"], ["삐소리"], ["삐-"], ["윙소리"], ["소리가나"],
        ["매미"], ["보청기"], ["청력"], ["귀앞"], ["누공"], ["어지러"], ["어지럼"], ["어지럽"], ["빙빙"], ["빙글"], ["핑돌"], ["어질"], ["중이염"],
        ["이멍"], ["귀울음"], ["소리가작게"], ["잘안들"], ["귓"], ["귀", 0.5]]
    },
    throat: {
      region: "throat",
      label: "목 증상 안내",
      title: "목의 혹, 쉰 목소리, 낫지 않는 입안 상처가 있나요?",
      answer: "목이나 턱 아래의 혹, 오래가는 쉰 목소리, 잘 낫지 않는 입안 상처가 있다면 목 탐험로를 살펴보세요. 몇 주 넘게 계속되면 이비인후과 진료를 받아 보세요.",
      links: [{ href: "/throat/", label: "목 탐험로 보기" }],
      extra: [],
      keywords: [["혹"], ["멍울"], ["덩어리"], ["쉰목소리"], ["목소리"], ["목이쉬"], ["목쉼"], ["입안"], ["혀가"], ["혀에"], ["혀를"], ["혀끝"], ["혓바늘"], ["구내염"],
        ["삼키"], ["삼킬"], ["삼켜"], ["삼켰"], ["안넘어"], ["넘기기"], ["칼칼"], ["목젖"], ["가래"], ["이물감"], ["편도"], ["침샘"], ["암"], ["종양"], ["목", 0.5]]
    },
    sleep: {
      region: "throat",
      label: "잠잘 때 숨길 안내",
      title: "코골이나 자다가 숨이 멈춘다는 말을 들었나요?",
      answer: "코골이와 수면무호흡은 목 탐험로의 '잠잘 때의 숨길'에 모여 있어요.",
      links: [{ href: "/throat/", label: "목 탐험로 보기" }],
      extra: [],
      keywords: [["코골"], ["코를", 0.5], ["골아"], ["수면무호흡"], ["무호흡"], ["숨이멈"], ["숨을멈"], ["잘때숨"], ["자다가숨"], ["자면서숨"]]
    },
    visit: {
      label: "시간·위치 문의",
      title: "이 사이트는 병원이 아니에요",
      answer: "이 사이트는 귀·코·목 건강 정보를 모아 둔 곳이어서 진료 시간, 위치, 예약은 안내하지 않습니다. 증상이 계속되면 가까운 이비인후과에 문의해 보세요.",
      links: [{ href: "/about/", label: "이 사이트 소개" }],
      extra: [],
      keywords: [["진료시간"], ["몇시"], ["시간"], ["휴진"], ["주말"], ["토요일"], ["일요일"], ["공휴일"], ["점심"], ["위치"],
        ["주소"], ["주차"], ["오시는길"], ["예약"], ["접수"], ["대기"], ["진료하"], ["진료해"], ["문열"], ["문을열"], ["영업"], ["요일"], ["어디", 0.5]]
    }
  };

  // 응급: 숨, 멈추지 않는 출혈, 의식, 뇌졸중 의심 표현. 낱말이 떨어져 있어도 잡히도록 정규식으로 둡니다.
  var BREATH = /숨이안|숨을못|숨을?.{0,4}못쉬|숨을쉴수가없|숨을쉴수없|숨쉬기(가|도)?(너무|많이|정말|진짜|갑자기|좀|조금|점점|매우|아주|자꾸|계속|더)*(힘|어려|어렵|곤란)|호흡곤란|호흡이곤란|숨(이)?.{0,2}막|숨이(가빠|차)(서|고)?.{0,4}(못|힘들|쓰러|어지)/;
  var EMERGENCY = [
    /피가?(안멈|안멎|멈추지|멎지|멈추질|멎질)|피를토|피토/,
    /피(가|를)?섞인.{0,6}(토|뱉|나와|나오|나요|기침)|(가래|기침|침)(에|에서|할때|하면|하다가|하는데)?.{0,4}(피가|피를|피)(섞|나|토|뱉|묻)|피가래|각혈|객혈|토혈|피를?쏟/,
    /(피|코피|출혈).{0,12}(안멈|안멎|멈추지않|멎지않|멈추질않|멎질않)/,
    /의식|쓰러|기절|실신|정신을잃/,
    /말이어눌|발음이어눌|말이꼬|팔다리에힘|팔에힘|다리에힘|한쪽팔|한쪽다리/,
    /갑자기.{0,12}(말이(잘)?안나|발음이|팔이저|다리가저|팔다리|힘이빠)|(말이(잘)?안나|발음이|팔이저|다리가저|힘이빠).{0,12}갑자기/
  ];
  // 빠른 진료: 갑작스러운 한쪽 난청, 얼굴 마비.
  var SUDDEN = /갑자기|갑작|자고일어나|일어나보니|일어났더니|아침에일어나|자고나니|하루아침/;
  var HEARING = /안들|들리지않|들리지가|청력이떨어|청력이갑|먹먹|난청/;
  var FACE = /안면마비|얼굴(이|한쪽이|한쪽)?.{0,4}(마비|안움직|움직이지|처졌|처지|처져)|얼굴한쪽|입꼬리|입이돌아|입이삐뚤|입이비뚤|눈이안감|눈을못감|눈이감기지/;
  // 잠잘 때 남이 본 숨 멈춤은 응급이 아니라 수면무호흡 안내로 보냅니다.
  var SLEEP_SEEN = /(코골|코를골|무호흡|자다가|잘때|자면서|수면중).*(대요|래요|다고|던데|한대|하대)|(대요|래요|다고|던데).*(자다가|잘때|자면서)/;
  // 다른 뜻으로 쓰인 글자(목요일의 목, 코로나의 코 등)는 먼저 지웁니다.
  var NOISE = /혹시|목요일|코로나|귀찮|귀가하|목표|목적|목록|손목|발목|목걸이|목도리|코딩|코스|코트|코너|코인|코치|코끼리|귀여|귀신|귀국|귀중|귀하/g;

  function match(q) {
    // "혹시"의 "혹"이 혹(덩어리)으로 잡히지 않게 먼저 지웁니다.
    var t = q.replace(/[\s.,!?~·…'"]+/g, "").replace(NOISE, "");
    if (!t) return { kind: "none", text: t };
    var sleepSeen = SLEEP_SEEN.test(t);
    if ((!sleepSeen && BREATH.test(t)) || EMERGENCY.some(function (re) { return re.test(t); })) return { kind: "emergency", text: t };
    if ((SUDDEN.test(t) && HEARING.test(t)) || FACE.test(t)) return { kind: "urgent", text: t };
    var best = null;
    Object.keys(TOPICS).forEach(function (k) {
      var s = TOPICS[k].keywords.reduce(function (sum, kw) { return sum + (t.indexOf(kw[0]) > -1 ? (kw[1] || 1) : 0); }, 0);
      if (s > 0 && (!best || s > best.score)) best = { topic: k, score: s };
    });
    if (!best) return { kind: "none", text: t };
    return { kind: "topic", topic: best.topic, text: t };
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function link(href, label, primary) {
    var a = el("a", "chip-link" + (primary ? " primary" : ""), label);
    a.href = href;
    return a;
  }
  function mapButton(r) {
    var b = el("button", "chip-link", "지도에서 " + REGION[r] + " 보기");
    b.type = "button";
    b.addEventListener("click", function () {
      focusRegion(r);
      var m = document.getElementById("map");
      if (m) m.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "center" });
    });
    return b;
  }

  // 아래 지도(그림·3D)에서 해당 길을 켭니다. 지도를 직접 만지면 그쪽이 우선합니다.
  function focusRegion(r) {
    var map = document.getElementById("map");
    if (!map) return;
    map.classList.toggle("is-guided", !!r);
    if (r) map.setAttribute("data-focus", r); else map.removeAttribute("data-focus");
    document.querySelectorAll(".routes-pick a[data-route]").forEach(function (a) {
      var on = a.getAttribute("data-route") === r;
      a.classList.toggle("is-on", on);
      if (on) {
        try { a.dispatchEvent(new PointerEvent("pointerenter", { pointerType: "mouse" })); } catch (e) {}
      }
    });
  }

  function render(q, res) {
    out.textContent = "";
    var thread = el("div", "chat-thread");
    thread.appendChild(el("p", "chat-user", q));
    var card = el("div", "answer-card");
    var links = el("div", "answer-links");
    if (res.kind === "emergency") {
      card.classList.add("is-urgent");
      card.appendChild(el("p", "a-label", "응급"));
      card.appendChild(el("h2", null, "지금 바로 119에 연락하세요."));
      card.appendChild(el("p", "a-text", "숨쉬기 어렵거나 피가 멈추지 않거나 의식이 흐려지면 기다리지 말고 119에 연락하세요."));
      links.appendChild(link("tel:119", "119 전화", true));
      focusRegion(null);
    } else if (res.kind === "urgent") {
      card.classList.add("is-urgent");
      card.appendChild(el("p", "a-label", "빠른 진료"));
      card.appendChild(el("h2", null, "가능한 빨리 진료를 받으세요."));
      card.appendChild(el("p", "a-text", "갑자기 한쪽 귀가 잘 안 들리거나 얼굴 한쪽이 움직이지 않으면 기다리지 말고 가능한 빨리 진료를 받으세요. 말이 어눌하거나 팔다리에 힘이 빠지면 119에 연락하세요."));
      var r0 = /얼굴|입이돌아/.test(res.text) ? null : "ear";
      if (r0) { links.appendChild(link("/ear/", "귀 탐험로 보기", false)); focusRegion(r0); } else focusRegion(null);
    } else if (res.kind === "topic") {
      var d = TOPICS[res.topic];
      if (d.region) card.setAttribute("data-r", d.region);
      card.appendChild(el("p", "a-label", d.label));
      card.appendChild(el("h2", null, d.title));
      card.appendChild(el("p", "a-text", d.answer));
      var extra = d.extra.filter(function (x) { return x.when.test(res.text); });
      extra.forEach(function (x, i) { links.appendChild(link(x.href, x.label, i === 0)); });
      d.links.forEach(function (x) { links.appendChild(link(x.href, x.label, extra.length === 0)); });
      if (d.region) { links.appendChild(mapButton(d.region)); focusRegion(d.region); } else focusRegion(null);
    } else {
      card.appendChild(el("p", "a-label", "안내"));
      card.appendChild(el("h2", null, "맞는 안내를 찾지 못했어요."));
      card.appendChild(el("p", "a-text", "증상을 조금 다르게 적어 보거나, 아래 귀·코·목 탐험로에서 직접 찾아보세요."));
      ["ear", "nose", "throat"].forEach(function (r) { links.appendChild(link("/" + r + "/", REGION[r] + " 탐험로", false)); });
      focusRegion(null);
    }
    if (links.childNodes.length) card.appendChild(links);
    thread.appendChild(card);
    out.appendChild(thread);
  }

  function ask(q) {
    q = q.trim();
    if (!q) return;
    render(q, match(q));
  }

  function sync() { send.disabled = !input.value.trim(); }
  input.addEventListener("input", sync);
  sync();
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    ask(input.value);
    input.value = "";
    sync();
  });
  document.querySelectorAll("[data-ask]").forEach(function (b) {
    b.addEventListener("click", function () { ask(b.getAttribute("data-ask")); });
  });
})();

// 대문 휴대폰 화면: 귀·코·목 목록에서 글이 있는 질환을 먼저 보여 주고, 준비 중인 질환은 단추로 펼칩니다.
(function () {
  var mq = (typeof window !== "undefined" && window.matchMedia) ? window.matchMedia("(max-width: 880px)") : null;
  if (!mq) return;
  var cols = Array.prototype.slice.call(document.querySelectorAll(".route-col"));
  cols.forEach(function (col) {
    var btn = col.querySelector(".more-soon");
    if (!btn) return;
    var label = btn.textContent;
    btn.addEventListener("click", function () {
      var open = col.classList.toggle("folded") === false;
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.textContent = open ? "글이 있는 질환만 보기" : label;
    });
  });
  function apply() {
    cols.forEach(function (col) {
      var btn = col.querySelector(".more-soon");
      if (!btn) return;
      if (mq.matches) { col.classList.add("folded"); btn.hidden = false; btn.setAttribute("aria-expanded", "false"); }
      else { col.classList.remove("folded"); btn.hidden = true; }
    });
  }
  apply();
  if (mq.addEventListener) mq.addEventListener("change", apply);
})();
