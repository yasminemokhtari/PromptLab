/* =========================================================
   PROMPTLAB — LOCAL PIPER AUDIO NARRATION
   Audio is generated locally with Piper and stored in /audio.
   No browser speech synthesis, cloud API, or API key is used.
   ========================================================= */

const scenes = [...document.querySelectorAll('.scene')];
const dotsRoot = document.getElementById('sceneDots');
let activeScene = 0;

const avaPlay = document.getElementById('avaPlay');
const avaReplay = document.getElementById('avaReplay');
const avaStatus = document.getElementById('avaStatus');
const avaCaption = document.getElementById('avaCaption');
const avaRate = document.getElementById('avaRate');
const avaRateValue = document.getElementById('avaRateValue');
const avaVolume = document.getElementById('avaVolume');
const avaVolumeValue = document.getElementById('avaVolumeValue');
const avaAuto = document.getElementById('avaAuto');
const avaEnabled = document.getElementById('avaEnabled');
const avaAudio = document.getElementById('avaAudio');
const avaAvatar = document.querySelector('.ava-avatar');

const narrationScripts = window.PROMPTLAB_NARRATION?.scenes || [];
let hasUserStartedNarration = false;
let currentAudioKey = null;

function updateAvaStatus(message) {
  if (avaStatus) avaStatus.textContent = message;
}

function setSpeaking(isSpeaking) {
  avaAvatar?.classList.toggle('is-speaking', isSpeaking);
  avaPlay.textContent = isSpeaking ? 'Ⅱ PAUSE' : '▶ PLAY';
  avaPlay.setAttribute('aria-pressed', String(isSpeaking));
}

function stopNarration(resetTime = true) {
  avaAudio.pause();
  if (resetTime) avaAudio.currentTime = 0;
  setSpeaking(false);
}

function audioPath(key) {
  return key === 'workshop'
    ? 'audio/scene-07-workshop.wav'
    : `audio/scene-${String(key + 1).padStart(2, '0')}.wav`;
}

async function playNarration(key, { replay = false } = {}) {
  if (!avaEnabled.checked) {
    updateAvaStatus('Narration is disabled. Turn it on to listen.');
    return;
  }

  const text = key === 'workshop'
    ? window.PROMPTLAB_NARRATION?.workshop
    : narrationScripts[key];

  if (!text) {
    updateAvaStatus('Narration script is missing.');
    return;
  }

  hasUserStartedNarration = true;
  if (currentAudioKey !== key || replay) {
    stopNarration();
    currentAudioKey = key;
    avaAudio.src = audioPath(key);
    avaCaption.textContent = text;
  }

  avaAudio.playbackRate = Number(avaRate.value);
  avaAudio.volume = Number(avaVolume.value);

  try {
    await avaAudio.play();
    setSpeaking(true);
    updateAvaStatus(key === 'workshop'
      ? 'Ava is explaining the Prompt Builder'
      : `Ava is explaining scene ${key + 1} of ${scenes.length}`);
  } catch (error) {
    setSpeaking(false);
    updateAvaStatus('Audio file not found or playback blocked. Generate the Piper audio files using tools/generate_audio.py.');
    console.error('PromptLab narration playback:', error);
  }
}

avaPlay.addEventListener('click', async () => {
  if (!avaEnabled.checked) {
    updateAvaStatus('Turn on Narration enabled to listen.');
    return;
  }
  if (!avaAudio.paused) {
    avaAudio.pause();
    setSpeaking(false);
    updateAvaStatus('Explanation paused');
    return;
  }
  if (currentAudioKey === null) {
    await playNarration(activeScene);
  } else {
    try {
      avaAudio.playbackRate = Number(avaRate.value);
      avaAudio.volume = Number(avaVolume.value);
      await avaAudio.play();
      setSpeaking(true);
      updateAvaStatus('Ava has resumed the explanation');
    } catch (error) {
      await playNarration(activeScene);
    }
  }
});

avaReplay.addEventListener('click', () => {
  playNarration(currentAudioKey === 'workshop' ? 'workshop' : activeScene, { replay: true });
});

avaAudio.addEventListener('ended', () => {
  setSpeaking(false);
  updateAvaStatus(currentAudioKey === 'workshop'
    ? 'Prompt Builder explanation complete'
    : `Scene ${activeScene + 1} explanation complete`);
});

avaAudio.addEventListener('pause', () => setSpeaking(false));
avaAudio.addEventListener('play', () => setSpeaking(true));
avaAudio.addEventListener('error', () => {
  setSpeaking(false);
  updateAvaStatus('Audio file unavailable. Run the Piper generator to create this scene audio.');
});

