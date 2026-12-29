import * as THREE from "three";
import { get, post } from "./api.js";
import { Terminal } from "./terminal.js";
import * as ui from "./ui.js";
import { GATE_X, PLACES, World } from "./world.js";

const { $ } = ui;
const SPEED = 4;
const KEYS = {
  KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1],
  KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0],
};

const world = new World($("world"));
const pressed = new Set();
let player = "";
let playing = false;
let bag = null;
let path = [];
let afterWalk = null;
let nearby = null;
let working = false;
let fight = null;
const terminal = new Terminal(() => player, refresh);

function setBag(next) {
  bag = next;
  ui.showBag(bag);
  const has = (kind) => Boolean(bag?.tools.some((tool) => tool.kind === kind));
  world.hero.part("1H_Sword").visible = has("sword") && !world.axe.visible;
  world.hero.part("Badge_Shield").visible = has("shield");
}

function showError(error) {
  ui.toast(error.message, true);
  if (error.offline) refresh();
}

async function refresh() {
  let state;
  try {
    state = await get(`/api/state?player=${encodeURIComponent(player)}`);
  } catch (error) {
    ui.toast(error.message, true);
    return;
  }
  for (const [name, open] of Object.entries(state.places)) {
    if (world.open[name] && !open) ui.toast(`The ${name} is closed`, true);
    if (!world.open[name] && open) ui.toast(`The ${name} is open again`);
    world.setOpen(name, open);
  }
  ui.updateLabels(state);
  terminal.showServices(state.services);
  ui.showScore(state.score, state.waiting);
  if (!working) setBag(state.bag);
  if (fight && !state.services.battle) leaveFight("The battle service stopped, so the fight is over");
}

const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function mine(rock) {
  if (working) return;
  working = true;
  const { hero } = world;
  hero.face(rock.x, rock.z);
  world.axe.visible = true;
  hero.part("1H_Sword").visible = false;
  const swing = hero.once("1H_Melee_Attack_Chop", { speed: 1.5 });
  try {
    const [result] = await Promise.all([post("/api/mine", { player }), pause(350)]);
    world.hitRock(rock);
    ui.pop(world, rock.x, 1, rock.z, `+ ${ui.listOf(result.ores)}`);
    bag = result.bag;
    if (result.score) ui.showScore(result.score);
  } catch (error) {
    showError(error);
  }
  await swing;
  world.axe.visible = false;
  setBag(bag);
  working = false;
}

async function openWorkshop() {
  const recipes = await get("/api/recipes");
  const show = () => ui.openDialog("Workshop", "Choose a sword. A stronger sword also attracts stronger skeletons.",
    recipes.map((recipe) => {
      const owned = bag?.tools.some((tool) => tool.name === recipe.name);
      const enough = Object.entries(recipe.cost).every(([ore, n]) => (bag?.items[ore] ?? 0) >= n);
      return {
        name: `${recipe.name}, power ${recipe.power}`,
        info: `Costs ${ui.listOf(recipe.cost)}`,
        action: owned ? "Owned" : "Craft",
        disabled: owned || !enough,
        onClick: () => trade("/api/craft", { recipe: recipe.name }, (r) => `Your ${r.made} is ready`, show),
      };
    }));
  show();
}

async function openShop() {
  const catalog = await get("/api/catalog");
  const show = () => {
    const value = Object.entries(catalog.buys).reduce((sum, [ore, price]) => sum + (bag?.items[ore] ?? 0) * price, 0);
    const products = catalog.sells.map((product) => {
      const owned = bag?.tools.some((tool) => tool.name === product.name);
      return {
        name: product.name,
        info: `${product.info}. Costs ${product.price} coins`,
        action: owned ? "Owned" : "Buy",
        disabled: owned || (bag?.items.coins ?? 0) < product.price,
        onClick: () => trade("/api/buy", { product: product.name }, (r) => `You bought the ${r.bought}`, show),
      };
    });
    const sell = {
      name: "Sell all ores",
      info: value ? `Worth ${value} coins` : "Your bag has no ores",
      action: "Sell",
      disabled: !value,
      onClick: () => trade("/api/sell", {}, (r) => `You got ${r.coins} coins`, show),
    };
    ui.openDialog("Shop", `You have ${bag?.items.coins ?? 0} coins.`, [sell, ...products]);
  };
  show();
}

async function trade(url, body, message, show) {
  if (working) return;
  working = true;
  try {
    const result = await post(url, { player, ...body });
    setBag(result.bag);
    if (result.score) ui.showScore(result.score);
    ui.toast(message(result));
    show();
  } catch (error) {
    $("dialog").close();
    showError(error);
  }
  working = false;
}

