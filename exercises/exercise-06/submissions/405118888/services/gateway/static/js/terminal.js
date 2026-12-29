import { get, post } from "./api.js";

const $ = (id) => document.getElementById(id);
const NAMES = ["mining", "crafting", "shop", "battle", "score", "inventory"];
const HELP = "Commands: stop <service>, start <service>, status, clear, help";

export class Terminal {
  constructor(playerName, onChange) {
    this.playerName = playerName;
    this.onChange = onChange;
    this.seen = { calls: 0, output: 0 };
    this.up = {};
    this.busy = new Set();
    this.rows = {};
    for (const name of ["gateway", ...NAMES]) this.addRow(name);
    $("command-form").onsubmit = (event) => {
      event.preventDefault();
      const text = $("command").value.trim().toLowerCase();
      $("command").value = "";
      if (text) this.run(text);
    };
  }

  addRow(name) {
    const row = document.createElement("li");
    const title = document.createElement("span");
    const info = document.createElement("small");
    title.textContent = name;
    row.append(title, info);
    if (name === "gateway") {
      info.textContent = "always on";
    } else {
      const button = document.createElement("button");
      button.onclick = () => {
        button.blur();
        this.switch(name, !this.up[name]);
      };
      row.append(button);
    }
    $("service-list").append(row);
    this.rows[name] = row;
  }

  showServices(services) {
    this.up = services;
    for (const name of NAMES) {
      const row = this.rows[name];
      const on = services[name];
      const button = row.querySelector("button");
      row.classList.toggle("down", !on);
      row.querySelector("small").textContent = on ? "on" : "off";
      button.disabled = this.busy.has(name);
      button.textContent = button.disabled ? "Wait..." : on ? "Stop" : "Start";
      button.setAttribute("aria-label", `${on ? "Stop" : "Start"} ${name}`);
    }
  }

  async run(text) {
    this.write("typed", `> ${text}`);
    const [action, name] = text.split(/\s+/);
    if (action === "help") this.write("", HELP);
    else if (action === "clear") $("log").replaceChildren();
    else if (action === "status") {
      for (const service of NAMES) this.write(this.up[service] ? "" : "bad", `${service} is ${this.up[service] ? "on" : "off"}`);
    } else if (action === "stop" || action === "start") {
      if (NAMES.includes(name)) await this.switch(name, action === "start");
      else this.write("bad", `Which service? ${NAMES.join(", ")}`);
    } else this.write("bad", `Unknown command. ${HELP}`);
  }

  async switch(name, on) {
    if (this.busy.has(name)) return;
    this.busy.add(name);
    this.showServices(this.up);
    try {
      const answer = await post(`/api/services/${name}`, { player: this.playerName(), on });
      if (!answer.changed) this.write("", `${name} is already ${on ? "on" : "off"}`);
    } catch (error) {
      this.write("bad", error.message);
    }
    this.busy.delete(name);
    await this.onChange();
  }

  async follow() {
    try {
      const log = await get(`/api/log?calls=${this.seen.calls}&output=${this.seen.output}`);
      for (const kind of ["calls", "output"]) if (log[kind].length) this.seen[kind] = log[kind].at(-1).id;
      const lines = [...log.calls, ...log.output].sort((a, b) => a.time - b.time);
      for (const line of lines) this.writeLine(line);
    } catch {
      // refresh() in main.js shows the error
    }
    setTimeout(() => this.follow(), 600);
  }

  writeLine(line) {
    const name = document.createElement("b");
    name.textContent = line.service;
    if (line.text !== undefined) {
      const event = /^(started|stopped|will start) /.test(line.text);
      this.write(event ? "event" : "", name, ` ${line.text.replace(/^INFO:\s+/, "")}`, line.time);
      return;
    }
    const ok = line.status === "OK";
    this.write(ok ? "" : "bad", name, ` ${line.call} ${ok ? `${line.ms} ms` : line.status}`, line.time);
  }

  write(className, first, rest = "", seconds = Date.now() / 1000) {
    const log = $("log");
    const atEnd = log.scrollHeight - log.scrollTop - log.clientHeight < 40;
    const row = document.createElement("li");
    const time = document.createElement("time");
    time.textContent = new Date(seconds * 1000).toTimeString().slice(0, 8);
    row.className = className;
    row.append(time, " ", first, rest);
    log.append(row);
    while (log.children.length > 200) log.firstChild.remove();
    // only scroll when already at the bottom
    if (atEnd) log.scrollTop = log.scrollHeight;
  }
}
