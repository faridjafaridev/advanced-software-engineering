import * as THREE from "three";
import { GLTFLoader } from "/static/vendor/GLTFLoader.js";
import { Character } from "./character.js";

export const PLACES = {
  mine: { title: "Mine", x: -11, z: -2.9, height: 2.6, radius: 1.7, door: [-11, -0.7] },
  workshop: { title: "Workshop", x: -4, z: -2.6, height: 2.4, radius: 1.4, door: [-4, -0.6] },
  shop: { title: "Shop", x: 3, z: -2.6, height: 2.2, radius: 1.5, door: [3, -0.6] },
  arena: { title: "Arena", x: 12, z: -3, height: 3.1, radius: 1.6, door: [11, 0.9] },
};
export const GATE_X = 7.4;
const GATE_OPEN = -1.7;
const LIMITS = { minX: -15, maxX: 15.4, minZ: -1.6, maxZ: 4.4 };
const HERO_RADIUS = 0.35;

const SCENERY = [
  // model, x, z, size, turn
  ["building_mine_blue", -11, -2.9, 1.7],
  ["building_blacksmith_red", -4, -2.6, 2],
  ["building_market_yellow", 3, -2.6, 1.7],
  ["building_barracks_green", 12, -3, 1.7],
  ["building_home_A_blue", -7.4, 4.9, 1.6, 0.4],
  ["building_well_blue", -2.6, 4.6, 1.5],
  ["building_windmill_blue", 4.2, 5, 1.6, -0.3],
  ["building_home_B_blue", 0.8, 5.2, 1.5, -0.2],
  ["mountain_A_grass_trees", -15.2, -5.6, 1.5], ["mountain_B", -12.8, -6.2, 1.5],
  ["mountain_C_grass", -9.8, -6, 1.5], ["mountain_A", -7.4, -6.6, 1.3],
  ["trees_A_large", -5, -5.9, 1.4], ["trees_B_large", -2.4, -6, 1.4], ["trees_A_large", 0.2, -5.8, 1.4],
  ["trees_B_large", 2.8, -6, 1.4], ["trees_A_large", 5.4, -5.8, 1.4], ["mountain_B", 8.4, -6.6, 1.3],
  ["mountain_C_grass_trees", 11, -6.6, 1.5], ["mountain_A", 13.8, -6.2, 1.5],
  ["mountain_A_grass_trees", 16.8, -5, 1.5], ["mountain_B", -17.6, -2.6, 1.4], ["mountain_C_grass", -17.8, 0.6, 1.4],
  ["mountain_A_grass_trees", -17.6, 3.8, 1.4], ["mountain_C_grass", 18, -1.8, 1.4],
  ["mountain_A", 17.8, 1.4, 1.4], ["mountain_C_grass_trees", 17.6, 4.4, 1.4],
  ["trees_B_medium", -13.6, 5.6, 1.4], ["trees_A_medium", -10.6, 5.6, 1.4], ["trees_A_medium", 13, 5.7, 1.4],
  ["trees_B_medium", 10, 5.7, 1.4],
  ["tree_single_A", -7.6, -3.2, 1.6], ["tree_single_B", -0.6, -3.4, 1.6], ["tree_single_A", 5.6, -3.2, 1.5],
  ["tree_single_B", -5, 5.4, 1.5], ["tree_single_A", 2.6, 5.6, 1.4], ["tree_single_B", 6, 5.4, 1.5],
  ["resource_stone", -8.9, -1.9, 1.8], ["wheelbarrow", -13.2, -1.6, 1.9, 0.6],
  ["resource_lumber", -2, -2, 1.8], ["barrel", 0.9, -2, 1.8], ["crate_A_big", 5, -2, 1.8], ["sack", 5.4, -1.6, 1.8],
  ["weaponrack", 9.7, -2.2, 1.9], ["target", 14.4, -2, 2.2], ["target", 15.4, -1.4, 2.2, -0.4],
  ["flag_green", 10, -3, 2], ["flag_green", 14.2, -3.2, 2],
];
const ROCKS = [[-13.7, 1.3], [-11.9, 2.6], [-9.9, 1.5], [-13.9, 3.6], [-8.6, 3], [-10.6, 3.9]];