function monsterOf(current) {
  return world.monsters[current.monster.name];
}

async function startFight() {
  if (working || fight) return;
  working = true;
  try {
    const started = await post("/api/fights", { player });
    const monster = monsterOf(started);
    world.hero.position.set(11, 0, 0.9);
    monster.position.set(12.6, 0, 0.9);
    world.hero.face(13, 0.9);
    monster.face(11, 0.9);
    monster.busy = false;
    monster.body.visible = true;
    fight = started;
    ui.showFight(fight, `A ${fight.monster.name} appears!`);
    setFightButtons(false);
    await monster.once("Spawn_Ground_Skeletons", { speed: 1.4 });
    monster.loop("Idle_Combat");
    setFightButtons(true);
  } catch (error) {
    showError(error);
  }
  working = false;
}

function setFightButtons(on) {
  $("attack").disabled = $("block").disabled = !on;
}

async function fightTurn(action) {
  if (working || !fight) return;
  working = true;
  setFightButtons(false);
  const { hero } = world;
  const monster = monsterOf(fight);
  try {
    const result = await post(`/api/fights/${fight.id}/turn`, { action });
    if (!fight) return;
    const next = result.fight;
    if (action === "attack") {
      const swing = hero.once("1H_Melee_Attack_Slice_Diagonal", { speed: 1.4 });
      await pause(350);
      ui.pop(world, 12.6, 1.6, 0.9, `-${next.dealt}`);
      ui.showFight({ ...next, hero_hp: fight.hero_hp }, `You hit for ${next.dealt}`);
      if (next.status !== "won") monster.once("Hit_A");
      await swing;
    }
    if (next.status !== "won") {
      const swing = monster.once("1H_Melee_Attack_Chop", { speed: 1.4 });
      await pause(400);
      if (action === "block") hero.once("Block");
      else if (next.status === "ongoing") hero.once("Hit_A");
      ui.pop(world, 11, 1.6, 0.9, next.taken ? `-${next.taken}` : "Blocked");
      ui.showFight(next, action === "block" ? "You block. Your next attack is stronger" : `You lose ${next.taken}`);
      await swing;
    }
    if (!fight) return;
    fight = next;
    if (next.status === "ongoing") {
      monster.loop("Idle_Combat");
      setFightButtons(true);
      return;
    }
    await finishFight(result, monster);
  } catch (error) {
    leaveFight();
    showError(error);
  } finally {
    working = false;
  }
}

async function finishFight(result, monster) {
  const { hero } = world;
  if (fight.status === "won") {
    ui.showFight(fight, `You won ${fight.monster.reward} coins`);
    if (!result.bag || !result.score) ui.toast("Part of your reward will arrive later");
    if (result.bag) setBag(result.bag);
    if (result.score) ui.showScore(result.score);
    monster.once("Death_C_Skeletons", { stay: true });
    await hero.once("Cheer");
  } else {
    ui.showFight(fight, "You lost, but you can try again");
    monster.once("Taunt");
    await hero.once("Death_A", { stay: true });
    await pause(700);
    await hero.once("Lie_StandUp", { speed: 1.6 });
  }
  leaveFight();
}

function leaveFight(message) {
  if (!fight) return;
  monsterOf(fight).body.visible = false;
  fight = null;
  ui.showFight(null);
  if (message) ui.toast(message, true);
}

function findNearby() {
  const { x, z } = world.hero.position;
  if (world.open.mine) {
    const near = world.rocks
      .filter((rock) => !rock.gone && Math.hypot(rock.x - x, rock.z - z) < 1.5)
      .sort((a, b) => Math.hypot(a.x - x, a.z - z) - Math.hypot(b.x - x, b.z - z));
    if (near.length) return { text: "Hit the rock", act: () => mine(near[0]) };
  }
  const isAt = (name, reach) => {
    const [doorX, doorZ] = PLACES[name].door;
    return world.open[name] && Math.hypot(doorX - x, doorZ - z) < reach;
  };
  if (isAt("workshop", 1.6)) return { text: "Craft a sword", act: openWorkshop };
  if (isAt("shop", 1.6)) return { text: "Trade", act: openShop };
  if (isAt("arena", 2.4)) return { text: "Fight a skeleton", act: startFight };
  return null;
}

function act() {
  if (!playing || working || fight || $("dialog").open) return;
  Promise.resolve(nearby?.act()).catch(showError);
}

function walkTo(x, z, then = null) {
  const hero = world.hero.position;
  path = [];
  // go through the gate
  if ((hero.x - GATE_X) * (x - GATE_X) < 0) {
    const side = Math.sign(x - GATE_X);
    path.push([GATE_X - side * 1.3, 0], [GATE_X + side * 1.3, 0]);
  }
  path.push([x, z]);
  afterWalk = then;
}

