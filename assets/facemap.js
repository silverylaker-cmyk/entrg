// 귀코목 알지 — 얼굴 지도(밝은 그림 지도) 조작
// 3D가 켜지지 않는 동안 그림 지도에서도 부위를 고르고, 고른 부위의 글을 카드로 보여 줍니다.
// 카드 문구는 3D 지도(hero3d-scene.js)에 이미 있는 문구를 그대로 씁니다.
(function () {
  var FM = document.documentElement.getAttribute("data-fm");
  var map = document.getElementById("map");
  if (!FM || !map) return;
  var stage = map.closest(".stage-band");

  // A: 3D 버튼을 누르거나 전에 켜 두었으면 무대를 어둡게 바꾼 뒤 3D를 띄웁니다
  if (FM === "a") {
    var btn = document.getElementById("map-3d-on");
    var on = false;
    try { on = localStorage.getItem("entrg-3d") === "on"; } catch (e) {}
    if (on) stage.classList.add("fm-dark");
    else if (btn) {
      btn.hidden = false;
      btn.textContent = "움직이는 3D로 보기";
      btn.addEventListener("click", function () { stage.classList.add("fm-dark"); });
    }
  }

  var CONF = {
    ear: { name: "귀", route: "소리와 균형의 길", picks: ["이석증", "돌발성 난청", "이명"], fact: "사람이 들을 수 있는 소리 · 20–20,000 Hz" },
    nose: { name: "코", route: "숨과 냄새의 길", picks: ["만성 부비동염(축농증)", "알레르기 비염", "비중격만곡증"], fact: "하루에 코로 드나드는 공기 · 약 10,000 L" },
    throat: { name: "목", route: "목소리와 잠의 길", picks: ["폐쇄성 수면무호흡", "인후두 역류", "급성 편도염"], fact: "말할 때 성대의 진동 · 초당 100–250회" }
  };
  var published = {};
  document.querySelectorAll(".line .stop.open a").forEach(function (a) { published[a.textContent.trim()] = a.getAttribute("href"); });

  var hint = document.getElementById("map-hint");
  if (hint) hint.hidden = false;

  var card = document.createElement("div");
  card.className = "fm-card";
  card.setAttribute("aria-live", "polite");
  map.parentNode.insertBefore(card, map.nextSibling);
  // PC에서는 지도 위에 겹쳐 보이도록 지도 안으로
  function place() {
    var mobile = matchMedia("(max-width: 880px)").matches;
    var want = mobile ? map.parentNode : map;
    if (card.parentNode !== want) {
      if (mobile) map.parentNode.insertBefore(card, map.nextSibling); else map.appendChild(card);
    }
  }
  place();
  matchMedia("(max-width: 880px)").addEventListener("change", place);

  function esc(t) { return t.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function fill(r) {
    if (!r || !CONF[r]) { card.classList.remove("on"); return; }
    if (stage.classList.contains("fm-dark")) { card.classList.remove("on"); return; }
    var c = CONF[r];
    card.setAttribute("data-r", r);
    card.innerHTML =
      '<p class="mc-route">' + c.route + "</p>" +
      '<p class="mc-title">' + c.name + "</p>" +
      "<ul>" + c.picks.map(function (n) {
        var h = published[n];
        return h ? '<li class="pub"><a href="' + esc(h) + '">' + esc(n) + "</a> <em>읽기</em></li>" : "<li>" + esc(n) + "</li>";
      }).join("") + "</ul>" +
      '<p class="mc-fact">' + c.fact + "</p>" +
      '<a class="mc-cta" href="/' + r + '/">' + c.name + " 탐험로 전체 보기 →</a>";
    card.classList.add("on");
  }

  // 지도 고르기는 data-focus 하나로: 버튼(hero.js), 질문창(guide.js), 얼굴 구역(아래) 모두 같은 값을 씁니다
  var sticky = null; // 누르거나 질문창으로 고른 부위는 마우스가 떠나도 남깁니다
  var guided = false;
  new MutationObserver(function () {
    var g = map.classList.contains("is-guided");
    var r = map.getAttribute("data-focus");
    if (g !== guided) { sticky = g ? r : null; guided = g; } // 질문창이 켜면 고정, 끄면(응급 등) 해제
    else if (g && r) sticky = r;
    if (!r && sticky) { map.setAttribute("data-focus", sticky); return; }
    fill(r);
  }).observe(map, { attributes: true, attributeFilter: ["data-focus", "class"] });

  map.querySelectorAll(".fm-hit").forEach(function (a) {
    var r = a.getAttribute("data-r");
    a.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") map.setAttribute("data-focus", r); });
    a.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse" && sticky !== r) { if (sticky) map.setAttribute("data-focus", sticky); else map.removeAttribute("data-focus"); } });
    a.addEventListener("focus", function () { map.setAttribute("data-focus", r); });
    a.addEventListener("click", function (e) {
      // 손가락으로 누르면 첫 번째는 고르기, 같은 부위를 한 번 더 누르면 들어가기
      if (e.pointerType === "touch" || (e.pointerType === undefined && matchMedia("(pointer: coarse)").matches)) {
        if (sticky !== r) { e.preventDefault(); sticky = r; map.setAttribute("data-focus", r); }
      }
    });
  });
})();
