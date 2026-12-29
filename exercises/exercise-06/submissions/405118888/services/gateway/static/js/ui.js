import { PLACES } from "./world.js";

export const $ = (id) => document.getElementById(id);

const ORES = { stone: "#a9b0b8", coal: "#4d5561", iron: "#d99a6c", gold: "#ffc933", diamond: "#6fe3f5", coins: "#ffd977" };

function make(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

export const listOf = (items) => Object.entries(items).map(([name, n]) => `${n} ${name}`).join(", ");

export function showBag(bag) {
  $("bag").replaceChildren();
  if (!bag) {
    $("bag").append(make("span", "", "Bag not available, inventory service is offline"));
    return;
  }
  for (const [name, color] of Object.entries(ORES)) {
    const item = make("span", "ore", `${bag.items[name] ?? 0} ${name}`);
    item.style.setProperty("--c", color);
    $("bag").append(item);
  }
  $("bag").append(make("span", "tools", bag.tools.map((tool) => tool.name).join(", ") || "No tools yet"));
}

export function showScore(score, waiting = 0) {
  $("hero-rank").textContent = score ? score.rank : "Score service is offline";
  $("hero-xp").textContent = score ? `${score.xp} XP` : waiting ? "XP saved for later" : "";
}

export function toast(text, bad = false) {
  const box = make("div", bad ? "toast bad" : "toast", text);
  $("toasts").append(box);
  while ($("toasts").children.length > 3) $("toasts").firstChild.remove();
  setTimeout(() => box.remove(), 3200);
}

export function pop(world, x, y, z, text) {
  const element = make("div", "pop", text);
  document.body.append(element);
  const [left, top] = world.toScreen(x, y, z);
  const at = (up) => `translate(${left}px, ${top - up}px) translateX(-50%)`;
  const move = [{ transform: at(0), opacity: 1 }, { transform: at(70), opacity: 0 }];
  element.animate(move, { duration: 1300, easing: "ease-out" }).onfinish = () => element.remove();
}

const labels = {};

export function buildLabels(onClick) {
  for (const [name, place] of Object.entries(PLACES)) {
    const label = make("button", "label", place.title);
    label.tabIndex = -1;
    label.append(make("small"));
    label.onclick = () => onClick(name);
    $("labels").append(label);
    labels[name] = label;
  }
}

export function updateLabels(state) {
  const main = { mine: "mining", workshop: "crafting", shop: "shop", arena: "battle" };
  for (const [name, label] of Object.entries(labels)) {
    const down = state.needs[name].filter((service) => !state.services[service]);
    label.classList.toggle("closed", down.length > 0);
    label.lastChild.textContent = down.length ? `Closed, ${down.join(" and ")} is offline` : `${main[name]} service`;
  }
}

export function moveLabels(world) {
  for (const [name, label] of Object.entries(labels)) {
    const { x, z, height } = PLACES[name];
    const [left, top] = world.toScreen(x, height, z);
    label.style.transform = `translate(${left}px, ${Math.max(top, 155)}px) translate(-50%, -100%)`;
  }
}

export function openDialog(title, text, items) {
  $("dialog-title").textContent = title;
  $("dialog-text").textContent = text;
  $("dialog-items").replaceChildren(...items.map((item) => {
    const row = make("div", "item");
    const button = make("button", "", item.action);
    button.disabled = item.disabled;
    button.onclick = item.onClick;
    row.append(make("span", "", item.name), make("small", "", item.info), button);
    return row;
  }));
  if (!$("dialog").open) $("dialog").showModal();
}

export function showFight(fight, text) {
  $("fight").hidden = !fight;
  if (!fight) return;
  $("hero-side").textContent = `You: ${fight.hero_hp} / 20`;
  $("hero-hp").style.width = `${(fight.hero_hp / 20) * 100}%`;
  $("monster-side").textContent = `${fight.monster.name}: ${fight.monster_hp} / ${fight.monster.hp}`;
  $("monster-hp").style.width = `${(fight.monster_hp / fight.monster.hp) * 100}%`;
  $("fight-text").textContent = text;
}