export class World {
  constructor(canvas) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.shadowMap.enabled = true;
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color("#5aa9e0");
    this.camera = new THREE.PerspectiveCamera(32, 1, 0.1, 100);
    this.solid = [];
    this.rocks = [];
    this.barriers = {};
    this.open = { mine: true, workshop: true, shop: true, arena: true };
    this.addLight();
    this.resize();
    addEventListener("resize", () => this.resize());
  }

  addLight() {
    this.scene.add(new THREE.HemisphereLight("#ffffff", "#b9c7a0", 1.9));
    this.sun = new THREE.DirectionalLight("#fff1d6", 2.6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    this.sun.shadow.normalBias = 0.03;
    Object.assign(this.sun.shadow.camera, { left: -13, right: 13, top: 12, bottom: -12 });
    this.scene.add(this.sun, this.sun.target);
  }

  async load() {
    const loader = new GLTFLoader();
    const file = (name) => loader.loadAsync(`/static/assets/${name}.glb`);
    const kinds = ["minion", "rogue", "mage", "warrior"];
    const [models, knight, ...skeletons] = await Promise.all([
      file("world"), file("knight"), ...kinds.map((kind) => file(`skeleton_${kind}`)),
    ]);
    this.models = models.scene;

    this.hero = new Character(knight);
    this.axe = this.model("axe_1handed");
    this.axe.visible = false;
    this.hero.hold(this.axe);
    this.hero.position.set(-7.5, 0, 1);
    this.scene.add(this.hero.body);

    this.monsters = {};
    kinds.forEach((kind, i) => {
      const monster = new Character(skeletons[i]);
      monster.hold(this.model("axe_1handed"));
      monster.body.visible = false;
      this.scene.add(monster.body);
      this.monsters[`Skeleton ${kind[0].toUpperCase()}${kind.slice(1)}`] = monster;
    });

    this.buildGround();
    for (const item of SCENERY) this.place(...item);
    for (const place of Object.values(PLACES)) this.solid.push({ x: place.x, z: place.z, radius: place.radius });
    this.buildRocks();
    this.buildGate();
    for (const name of ["mine", "workshop", "shop"]) {
      const { x } = PLACES[name];
      this.barriers[name] = this.place("barrier", x, -1.35, 0.7);
      this.barriers[name].visible = false;
    }
  }

  model(name) {
    const copy = this.models.getObjectByName(`${name}__`).clone();
    copy.traverse((part) => {
      if (part.isMesh) part.castShadow = part.receiveShadow = true;
    });
    return copy;
  }

  place(name, x, z, size = 1, turn = 0) {
    const thing = this.model(name);
    thing.position.set(x, 0, z);
    thing.scale.setScalar(size);
    thing.rotation.y = turn;
    this.scene.add(thing);
    return thing;
  }

  buildGround() {
    const spots = { hex_grass: [], hex_road_A: [], hex_water: [] };
    for (let row = -8; row <= 9; row++) {
      for (let column = -14; column <= 14; column++) {
        const kind = row === 0 ? "hex_road_A" : row >= 4 ? "hex_water" : "hex_grass";
        spots[kind].push([column * 2 + (row & 1), row * 1.732]);
      }
    }
    const matrix = new THREE.Matrix4();
    for (const [kind, list] of Object.entries(spots)) {
      let tile;
      this.model(kind).traverse((part) => { if (part.isMesh) tile = part; });
      const material = tile.material.clone();
      if (kind !== "hex_water") material.color.set("#b4e6b0");
      const tiles = new THREE.InstancedMesh(tile.geometry, material, list.length);
      list.forEach(([x, z], i) => tiles.setMatrixAt(i, matrix.makeTranslation(x, 0, z)));
      tiles.receiveShadow = true;
      this.scene.add(tiles);
    }
  }

  buildRocks() {
    const shapes = ["rock_single_E", "rock_single_C"];
    ROCKS.forEach(([x, z], i) => {
      const size = i % 2 ? 4.4 : 3.6;
      const model = this.place(shapes[i % 2], x, z, size, i);
      const rock = { x, z, radius: 0.6, hits: 0, size, model, gone: false };
      this.rocks.push(rock);
      this.solid.push(rock);
    });
  }

  buildGate() {
    for (const z of [-4.6, -2.3, 2.3, 4.6]) this.place("wall_straight", GATE_X, z, 1.15, Math.PI / 2);
    // open = below the ground
    this.gate = this.place("wall_straight_gate", GATE_X, 0, 1.15, Math.PI / 2);
    this.gate.position.y = GATE_OPEN;
    this.flags = ["flag_green", "flag_red"].map((name) => this.place(name, GATE_X - 0.8, 1.3, 2.6));
  }

  setOpen(name, open) {
    this.open[name] = open;
    if (this.barriers[name]) this.barriers[name].visible = !open;
  }

  hitRock(rock) {
    rock.hits += 1;
    rock.model.scale.setScalar(rock.size * (1 - rock.hits * 0.18));
    if (rock.hits < 3) return;
    rock.gone = true;
    rock.model.visible = false;
    setTimeout(() => {
      rock.hits = 0;
      rock.gone = false;
      rock.model.visible = true;
      rock.model.scale.setScalar(rock.size);
    }, 7000);
  }

  canStand(x, z) {
    const hero = this.hero.position;
    if (x < LIMITS.minX || x > LIMITS.maxX || z < LIMITS.minZ || z > LIMITS.maxZ) return false;
    if (Math.abs(x - GATE_X) < 0.85) {
      if (Math.abs(z) > 0.65) return false;
      // closed gate: only block the way in
      if (!this.open.arena && x > hero.x && x < GATE_X) return false;
    }
    return this.solid.every((thing) => {
      if (thing.gone) return true;
      const distance = Math.hypot(x - thing.x, z - thing.z);
      // allow moving away, a rock can respawn on top of the hero
      return distance > thing.radius + HERO_RADIUS || distance > Math.hypot(hero.x - thing.x, hero.z - thing.z);
    });
  }

  // returns false when something is in the way
  moveHero(dx, dz) {
    const hero = this.hero.position;
    this.hero.face(hero.x + dx, hero.z + dz);
    if (this.canStand(hero.x + dx, hero.z + dz)) {
      hero.x += dx;
      hero.z += dz;
      return true;
    }
    if (dx && this.canStand(hero.x + dx, hero.z)) {
      hero.x += dx;
      return true;
    }
    if (dz && this.canStand(hero.x, hero.z + dz)) {
      hero.z += dz;
      return true;
    }
    return false;
  }

  groundAt(clientX, clientY) {
    const mouse = new THREE.Vector2((clientX / this.width) * 2 - 1, 1 - (clientY / this.height) * 2);
    const ray = new THREE.Raycaster();
    ray.setFromCamera(mouse, this.camera);
    return ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0)), new THREE.Vector3());
  }

  toScreen(x, y, z) {
    const point = new THREE.Vector3(x, y, z).project(this.camera);
    return [((point.x + 1) / 2) * this.width, ((1 - point.y) / 2) * this.height];
  }

  update(dt) {
    this.hero.mixer.update(dt);
    for (const monster of Object.values(this.monsters)) if (monster.body.visible) monster.mixer.update(dt);

    const height = this.open.arena ? GATE_OPEN : 0;
    this.gate.position.y += (height - this.gate.position.y) * Math.min(1, dt * 4);
    this.flags[0].visible = this.open.arena;
    this.flags[1].visible = !this.open.arena;

    const { x, z } = this.hero.position;
    const viewX = THREE.MathUtils.clamp(x, -10.5, 11);
    const target = new THREE.Vector3(viewX, 0, z * 0.4 - 0.6);
    this.focus ??= target.clone();
    this.focus.lerp(target, Math.min(1, dt * 4));
    this.camera.position.set(this.focus.x, 13.2, this.focus.z + 11.8);
    this.camera.lookAt(this.focus.x, 0, this.focus.z - 0.4);
    this.sun.position.set(this.focus.x - 7, 14, this.focus.z + 8);
    this.sun.target.position.copy(this.focus);
    this.renderer.render(this.scene, this.camera);
  }

  resize() {
    const { clientWidth, clientHeight } = this.renderer.domElement;
    this.width = clientWidth;
    this.height = clientHeight;
    this.renderer.setSize(clientWidth, clientHeight, false);
    this.camera.aspect = clientWidth / clientHeight;
    // wider view on narrow screens
    this.camera.fov = this.camera.aspect < 1.4 ? 42 : 32;
    this.camera.updateProjectionMatrix();
  }
}
