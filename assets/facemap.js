// 귀코목 알지 — 얼굴 지도에서 귀, 코, 목 고르기
// 얼굴의 부위(그림이든 3D든)나 옆 목록을 누르면 그 부위가 펼쳐지고, "질환 보기"와 "안쪽으로 들어가기"가 나옵니다.
// 지금 고른 부위는 #map의 data-focus 하나로 알립니다. 자바스크립트가 없으면 목록이 모두 펼쳐진 채 링크로 쓰입니다.
(function () {
  var map = document.getElementById("map"), ways = document.getElementById("ways");
  if (!map || !ways) return;
  var rows = {}, open = null, hover = null, byGuide = false;

  [].forEach.call(ways.querySelectorAll(".way"), function (row) {
    var r = row.getAttribute("data-r"), a = row.querySelector(".way-h"), b = document.createElement("button");
    b.type = "button";
    b.className = "way-h";
    b.setAttribute("aria-expanded", "false");
    b.setAttribute("aria-controls", "way-" + r);
    while (a.firstChild) b.appendChild(a.firstChild);
    a.replaceWith(b);
    rows[r] = { row: row, btn: b };
    b.addEventListener("click", function () { pick(open === r ? null : r); });
    row.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") look(r); });
    row.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") look(null); });
  });
  ways.classList.add("is-js");

  function paint() {
    var r = hover || open;
    if (r) map.setAttribute("data-focus", r); else map.removeAttribute("data-focus");
  }
  function look(r) { hover = r; paint(); }
  function pick(r) {
    open = r; byGuide = false;
    Object.keys(rows).forEach(function (k) {
      rows[k].row.classList.toggle("on", k === r);
      rows[k].btn.setAttribute("aria-expanded", String(k === r));
    });
    if (!r) hover = null;
    paint();
  }
  // 얼굴에서 골랐을 때: 펼친 목록이 화면 밖이면 보이는 데까지만 움직이고, 키보드로 골랐으면 첫 단추로 옮겨 갑니다
  function pickOnFace(r, byKey) {
    pick(r);
    var row = rows[r].row, box = row.getBoundingClientRect();
    if (box.bottom > innerHeight || box.top < 64) {
      row.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "nearest" });
    }
    if (byKey) row.querySelector(".way-go").focus({ preventScroll: true });
  }
  map.querySelectorAll(".fm-hit").forEach(function (a) {
    var r = a.getAttribute("data-r");
    a.setAttribute("role", "button");
    a.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") look(r); });
    a.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") look(null); });
    a.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      pickOnFace(r, e.detail === 0);
    });
    a.addEventListener("keydown", function (e) { if (e.key === " ") { e.preventDefault(); pickOnFace(r, true); } });
  });
  // 3D 지도와 질문창에서 온 신호
  map.addEventListener("map-look", function (e) { look(e.detail); });
  map.addEventListener("map-pick", function (e) { pickOnFace(e.detail.r, e.detail.byKey); });
  map.addEventListener("guide-pick", function (e) {
    if (e.detail) { pick(e.detail); byGuide = true; } else if (byGuide) pick(null);
  });

  var hint = document.getElementById("map-hint");
  if (hint) hint.hidden = false;
})();
