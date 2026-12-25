/*
 * Watrfall Play SDK, version 1.0.0
 *
 * Copy this file into your game's folder and load it before your own
 * script, for example `<script src="play.js"></script>`. It gives you
 * `WatrfallPlay`:
 *
 *   WatrfallPlay.score(1250)      the player's current score
 *   WatrfallPlay.level(3)         the player's current level
 *   WatrfallPlay.pause()          the game is paused (a menu, say)
 *   WatrfallPlay.resume()         the game is running again
 *   WatrfallPlay.load()           a Promise of the player's save (a string), or null
 *   WatrfallPlay.save("...")      a Promise: true if the save was kept
 *
 * Saves are one string per player per game, at most 262144 bytes (UTF-8).
 * Players must be signed in to save; otherwise save() gives false and the
 * portal asks them to sign in. Draw your first screen first, then call
 * load(): nothing here ever waits on the portal, and when there is no
 * portal (your game opened on its own) load() gives null and save() false.
 *
 * It talks only to the page around your game (postMessage), makes no
 * network request and stores nothing. It also counts real clicks, key
 * presses and touches; plays are counted, and checked, on Play's servers.
 */
(function () {
  // This file can't import, so these mirror packages/lib/src/games/sdk-protocol.ts
  // (and events/types.ts); apps/portal/src/lib/sdk/play.test.ts fails if they drift.
  var CHANNEL = "watrfall-play";
  var VERSION = 1;
  var SDK_VERSION = "1.0.0";
  var MAX_SAVE_BYTES = 262144;
  var MAX_MESSAGE_BYTES = 1573888;
  var MAX_REQUEST_ID = 2147483647;
  var MAX_SCORE = 1e12;
  var MAX_LEVEL = 1000000;
  var REPLY_TIMEOUT_MS = 4000;
  var TICK_MS = 1000;
  var MAX_TICK_MS = 2500;

  var win = window;
  var doc = win.document;
  if (win.WatrfallPlay) return;
  var framed = false;
  try {
    framed = win.parent && win.parent !== win;
  } catch {
    framed = false;
  }

  var portalSeen = false;
  var noPortal = !framed;
  var paused = false;
  var pending = { activeMs: 0, pointer: 0, key: 0, touch: 0 };
  var score, level, sentScore, sentLevel;
  var lastTick = Date.now();
  // No prototype: a reply naming "constructor" as its id must find nothing.
  var requests = Object.create(null);
  // Random start: a late answer meant for the copy before a reload can't match ours.
  var nextId = 1 + Math.floor(Math.random() * 1000000000);

  function post(msg) {
    if (!framed) return;
    try {
      msg.channel = CHANNEL;
      msg.v = VERSION;
      win.parent.postMessage(msg, "*");
    } catch {
      /* a message the page can't take is dropped */
    }
  }

  function running() {
    return !paused && !doc.hidden;
  }

  function tick() {
    var now = Date.now();
    var delta = now - lastTick;
    lastTick = now;
    if (running() && delta > 0) pending.activeMs += Math.min(delta, MAX_TICK_MS);
    report();
  }

  function report() {
    var changed = pending.activeMs || pending.pointer || pending.key || pending.touch || score !== sentScore || level !== sentLevel;
    if (!changed) return;
    var msg = { type: "report", activeMs: Math.floor(pending.activeMs), pointer: pending.pointer, key: pending.key, touch: pending.touch };
    if (score !== undefined) msg.score = score;
    if (level !== undefined) msg.level = level;
    pending = { activeMs: 0, pointer: 0, key: 0, touch: 0 };
    sentScore = score;
    sentLevel = level;
    post(msg);
  }

  function count(kind) {
    return function (event) {
      try {
        if (!event.isTrusted || event.repeat) return;
        pending[kind] += 1;
      } catch {
        /* never let a listener throw into the game */
      }
    };
  }

  function utf8Bytes(text) {
    try {
      return new TextEncoder().encode(text).length;
    } catch {
      return text.length * 3;
    }
  }

  // The same loop as sdk-protocol.ts: a lone surrogate would be rewritten on the way into the database.
  function wellFormed(text) {
    for (var i = 0; i < text.length; i++) {
      var unit = text.charCodeAt(i);
      if (unit >= 0xd800 && unit <= 0xdbff) {
        var next = text.charCodeAt(i + 1);
        if (!(next >= 0xdc00 && next <= 0xdfff)) return false;
        i++;
      } else if (unit >= 0xdc00 && unit <= 0xdfff) {
        return false;
      }
    }
    return true;
  }

  // Answered only by a reply of its own kind. Sent before the portal's welcome, it is sent again on it: the
  // portal may not have been listening yet (a game loaded from cache).
  function request(msg, fallback, answeredBy) {
    return new Promise(function (resolve) {
      if (noPortal) return resolve(fallback);
      var id = nextId++;
      if (nextId > MAX_REQUEST_ID) nextId = 1;
      var timer = setTimeout(function () {
        delete requests[id];
        if (!portalSeen) noPortal = true;
        resolve(fallback);
      }, REPLY_TIMEOUT_MS);
      msg.id = id;
      requests[id] = {
        answeredBy: answeredBy,
        message: portalSeen ? null : msg,
        settle: function (value) {
          clearTimeout(timer);
          delete requests[id];
          resolve(value);
        },
      };
      post(msg);
    });
  }

  function resendEarlyRequests() {
    for (var id in requests) {
      var early = requests[id];
      if (early.message) {
        post(early.message);
        early.message = null;
      }
    }
  }

  function onMessage(event) {
    try {
      if (event.source !== win.parent) return;
      var data = event.data;
      if (!data || typeof data !== "object" || data.channel !== CHANNEL || data.v !== VERSION) return;
      if (data.type === "welcome") {
        var first = !portalSeen;
        portalSeen = true;
        noPortal = false;
        if (first) resendEarlyRequests();
        return;
      }
      var asked = requests[data.id];
      if (!asked || typeof asked.settle !== "function" || asked.answeredBy !== data.type) return;
      if (data.type === "loaded") asked.settle(typeof data.data === "string" ? data.data : null);
      else asked.settle(data.ok === true);
    } catch {
      /* a reply we can't read is ignored */
    }
  }

  var api = {
    version: SDK_VERSION,
    score: function (value) {
      if (typeof value === "number" && isFinite(value) && Math.abs(value) <= MAX_SCORE) score = value;
    },
    level: function (value) {
      if (typeof value === "number" && isFinite(value) && value >= 0 && value <= MAX_LEVEL) level = Math.floor(value);
    },
    pause: function () {
      tick();
      paused = true;
    },
    resume: function () {
      lastTick = Date.now();
      paused = false;
    },
    load: function () {
      try {
        return request({ type: "load" }, null, "loaded");
      } catch {
        return Promise.resolve(null);
      }
    },
    save: function (data) {
      try {
        if (typeof data !== "string" || !wellFormed(data) || utf8Bytes(data) > MAX_SAVE_BYTES) return Promise.resolve(false);
        var size = utf8Bytes(JSON.stringify({ channel: CHANNEL, v: VERSION, type: "save", id: MAX_REQUEST_ID, data: data }));
        if (size > MAX_MESSAGE_BYTES) return Promise.resolve(false);
        return request({ type: "save", data: data }, false, "saved");
      } catch {
        return Promise.resolve(false);
      }
    },
  };

  try {
    win.WatrfallPlay = api;
    if (framed) {
      win.addEventListener("message", onMessage);
      win.addEventListener("pointerdown", count("pointer"), { capture: true, passive: true });
      win.addEventListener("keydown", count("key"), { capture: true, passive: true });
      win.addEventListener("touchstart", count("touch"), { capture: true, passive: true });
      doc.addEventListener("visibilitychange", function () {
        // Becoming visible: the time since the last tick was hidden time, so the clock restarts before the tick.
        if (!doc.hidden) lastTick = Date.now();
        tick();
      });
      win.addEventListener("load", function () {
        if (!portalSeen) post({ type: "hello", sdk: SDK_VERSION });
      });
      setInterval(tick, TICK_MS);
      post({ type: "hello", sdk: SDK_VERSION });
    }
  } catch {
    /* the game runs on without the portal */
  }
})();