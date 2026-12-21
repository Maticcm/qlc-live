import { readFileSync } from "node:fs";

const args = process.argv.slice(2);
const option = (name) => args[args.indexOf(name) + 1];
const controls = JSON.parse(readFileSync(new URL("./keys.json", import.meta.url), "utf8"));
const action = "local.qlc.djlighting.key";
const deck = new WebSocket(`ws://127.0.0.1:${option("-port")}`);
const keys = new Map();
const images = new Map();
let bridge;
let state = { ready: false, values: {} };

function send(event, context, payload) {
    if (deck.readyState === WebSocket.OPEN) {
        deck.send(JSON.stringify({ event, context, payload }));
    }
}

function image(key, mode) {
    const name = mode === "offline" ? "offline" : `${key}-${mode}`;
    if (!images.has(name)) {
        const bytes = readFileSync(new URL(`./images/${name}.png`, import.meta.url));
        images.set(name, `data:image/png;base64,${bytes.toString("base64")}`);
    }
    return images.get(name);
}

function render(context, entry) {
    const control = controls[entry.key];
    const value = state.values[control.widget] ?? 0;
    const active = control.global ? false : control.value === undefined ? value > 0 : value === control.value;
    const mode = !state.ready ? "offline" : active ? "on" : "off";
    if (entry.mode === mode) return;
    entry.mode = mode;
    const title = state.ready ? control.title.replace("Master ", "Master\n") : `${control.title}\nOffline`;
    send("setTitle", context, { title, target: 0 });
    send("setImage", context, { image: image(entry.key, mode), target: 0 });
}

function renderAll() {
    for (const [context, entry] of keys) render(context, entry);
}

function connectBridge() {
    bridge = new WebSocket("ws://127.0.0.1:18487");
    bridge.addEventListener("message", ({ data }) => {
        state = JSON.parse(data);
        renderAll();
    });
    bridge.addEventListener("error", () => {});
    bridge.addEventListener("close", () => {
        state = { ready: false, values: {} };
        renderAll();
        if (deck.readyState === WebSocket.OPEN) setTimeout(connectBridge, 1250);
    });
}

deck.addEventListener("open", () => {
    deck.send(JSON.stringify({ event: option("-registerEvent"), uuid: option("-pluginUUID") }));
    connectBridge();
});
deck.addEventListener("close", () => process.exit(0));
deck.addEventListener("error", () => process.exit(1));
deck.addEventListener("message", ({ data }) => {
    const event = JSON.parse(data);
    if (event.action !== action) return;
    const { context, payload } = event;
    if (event.event === "willAppear") {
        const { column, row } = payload.coordinates ?? {};
        const key = Number.isInteger(payload.settings?.key) ? payload.settings.key : row * 8 + column;
        if (!Number.isInteger(key) || key < 0 || key >= controls.length) return;
        const entry = { key, mode: null, down: false };
        keys.set(context, entry);
        render(context, entry);
        return;
    }
    const entry = keys.get(context);
    if (!entry) return;
    if (event.event === "keyDown" || event.event === "keyUp") {
        if (!state.ready || bridge?.readyState !== WebSocket.OPEN) {
            if (event.event === "keyDown") send("showAlert", context, {});
            return;
        }
        entry.down = event.event === "keyDown";
        bridge.send(JSON.stringify({ key: entry.key, down: entry.down }));
    } else if (event.event === "willDisappear") {
        if (entry.down && controls[entry.key].hold && bridge?.readyState === WebSocket.OPEN) {
            bridge.send(JSON.stringify({ key: entry.key, down: false }));
        }
        keys.delete(context);
    }
});