avaRate.addEventListener('input', () => {
  const rate = Number(avaRate.value);
  avaRateValue.textContent = `${rate.toFixed(2).replace(/0$/, '')}×`;
  avaAudio.playbackRate = rate;
});

avaVolume.addEventListener('input', () => {
  const volume = Number(avaVolume.value);
  avaVolumeValue.textContent = `${Math.round(volume * 100)}%`;
  avaAudio.volume = volume;
});

avaEnabled.addEventListener('change', () => {
  if (!avaEnabled.checked) {
    stopNarration();
    currentAudioKey = null;
    updateAvaStatus('Narration disabled');
  } else {
    updateAvaStatus('Narration enabled. Press Play when you are ready.');
  }
});

avaAuto.addEventListener('change', () => {
  updateAvaStatus(avaAuto.checked
    ? 'Auto-play is on for the next scene'
    : 'Auto-play is off. Press Play when ready.');
});

/* Scene navigation dots */
scenes.forEach((scene, index) => {
  const dot = document.createElement('button');
  dot.type = 'button';
  dot.setAttribute('aria-label', `Go to scene ${index + 1}`);
  dot.addEventListener('click', () => showScene(index));
  dotsRoot.appendChild(dot);
});
const dots = [...dotsRoot.children];

function showScene(index) {
  const nextScene = Math.max(0, Math.min(scenes.length - 1, index));
  const sceneChanged = nextScene !== activeScene;
  activeScene = nextScene;

  stopNarration();
  currentAudioKey = null;
  scenes.forEach((scene, i) => scene.classList.toggle('active', i === activeScene));
  dots.forEach((dot, i) => dot.classList.toggle('active', i === activeScene));
  document.getElementById('sceneCounter').textContent =
    `SCENE ${String(activeScene + 1).padStart(2, '0')} / ${String(scenes.length).padStart(2, '0')}`;
  document.getElementById('timelineProgress').style.width =
    `${(activeScene + 1) / scenes.length * 100}%`;
  document.getElementById('previous').disabled = activeScene === 0;
  document.getElementById('next').textContent =
    activeScene === scenes.length - 1 ? 'REPLAY ↻' : 'NEXT SCENE →';

  avaCaption.textContent = narrationScripts[activeScene] || 'Press Play to hear the explanation.';
  updateAvaStatus(`Scene ${activeScene + 1}: explanation ready`);

  if (sceneChanged && hasUserStartedNarration && avaEnabled.checked && avaAuto.checked) {
    playNarration(activeScene);
  }
}

document.getElementById('previous').addEventListener('click', () => showScene(activeScene - 1));
document.getElementById('next').addEventListener('click', () =>
  showScene(activeScene === scenes.length - 1 ? 0 : activeScene + 1)
);
document.getElementById('restart').addEventListener('click', () => {
  showScene(0);
  window.scrollTo({ top: 0, behavior: 'smooth' });
});
document.getElementById('openWorkshop').addEventListener('click', () => {
  document.getElementById('workshop').scrollIntoView({ behavior: 'smooth' });
  if (avaEnabled.checked) playNarration('workshop');
});

/* Prompt builder */
const fieldIds = ['role', 'context', 'task', 'constraints', 'format'];

function assemblePrompt() {
  const value = id => document.getElementById(id).value.trim();
  const labels = ['ROLE', 'CONTEXT', 'TASK', 'CONSTRAINTS', 'OUTPUT FORMAT'];
  const prompt = fieldIds
    .map((id, i) => `${labels[i]}\n${value(id)}`)
    .join('\n\n');
  document.getElementById('promptOutput').textContent = prompt;
  return prompt;
}

fieldIds.forEach(id => {
  document.getElementById(id).addEventListener('input', assemblePrompt);
  document.getElementById(id).addEventListener('change', assemblePrompt);
});

document.getElementById('copyPrompt').addEventListener('click', async () => {
  const button = document.getElementById('copyPrompt');
  try {
    await navigator.clipboard.writeText(assemblePrompt());
    button.textContent = 'COPIED ✓';
    updateAvaStatus('Your prompt was copied. You can now test it with an AI assistant.');
    setTimeout(() => button.textContent = 'COPY PROMPT　▣', 1500);
  } catch {
    button.textContent = 'SELECT AND COPY THE TEXT';
  }
});

/* Stop playback cleanly when the learner leaves or closes the lesson. */
window.addEventListener('pagehide', () => stopNarration());
document.addEventListener('visibilitychange', () => {
  if (document.hidden) {
    stopNarration(false);
    updateAvaStatus('Narration paused while the lesson is in the background');
  }
});

showScene(0);
assemblePrompt();