function goToPlace(name) {
  if (!playing || fight) return;
  if (name === "mine") {
    const rock = world.rocks.find((r) => !r.gone);
    if (rock) walkTo(rock.x + 0.4, rock.z - 1.05);
    return;
  }
  walkTo(...PLACES[name].door, act);
}

function walk(dt) {
  if (!playing || working || fight || $("dialog").open) return false;
  let dx = 0;
  let dz = 0;
  for (const key of pressed) {
    dx += KEYS[key]?.[0] ?? 0;
    dz += KEYS[key]?.[1] ?? 0;
  }
  const step = SPEED * dt;
  if (dx || dz) {
    path = [];
    const length = Math.hypot(dx, dz);
    world.moveHero((dx / length) * step, (dz / length) * step);
    return true;
  }
  if (!path.length) return false;
  const hero = world.hero.position;
  const [x, z] = path[0];
  const left = Math.hypot(x - hero.x, z - hero.z);
  if (left <= step) {
    path.shift();
    if (!path.length) {
      nearby = findNearby();
      afterWalk?.();
    }
    return true;
  }
  if (!world.moveHero(((x - hero.x) / left) * step, ((z - hero.z) / left) * step)) path = [];
  return true;
}

const timer = new THREE.Timer();

function frame() {
  timer.update();
  const dt = Math.min(timer.getDelta(), 0.1);
  world.hero.loop(walk(dt) ? "Running_A" : "Idle");
  nearby = findNearby();
  $("prompt").hidden = !playing || !nearby || working || Boolean(fight);
  if (nearby && $("prompt").dataset.text !== nearby.text) {
    $("prompt").dataset.text = nearby.text;
    $("prompt").replaceChildren(`${nearby.text} `, Object.assign(document.createElement("kbd"), { textContent: "E" }));
  }
  if (pressed.has("KeyE") && nearby?.text === "Hit the rock") act();
  world.update(dt);
  ui.moveLabels(world);
}

function showTerminal(on) {
  $("terminal").hidden = !on;
  $("terminal-button").hidden = on;
  document.body.classList.toggle("with-terminal", on);
  world.resize();
}

addEventListener("keydown", (event) => {
  if (!playing || event.repeat || event.ctrlKey || event.metaKey || event.target === $("command")) return;
  pressed.add(event.code);
  if (event.code.startsWith("Arrow")) event.preventDefault();
  if (event.code === "KeyE") act();
  if (event.code === "KeyP") showTerminal($("terminal").hidden);
  if (event.code === "Digit1") fightTurn("attack");
  if (event.code === "Digit2") fightTurn("block");
});
addEventListener("keyup", (event) => pressed.delete(event.code));
addEventListener("blur", () => pressed.clear());

$("world").addEventListener("pointerdown", (event) => {
  if (!playing || fight) return;
  const spot = world.groundAt(event.clientX, event.clientY);
  if (!spot) return;
  const rock = world.rocks.find((r) => !r.gone && Math.hypot(r.x - spot.x, r.z - spot.z) < 0.8);
  if (!rock) return walkTo(spot.x, spot.z);
  const hero = world.hero.position;
  const distance = Math.hypot(hero.x - rock.x, hero.z - rock.z);
  if (distance < 1.5) return act();
  walkTo(rock.x + ((hero.x - rock.x) / distance) * 1.1, rock.z + ((hero.z - rock.z) / distance) * 1.1, act);
});
$("prompt").onclick = act;
$("attack").onclick = () => fightTurn("attack");
$("block").onclick = () => fightTurn("block");
$("terminal-button").onclick = () => showTerminal(true);
$("terminal-close").onclick = () => showTerminal(false);
$("command").onfocus = () => pressed.clear();
$("dialog-close").onclick = () => $("dialog").close();

$("start").addEventListener("submit", async (event) => {
  event.preventDefault();
  player = $("name").value.trim();
  if (!player) return;
  localStorage.setItem("player", player);
  $("hero-name").textContent = player;
  $("start").hidden = true;
  $("hero-card").hidden = $("bag").hidden = false;
  showTerminal(innerWidth > 900);
  document.activeElement.blur();
  await refresh();
  playing = true;
  setInterval(refresh, 2000);
  terminal.follow();
});

$("name").value = localStorage.getItem("player") ?? "";
ui.buildLabels(goToPlace);
world.load().then(
  () => {
    world.renderer.setAnimationLoop(frame);
    $("play").textContent = "Play";
    $("play").disabled = false;
  },
  () => { $("play").textContent = "Could not load the 3D models"; },
);
