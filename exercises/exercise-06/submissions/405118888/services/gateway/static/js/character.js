import * as THREE from "three";

const SPARE_PARTS = ["1H_Sword_Offhand", "2H_Sword", "Rectangle_Shield", "Round_Shield", "Spike_Shield"];

export class Character {
  constructor(gltf) {
    this.body = gltf.scene;
    this.body.scale.setScalar(0.5);
    this.clips = gltf.animations;
    this.mixer = new THREE.AnimationMixer(this.body);
    this.busy = false;
    this.body.traverse((part) => {
      if (part.isMesh) {
        part.castShadow = true;
        part.frustumCulled = false;
      }
      if (SPARE_PARTS.includes(part.name)) part.visible = false;
    });
  }

  get position() {
    return this.body.position;
  }

  part(name) {
    return this.body.getObjectByName(name);
  }

  hold(tool) {
    // "handslot.r" in the model, GLTFLoader removes the dot
    this.part("handslotr").add(tool);
  }

  face(x, z) {
    this.body.rotation.y = Math.atan2(x - this.position.x, z - this.position.z);
  }

  loop(name) {
    if (this.busy || this.current?.name === name) return;
    this.switchTo(name, THREE.LoopRepeat);
  }

  // resolves when the animation is finished
  once(name, { speed = 1, stay = false } = {}) {
    this.busy = true;
    const action = this.switchTo(name, THREE.LoopOnce);
    action.clampWhenFinished = true;
    action.timeScale = speed;
    return new Promise((resolve) => {
      setTimeout(() => {
        if (this.action === action) this.busy = stay;
        resolve();
      }, (action.getClip().duration / speed) * 1000);
    });
  }

  switchTo(name, mode) {
    const clip = this.clips.find((c) => c.name === name);
    const next = this.mixer.clipAction(clip);
    next.reset().setLoop(mode).fadeIn(0.12).play();
    if (this.action && this.action !== next) this.action.fadeOut(0.12);
    this.action = next;
    this.current = clip;
    return next;
  }
}
