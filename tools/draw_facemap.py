#!/usr/bin/env python3
"""대문 얼굴 지도 그림을 그려 index.html의 <!-- facemap --> 자리에 넣습니다.

    python3 tools/draw_facemap.py && python3 tools/build.py

옆얼굴 하나에 귀(연파랑), 코(연초록), 목(연주황)을 색 종이처럼 얹은 그림입니다.
data-z 는 3D로 볼 때 그 조각이 떠 있는 높이이고, assets/hero3d-scene.js가 이 그림을 그대로 읽습니다.
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent

C = dict(skin="#fffcf7", hair="#f5ebdd", line="#d2c1aa",
         ear=("#e4eefd", "#c9dcfa", "#a9c5f3", "#7fa3e3", "#24418f"),
         nose=("#e0f4ea", "#c3e8d5", "#a2d8bf", "#6bb898", "#0c5a45"),
         throat=("#fdeedd", "#ffd7ad", "#fac18a", "#e39a55", "#834504"))

HEAD="M462 640 C456 602 454 566 464 534 C474 506 496 484 512 456 C536 414 546 352 538 292 C528 206 482 138 404 112 C362 98 312 96 272 106 C222 118 186 152 174 200 C168 222 168 242 171 256 C174 270 170 282 162 295 C150 313 137 329 127 344 C121 354 124 363 135 366 C142 368 149 368 152 372 C153 380 147 386 148 393 C150 399 158 401 163 404 C158 407 152 411 153 418 C154 426 162 428 165 434 C160 446 157 460 163 472 C170 486 186 493 206 497 C236 503 260 508 271 522 C284 540 284 590 284 640"
HAIR="M175 196 C188 146 222 116 274 104 C314 95 364 97 406 111 C484 137 530 206 540 292 C547 352 537 414 513 456 C503 474 491 490 481 506 C466 500 458 484 458 462 C458 434 474 414 482 384 C490 350 500 310 494 268 C490 240 470 228 448 232 C432 235 424 246 420 262 C418 272 410 276 404 268 C396 238 380 206 350 188 C312 166 250 158 216 174 C200 182 186 190 175 196 Z"
NOSE="M137 358 C141 350 149 346 154 337 C162 318 172 300 186 284 C196 272 212 266 232 265 C256 264 280 266 298 274 C318 283 331 298 333 320 C334 340 334 358 333 376 C326 378 318 377 312 373 C304 364 288 360 268 360 C236 359 204 359 176 361 C166 362 158 367 150 366 C143 365 137 363 137 358 Z"
THR="M158 404 C160 396 172 390 192 385 C222 378 258 376 284 382 C298 386 306 380 313 374 C320 378 327 379 333 377 C335 408 336 444 334 472 C332 496 326 514 322 532 C319 560 320 600 320 640 L294 640 C294 604 294 570 291 548 C289 530 282 516 284 500 C287 490 296 482 299 468 C302 446 300 424 288 410 C272 396 236 394 204 398 C186 401 172 407 164 408 C160 408 158 407 158 404 Z"
TONGUE="M168 412 C184 402 212 398 240 399 C268 400 288 408 295 426 C301 446 298 466 288 480 C270 486 240 478 216 464 C194 451 172 436 168 412 Z"
EPI="M286 486 C290 474 300 462 310 458 C315 457 317 461 314 466 C308 478 300 488 294 496 C288 498 284 494 286 486 Z"
EAR="M434 296 C424 270 432 241 460 237 C488 233 506 256 503 289 C501 316 488 332 480 350 C473 367 466 387 448 387 C433 387 428 373 430 357 C431 347 427 340 428 331 C429 324 424 320 426 313 C428 306 436 304 434 296 Z"
EAR_IN="M446 292 C439 270 446 250 462 248 C482 246 494 263 492 288 C490 310 477 326 470 342 M458 264 C471 263 479 274 477 291 C475 307 466 318 459 331 C455 340 447 344 440 341"
CONCHA="M438 312 C441 302 450 294 458 298 C467 303 463 318 456 327 C449 335 440 336 437 329 Z"
CANAL="M446 304 C430 304 414 305 402 304 L402 330 C414 328 430 328 446 332 Z"
MID="M402 300 C394 298 386 300 384 308 C382 318 384 328 390 334 C396 337 402 336 402 332 Z"
COCH="M368 316 a10.5 10.5 0 1 1 10 10.6 a7 7 0 1 1 -7 -7 a3.6 3.6 0 1 1 3.6 3.6"
TUBE="M390 332 C380 344 362 350 333 346"
CANALS = "M376 300 C364 286 368 270 382 270 C394 271 396 288 386 298 M382 298 C382 284 396 276 404 284 C410 292 400 302 388 302"
DRUM = "M402 301 L402 333"
CORD = "M294 538 L320 534 M294 546 L320 546"
FEAT = "M178 268 C185 275 197 276 205 270 M177 247 C187 240 200 240 211 245"
CONCHAE = "M206 288 C232 280 262 282 288 294 C280 302 258 302 240 300 C226 300 212 298 206 288 Z M190 312 C220 302 262 304 298 316 C290 327 262 326 238 325 C216 325 196 324 190 312 Z M178 340 C214 330 262 332 304 342 C296 354 262 352 232 351 C206 351 184 352 178 340 Z"
ROUTE = dict(
    ear="M466 312 C446 317 424 317 402 316 C394 316 388 317 380 319",
    nose="M141 360 C172 330 214 306 252 306 C300 308 320 330 321 372 C324 420 318 470 309 512 C305 550 307 600 307 640",
    throat="M307 540 C308 512 320 486 318 452 C316 420 304 396 280 391 C248 386 196 394 161 403")

def p(d, fill="none", stroke=None, w=0, z=None, extra=""):
    a = f'<path d="{d}" fill="{fill}"'
    if stroke: a += f' stroke="{stroke}" stroke-width="{w}"'
    if z is not None: a += f' data-z="{z}"'
    return a + (" " + extra if extra else "") + "/>"

def oval(cx, cy, rx, ry, rot, fill, z, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"' + (f' transform="rotate({rot} {cx} {cy})"' if rot else "") + f' fill="{fill}" data-z="{z}"' + (" " + extra if extra else "") + "/>"

def stop(r, x, y, name, tx, ty, anchor="start", key=False, lead=None):
    ln = f'<path class="m-lead" d="M{x} {y}L{lead[0]} {lead[1]}" stroke="{C[r][3]}"/>' if lead else ""
    return (f'<g class="m-stop{" key" if key else ""}">{ln}<circle cx="{x}" cy="{y}" r="4.5" stroke="{C[r][3]}"/>'
            f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" fill="{C[r][4]}">{name}</text></g>')

def region(r, *art):
    t = "\n            "
    return f'<g class="m-layer" data-r="{r}">{t}' + t.join(art) + t + f'<path class="m-route" id="route-{r}" pathLength="1" d="{ROUTE[r]}" stroke="{C[r][3]}"/>'

def hit(r, name, zone, x, y, x2, y2):
    return (f'<a class="fm-hit" data-r="{r}" href="/{r}/" aria-label="{name} 고르기"><polygon class="fm-zone" points="{zone}"/>'
            f'<path class="m-pinline" d="M{x} {y}L{x2} {y2}" stroke="{C[r][3]}"/>'
            f'<g class="m-pin" data-r="{r}"><circle cx="{x}" cy="{y}" r="32" fill="{C[r][1]}"/><text x="{x}" y="{y}" fill="{C[r][4]}">{name}</text></g></a>')

E, N, T = C["ear"], C["nose"], C["throat"]
SVG = "\n          ".join([
    '<svg viewBox="56 60 560 580" role="group" aria-labelledby="map-title map-desc">',
    '<title id="map-title">귀, 코, 목 탐험 지도</title>',
    '<desc id="map-desc">DESC</desc>',
    '<g class="fm-base" aria-hidden="true">',
    p(HEAD + " Z", C["skin"], z=0), p(HAIR, C["hair"], z=10),
    p(HEAD, "none", C["line"], 2.4, 12), p(FEAT, "none", C["line"], 2.6, 12), "</g>",
    region("throat", p(THR, T[1], z=16), p(TONGUE, T[0], T[2], 1.6, 20), p(EPI, T[2], z=24),
           oval(305, 428, 9, 16, 0, T[2], 24), p(CORD, "none", T[3], 4, 26, 'class="m-cord"')),
    '<g class="m-waves-throat" aria-hidden="true"></g>',
    stop("throat", 305, 428, "편도", 342, 434, key=True, lead=(338, 428)),
    stop("throat", 307, 540, "성대", 342, 546, key=True, lead=(338, 540)), "</g>",
    region("nose", p(NOSE, N[1], z=26), p(CONCHAE, N[0], z=32),
           oval(194, 208, 11, 20, 12, N[2], 30),
           oval(238, 318, 36, 25, 0, N[2], 42, f'fill-opacity=".35" stroke="{N[3]}" stroke-width="2" stroke-dasharray="4 5"'),
           p(TUBE, "none", N[2], 9, 34, 'class="m-tube"')),
    '<g class="m-breath" aria-hidden="true"></g>',
    stop("nose", 194, 208, "부비동(이마)", 216, 214),
    stop("nose", 238, 296, "부비동(광대 뒤)", 196, 250, lead=(238, 256)),
    stop("nose", 164, 348, "비강", 178, 354, key=True),
    stop("nose", 322, 366, "비인두", 344, 401, lead=(340, 392)), "</g>",
    region("ear", p(EAR, E[1], z=50), p(CANAL, E[2], z=44), p(CONCHA, E[2], z=52), p(MID, E[2], z=40),
           p(EAR_IN, "none", E[3], 2.4, 54), p(DRUM, "none", E[4], 3, 46),
           p(COCH, "none", E[3], 4, 40, 'class="m-cochlea"'), p(CANALS, "none", E[3], 4, 40)),
    '<g class="m-waves-ear" aria-hidden="true"></g>',
    stop("ear", 420, 317, "외이도", 424, 416, lead=(442, 398)),
    stop("ear", 402, 317, "고막과 중이", 380, 372, "middle", True, (392, 354)),
    stop("ear", 372, 318, "달팽이관", 372, 250, "end", lead=(356, 256)),
    stop("ear", 384, 284, "반고리관", 386, 232, lead=(402, 238)), "</g>",
    *[f'<circle class="m-traveler" data-r="{r}" r="6" cx="-20" cy="-20" fill="{C[r][3]}" data-for="route-{r}"/>' for r in ("nose", "ear", "throat")],
    hit("ear", "귀", "346,232 430,228 508,240 512,300 484,396 420,394 344,346", 572, 300, 503, 296),
    hit("nose", "코", "116,356 168,280 180,184 220,186 236,256 312,262 338,300 338,372 296,366 176,368 142,374", 102, 262, 140, 330),
    hit("throat", "목", "150,398 200,380 338,376 340,480 326,640 288,640 278,500 206,474 160,438", 210, 578, 292, 588),
    "</svg>"])

if __name__ == "__main__":
    f = ROOT / "index.html"
    s = f.read_text(encoding="utf-8")
    a, b = "<!-- facemap -->", "<!-- /facemap -->"
    old = s[s.index(a) + len(a):s.index(b)]
    desc = old.split('<desc id="map-desc">')[1].split("</desc>")[0]
    f.write_text(s.replace(old, "\n        " + SVG.replace("DESC", desc) + "\n        "), encoding="utf-8")
    print("facemap", len(SVG) // 1024, "KB")
