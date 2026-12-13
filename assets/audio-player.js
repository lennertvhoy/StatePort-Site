(function () {
  "use strict";

  var SPEEDS = [1, 1.25, 1.5, 1.75, 0.85];

  function formatTime(seconds) {
    if (!Number.isFinite(seconds) || seconds < 0) return "0:00";
    var whole = Math.floor(seconds);
    var mins = Math.floor(whole / 60);
    var secs = whole % 60;
    return mins + ":" + (secs < 10 ? "0" : "") + secs;
  }

  function readSavedPos(key) {
    try {
      var raw = window.localStorage.getItem(key);
      if (!raw) return 0;
      var parsed = parseFloat(raw);
      return Number.isFinite(parsed) && parsed > 2 ? parsed : 0;
    } catch (_err) {
      return 0;
    }
  }

  function writeSavedPos(key, seconds) {
    try {
      if (seconds <= 0) {
        window.localStorage.removeItem(key);
      } else {
        window.localStorage.setItem(key, seconds.toFixed(1));
      }
    } catch (_err) {
      // Ignore storage failures in private browsing modes.
    }
  }

  function initPlayer(root) {
    var audio = root.querySelector("audio");
    if (!audio) return;

    var playerId = root.getAttribute("data-audio-id") || "default";
    var storageKey = "stateport-audio-pos:" + playerId;
    var chaptersUrl = root.getAttribute("data-chapters-src") || "";
    var declaredDuration = parseFloat(root.getAttribute("data-duration") || "0");

    var toggleBtn = root.querySelector("[data-audio-toggle]");
    var backBtn = root.querySelector("[data-audio-back]");
    var fwdBtn = root.querySelector("[data-audio-forward]");
    var speedBtn = root.querySelector("[data-audio-speed]");
    var seekInput = root.querySelector("[data-audio-seek]");
    var timeEl = root.querySelector("[data-audio-time]");
    var statusEl = root.querySelector("[data-audio-status]");
    var chaptersWrap = root.querySelector("[data-audio-chapters]");

    var speedIndex = 0;
    var lastSaved = 0;
    var pendingResume = readSavedPos(storageKey);
    var hasAppliedResume = false;
    var chapters = [];

    function collectChaptersFromDom() {
      if (!chaptersWrap) return [];
      var buttons = chaptersWrap.querySelectorAll("button[data-chapter-start]");
      var list = [];
      for (var i = 0; i < buttons.length; i += 1) {
        var btn = buttons[i];
        var start = parseFloat(btn.getAttribute("data-chapter-start") || "0");
        list.push({
          start: Number.isFinite(start) ? start : 0,
          button: btn
        });
      }
      return list;
    }

    function bindChapterButtons() {
      chapters = collectChaptersFromDom();
      for (var i = 0; i < chapters.length; i += 1) {
        (function (entry) {
          entry.button.addEventListener("click", function () {
            hasAppliedResume = true;
            var seekTo = function () {
              audio.currentTime = entry.start;
              updateProgress();
              var playPromise = audio.play();
              if (playPromise && typeof playPromise.catch === "function") {
                playPromise.catch(function () {});
              }
            };
            if (audio.readyState >= 1) {
              seekTo();
            } else {
              audio.addEventListener("loadedmetadata", seekTo, { once: true });
              audio.load();
            }
          });
        })(chapters[i]);
      }
    }

    function renderChaptersFromManifest(data) {
      if (!chaptersWrap || !data || !Array.isArray(data.chapters) || !data.chapters.length) {
        return;
      }
      if (typeof data.duration_seconds === "number" && data.duration_seconds > 0) {
        declaredDuration = data.duration_seconds;
      }
      while (chaptersWrap.firstChild) {
        chaptersWrap.removeChild(chaptersWrap.firstChild);
      }
      for (var i = 0; i < data.chapters.length; i += 1) {
        var ch = data.chapters[i];
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "audio-chapter";
        btn.setAttribute("data-chapter-start", String(ch.start));

        var timeSpan = document.createElement("span");
        timeSpan.className = "audio-chapter-time";
        timeSpan.textContent = formatTime(ch.start);

        var titleSpan = document.createElement("span");
        titleSpan.className = "audio-chapter-title";
        titleSpan.textContent = ch.title;

        btn.appendChild(timeSpan);
        btn.appendChild(titleSpan);
        chaptersWrap.appendChild(btn);
      }
      bindChapterButtons();
      updateProgress();
    }

    function totalDuration() {
      if (Number.isFinite(audio.duration) && audio.duration > 0) {
        return audio.duration;
      }
      return declaredDuration > 0 ? declaredDuration : 0;
    }

    function highlightActiveChapter(now) {
      if (!chapters.length) return;
      var activeIdx = 0;
      for (var i = 0; i < chapters.length; i += 1) {
        if (now + 0.35 >= chapters[i].start) {
          activeIdx = i;
        }
      }
      for (var j = 0; j < chapters.length; j += 1) {
        var active = j === activeIdx;
        chapters[j].button.classList.toggle("is-active", active);
        if (active) {
          chapters[j].button.setAttribute("aria-current", "true");
        } else {
          chapters[j].button.removeAttribute("aria-current");
        }
      }
    }

    function updateProgress() {
      var dur = totalDuration();
      var now = Number.isFinite(audio.currentTime) ? audio.currentTime : 0;
      if (!hasAppliedResume && pendingResume > 0 && now === 0) {
        now = pendingResume;
      }
      if (timeEl) {
        timeEl.textContent = formatTime(now) + " / " + formatTime(dur);
      }
      if (seekInput) {
        seekInput.max = dur > 0 ? String(Math.round(dur)) : "100";
        seekInput.value = String(Math.round(now));
        seekInput.setAttribute("aria-valuetext", formatTime(now) + " of " + formatTime(dur));
      }
      highlightActiveChapter(now);
    }

    function setPlayingState(playing) {
      if (!toggleBtn) return;
      toggleBtn.textContent = playing ? "Pause" : "Play";
      toggleBtn.setAttribute("aria-pressed", playing ? "true" : "false");
    }

    function applyPendingResume() {
      if (hasAppliedResume || pendingResume <= 0) return;
      var dur = totalDuration();
      if (dur > 0 && pendingResume >= dur - 3) {
        pendingResume = 0;
        writeSavedPos(storageKey, 0);
        hasAppliedResume = true;
        return;
      }
      audio.currentTime = pendingResume;
      hasAppliedResume = true;
      if (statusEl) {
        statusEl.textContent = "Resumed from " + formatTime(pendingResume) + ".";
      }
      updateProgress();
    }

    function jumpBy(delta) {
      var doJump = function () {
        applyPendingResume();
        var dur = totalDuration();
        var target = (audio.currentTime || 0) + delta;
        if (target < 0) target = 0;
        if (dur > 0 && target > dur) target = dur;
        audio.currentTime = target;
        writeSavedPos(storageKey, target);
        updateProgress();
      };
      if (audio.readyState >= 1) {
        doJump();
      } else {
        audio.addEventListener("loadedmetadata", doJump, { once: true });
        audio.load();
      }
    }

    if (toggleBtn) {
      toggleBtn.addEventListener("click", function () {
        if (audio.paused) {
          var startPlayback = function () {
            applyPendingResume();
            var playPromise = audio.play();
            if (playPromise && typeof playPromise.catch === "function") {
              playPromise.catch(function () {});
            }
          };
          if (audio.readyState >= 1 || pendingResume <= 0) {
            startPlayback();
          } else {
            audio.addEventListener("loadedmetadata", startPlayback, { once: true });
            audio.load();
          }
        } else {
          audio.pause();
        }
      });
    }

    if (backBtn) {
      backBtn.addEventListener("click", function () {
        jumpBy(-15);
      });
    }

    if (fwdBtn) {
      fwdBtn.addEventListener("click", function () {
        jumpBy(30);
      });
    }

    if (speedBtn) {
      speedBtn.addEventListener("click", function () {
        speedIndex = (speedIndex + 1) % SPEEDS.length;
        var nextRate = SPEEDS[speedIndex];
        audio.playbackRate = nextRate;
        speedBtn.textContent = nextRate + "x";
        if (statusEl) {
          statusEl.textContent = "Playback speed " + nextRate + "x.";
        }
      });
    }

    if (seekInput) {
      seekInput.addEventListener("input", function () {
        var target = parseFloat(seekInput.value);
        if (!Number.isFinite(target)) return;
        hasAppliedResume = true;
        if (audio.readyState >= 1) {
          audio.currentTime = target;
          updateProgress();
        } else {
          pendingResume = target;
          audio.addEventListener(
            "loadedmetadata",
            function () {
              audio.currentTime = target;
              updateProgress();
            },
            { once: true }
          );
          audio.load();
        }
      });
    }

    audio.addEventListener("loadedmetadata", function () {
      if (!hasAppliedResume && pendingResume > 0) {
        applyPendingResume();
      } else {
        updateProgress();
      }
    });

    audio.addEventListener("play", function () {
      setPlayingState(true);
    });

    audio.addEventListener("pause", function () {
      setPlayingState(false);
      if (Number.isFinite(audio.currentTime) && audio.currentTime > 2) {
        writeSavedPos(storageKey, audio.currentTime);
      }
    });

    audio.addEventListener("timeupdate", function () {
      updateProgress();
      var now = audio.currentTime || 0;
      if (Math.abs(now - lastSaved) >= 2) {
        lastSaved = now;
        writeSavedPos(storageKey, now);
      }
    });

    audio.addEventListener("ended", function () {
      setPlayingState(false);
      pendingResume = 0;
      lastSaved = 0;
      writeSavedPos(storageKey, 0);
      if (statusEl) {
        statusEl.textContent = "Finished audio companion.";
      }
    });

    root.classList.add("audio-companion--enhanced");
    audio.controls = false;
    bindChapterButtons();
    if (pendingResume > 0 && statusEl) {
      statusEl.textContent = "Saved position at " + formatTime(pendingResume) + ".";
    }
    updateProgress();

    if (chaptersUrl && typeof window.fetch === "function") {
      window
        .fetch(chaptersUrl, { credentials: "same-origin" })
        .then(function (resp) {
          return resp.ok ? resp.json() : null;
        })
        .then(function (data) {
          if (data) renderChaptersFromManifest(data);
        })
        .catch(function () {
          // Static HTML chapter buttons already work offline or on file://.
        });
    }
  }

  function boot() {
    var players = document.querySelectorAll("[data-audio-player]");
    for (var i = 0; i < players.length; i += 1) {
      initPlayer(players[i]);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot, { once: true });
  } else {
    boot();
  }
})();
