/* 머리글: 귀·코·목 아래로 세부 항목 펼치기
   - 마우스: 올리면 열리고, 이름을 누르면 그 페이지로 갑니다.
   - 손가락(휴대폰·태블릿): 이름을 누르면 열리고, 펼친 칸의 첫 줄로 그 페이지에 갑니다.
   - 키보드: 이름 옆 단추나 아래 화살표로 열고, Esc로 닫습니다.
   - 이 파일이 안 읽히면 이름은 그냥 링크입니다. */
(function () {
  "use strict";
  var items = Array.prototype.slice.call(document.querySelectorAll(".site-nav .nav-item"));
  if (!items.length) return;
  var header = document.querySelector(".site-header");
  var noHover = window.matchMedia("(hover: none)");
  var timer = 0, openItem = null, lastPointer = "";

  function parts(it) { return { link: it.querySelector(".nav-top a"), btn: it.querySelector(".nav-top button"), sub: it.querySelector(".nav-sub") }; }
  function set(it, on) {
    var p = parts(it);
    p.sub.hidden = !on;
    it.classList.toggle("on", on);
    p.btn.setAttribute("aria-expanded", on ? "true" : "false");
    if (noHover.matches) p.link.setAttribute("aria-expanded", on ? "true" : "false");
    else p.link.removeAttribute("aria-expanded");
  }
  function open(it) {
    clearTimeout(timer);
    if (openItem === it) return;
    if (openItem) set(openItem, false);
    openItem = it;
    // 머리글 아래로 화면에 남은 높이만큼만 펼치고, 넘치면 칸 안에서 넘겨 봅니다.
    header.style.setProperty("--nav-room", Math.max(200, window.innerHeight - header.getBoundingClientRect().bottom) + "px");
    set(it, true);
    header.classList.add("nav-open");
  }
  function close() {
    clearTimeout(timer);
    if (!openItem) return;
    set(openItem, false);
    openItem = null;
    header.classList.remove("nav-open");
  }

  items.forEach(function (it) {
    var p = parts(it);
    p.btn.hidden = false;
    it.addEventListener("pointerenter", function (e) {
      if (e.pointerType !== "mouse") return;
      clearTimeout(timer);
      if (openItem) open(it); else timer = setTimeout(function () { open(it); }, 90);
    });
    it.addEventListener("pointerleave", function (e) {
      if (e.pointerType !== "mouse") return;
      clearTimeout(timer);
      timer = setTimeout(close, 220);
    });
    p.link.addEventListener("pointerdown", function (e) { lastPointer = e.pointerType; });
    p.link.addEventListener("click", function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      var touch = lastPointer ? lastPointer !== "mouse" : noHover.matches && e.detail !== 0;
      lastPointer = "";
      if (!touch && !noHover.matches) return;
      e.preventDefault();
      if (openItem === it) close(); else open(it);
    });
    p.btn.addEventListener("click", function () { if (openItem === it) close(); else open(it); });
    p.link.parentNode.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowDown") return;
      e.preventDefault();
      open(it);
      var first = p.sub.querySelector("a");
      if (first) first.focus();
    });
    it.addEventListener("focusout", function (e) {
      if (openItem === it && e.relatedTarget && !it.contains(e.relatedTarget)) close();
    });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || !openItem) return;
    var p = parts(openItem), inside = openItem.contains(document.activeElement);
    close();
    if (inside) (p.btn.offsetParent ? p.btn : p.link).focus();
  });
  document.addEventListener("pointerdown", function (e) {
    if (openItem && !openItem.contains(e.target)) close();
  });
  window.addEventListener("resize", close);
})();
