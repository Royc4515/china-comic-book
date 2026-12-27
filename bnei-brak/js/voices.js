/* Yiddish calls from the street: "gevald", "shkoyach" and friends. Two speakers take turns.
   The clips sit in js/voices-data.js as base64 and not as audio files, because a sandboxed frame
   is refused when it fetches a file, and decodeAudioData needs the bytes. */
(function () {
  'use strict';
  const RCB = (window.RCB = window.RCB || {});

  const LEVEL = 0.8;
  const REST_S = { nu: 2.5, vosiz: 6 };    // calls tied to things people repeat quickly; otherwise they get tiresome

  RCB.createVoices = function createVoices(ctx, destination) {
    const out = ctx.createGain();
    out.gain.value = LEVEL;
    out.connect(destination);

    const buffers = {};
    const last = {};          // call -> when it was last heard
    let turn = 0;
    let playing = null;       // { src, gain, id, until }

    // the data file is large, so it is only requested once sound is really on
    const ready = new Promise((resolve, reject) => {
      if (RCB.VOICE_CLIPS) { resolve(); return; }
      const s = document.createElement('script');
      s.src = 'js/voices-data.js';
      s.onload = resolve;
      s.onerror = () => reject(new Error('voice clips did not load'));
      document.head.appendChild(s);
    });
    ready.catch((err) => console.warn(err.message));

    function buffer(id, n) {
      const key = id + n;
      if (!buffers[key]) {
        const bytes = Uint8Array.from(atob(RCB.VOICE_CLIPS[id][n]), (c) => c.charCodeAt(0));
        // callback form: older iOS Safari has no promise version
        buffers[key] = new Promise((ok, no) => ctx.decodeAudioData(bytes.buffer, ok, no));
      }
      return buffers[key];
    }

    function stop() {
      if (!playing) return;
      playing.gain.gain.setTargetAtTime(0, ctx.currentTime, 0.03);
      playing.src.stop(ctx.currentTime + 0.15);
      playing = null;
    }

    return {
      stop,
      /** urgent calls cut off whoever is speaking; the rest wait for silence, meaning they are skipped. */
      async say(id, { urgent = false } = {}) {
        const now = ctx.currentTime;
        if (!urgent && playing && playing.until > now) return false;
        if (last[id] !== undefined && now - last[id] < (REST_S[id] || 0)) return false;
        last[id] = now;
        await ready;
        const clips = RCB.VOICE_CLIPS[id];
        if (!clips) return false;
        const buf = await buffer(id, turn++ % clips.length);
        if (ctx.currentTime - now > 1.2) return false;    // slow first load: a late "gevald" is worse than none
        stop();
        const src = ctx.createBufferSource();
        const gain = ctx.createGain();
        src.buffer = buf;
        src.playbackRate.value = 0.97 + Math.random() * 0.06;   // the same clip never sounds exactly the same twice
        src.connect(gain);
        gain.connect(out);
        src.start();
        playing = { src, gain, id, until: ctx.currentTime + buf.duration };
        return true;
      },
      status: () => ({ last: { ...last }, speaking: !!playing && playing.until > ctx.currentTime ? playing.id : null })
    };
  };
})();
